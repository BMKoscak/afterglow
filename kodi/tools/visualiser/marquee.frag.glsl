// Afterglow · Marquee — a wall of cinema bulbs lights up with the music.
// Original shader for the Afterglow Kodi skin. GPL-3.0-or-later. Benjamin Koščak.
// iChannel0 = Kodi audio: row 0.25 = spectrum, row 0.75 = waveform.

#define WARM vec3(1.0, 0.78, 0.50)
#define EMBER vec3(1.0, 0.416, 0.239)

float band(float x) { return texture(iChannel0, vec2(clamp(x, 0.0, 1.0), 0.25)).r; }
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

// brightness of the bulb in cell c (columns = frequency, rows = level)
float lit(vec2 c, float cols, float rows, float t)
{
    float x = (c.x + 0.5) / cols;
    float mirrored = abs(x * 2.0 - 1.0);                  // lows in the middle, highs at the edges
    float level = pow(band(0.015 + mirrored * 0.6), 0.75) * rows * 1.05;
    float h = c.y + 1.0;
    float on = smoothstep(h - 0.2, h + 0.6, level);
    // the frame: a chase of bulbs around the border, always running
    float border = step(c.y, 0.0) + step(rows - 1.0, c.y) + step(c.x, 0.0) + step(cols - 1.0, c.x);
    float chase = step(0.5, fract((c.x + c.y) / 3.0 - t * 1.6));
    on = max(on, min(border, 1.0) * chase * 0.85);
    return on;
}

void mainImage(out vec4 fragColor, in vec2 fragCoord)
{
    float t = mod(iTime, 3600.0);
    float rows = 15.0;
    float cell = iResolution.y / rows;
    float cols = floor(iResolution.x / cell);
    vec2 off = vec2((iResolution.x - cols * cell) * 0.5, 0.0);
    vec2 p = (fragCoord - off) / cell;                      // cell space
    vec2 c = floor(p);

    vec3 col = vec3(0.035, 0.032, 0.03);                    // the board behind the bulbs
    float bass = band(0.02);

    // own bulb and its neighbours' glow
    for (int j = -1; j <= 1; j++) {
        for (int i = -1; i <= 1; i++) {
            vec2 n = c + vec2(float(i), float(j));
            if (n.x < 0.0 || n.y < 0.0 || n.x > cols - 1.0 || n.y > rows - 1.0) continue;
            float on = lit(n, cols, rows, t);
            float flick = 0.92 + 0.08 * hash(n + floor(t * 12.0));
            float d = length(p - (n + 0.5));
            float isTop = step(rows - 1.5, n.y) + step(n.y, 0.5);
            vec3 hue = mix(WARM, EMBER, clamp(n.y / rows * 1.4 - 0.2, 0.0, 1.0) * (1.0 - isTop));
            // glass and filament
            float glass = smoothstep(0.34, 0.30, d);
            float core = exp(-d * d * 38.0);
            float glow = exp(-d * d * 3.2) * 0.35;
            if (i == 0 && j == 0) {
                col = mix(col, vec3(0.075, 0.068, 0.06) + hue * 0.06, glass);   // unlit bulb glass
                col += hue * on * flick * (core * 1.25 + glass * 0.35);
            }
            col += hue * on * flick * glow * (0.55 + bass * 0.5);
        }
    }

    // vignette and grain
    vec2 uv = fragCoord / iResolution.xy - 0.5;
    col *= smoothstep(0.95, 0.25, length(uv * vec2(1.0, 1.2)));
    col += (hash(fragCoord + fract(t) * 57.3) - 0.5) * 0.03;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
