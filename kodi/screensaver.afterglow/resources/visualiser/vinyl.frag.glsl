// Afterglow · Vinyl — a record spins under a warm lamp, the spectrum blooms around its rim.
// Original shader for the Afterglow Kodi skin. GPL-3.0-or-later. Benjamin Koščak.
// iChannel0 = Kodi audio: row 0.25 = spectrum, row 0.75 = waveform.

#define EMBER vec3(1.0, 0.416, 0.239)
#define EMBER2 vec3(0.898, 0.329, 0.165)
#define TAU 6.2831853

float band(float x) { return texture(iChannel0, vec2(clamp(x, 0.0, 1.0), 0.25)).r; }

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void mainImage(out vec4 fragColor, in vec2 fragCoord)
{
    vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;
    float t = mod(iTime, 3600.0);

    float bass = (band(0.01) + band(0.03) + band(0.05)) / 3.0;
    float r = length(uv);
    float a = atan(uv.y, uv.x);

    // room: near-black with a warm lamp from the top left
    vec3 col = vec3(0.039, 0.037, 0.035);
    col += EMBER * 0.10 * smoothstep(1.3, 0.0, length(uv - vec2(-0.7, 0.55)));

    // spectrum ring around the rim: 96 bars, mirrored so lows sit at the top and bottom
    float R = 0.40;
    float bars = 96.0;
    float ang = fract((a + TAU * 0.25) / TAU);
    float idx = floor(ang * bars);
    float mirrored = abs(idx / bars * 2.0 - 1.0);
    float level = min(1.0, pow(band(0.02 + (1.0 - mirrored) * 0.55), 0.75) * 1.12);
    float inBar = smoothstep(0.42, 0.30, abs(fract(ang * bars) - 0.5));
    float len = 0.012 + level * 0.20;
    float d = r - (R + 0.035);
    float barMask = inBar * step(0.0, d) * smoothstep(len, len - 0.006, d);
    vec3 barCol = mix(EMBER2, vec3(1.0, 0.78, 0.55), clamp(d / 0.2, 0.0, 1.0));
    col += barCol * barMask * (0.55 + level);
    // soft bloom behind the bars
    col += EMBER * 0.18 * level * smoothstep(0.30, 0.0, abs(d - len * 0.5)) * step(R, r);

    // the record
    float disc = smoothstep(R + 0.003, R, r);
    float spin = t * 0.95;                              // 33 rpm, give or take
    float ra = a + spin;
    float grooves = 0.5 + 0.5 * sin(r * 520.0 + sin(ra * 3.0) * 0.6);
    float bandsOnDisc = smoothstep(0.004, 0.0, abs(fract(r * 9.0) - 0.5) - 0.47); // track gaps
    vec3 vinyl = vec3(0.045, 0.043, 0.042) + vec3(0.025) * grooves - vec3(0.02) * bandsOnDisc;
    // fixed sheen: the lamp catches two wedges of the grooves
    float sheen = pow(abs(cos(a - 2.35)), 18.0);
    vinyl += vec3(0.32, 0.27, 0.23) * sheen * grooves * smoothstep(0.15, 0.38, r) * (0.7 + bass * 0.6);
    col = mix(col, vinyl, disc);

    // label: ember, breathes with the bass
    float L = 0.125;
    float label = smoothstep(L + 0.002, L, r);
    float labelRing = smoothstep(0.003, 0.0, abs(r - L * 0.72));
    vec3 labelCol = mix(EMBER2, EMBER, 0.5 + 0.5 * sin(ra * 2.0)) * (0.78 + bass * 0.45);
    labelCol -= labelRing * 0.18;
    labelCol += 0.05 * (hash(floor(fragCoord * 0.5)) - 0.5);
    col = mix(col, labelCol, label);
    col = mix(col, vec3(0.02), smoothstep(0.012, 0.009, r));   // spindle hole

    // vignette and film grain
    col *= smoothstep(1.25, 0.25, length(uv * vec2(0.85, 1.0)));
    col += (hash(fragCoord + fract(t) * 91.7) - 0.5) * 0.035;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
