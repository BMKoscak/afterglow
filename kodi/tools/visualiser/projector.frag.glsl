// Afterglow · Projector — a beam cuts through a dark room, the waveform glows on the screen.
// Original shader for the Afterglow Kodi skin. GPL-3.0-or-later. Benjamin Koščak.
// iChannel0 = Kodi audio: row 0.25 = spectrum, row 0.75 = waveform.

#define EMBER vec3(1.0, 0.416, 0.239)
#define LAMP vec3(1.0, 0.86, 0.68)

float band(float x) { return texture(iChannel0, vec2(clamp(x, 0.0, 1.0), 0.25)).r; }
float wave(float x) { return texture(iChannel0, vec2(clamp(x, 0.0, 1.0), 0.75)).r - 0.5; }
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

float noise(vec2 p)
{
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
               mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void mainImage(out vec4 fragColor, in vec2 fragCoord)
{
    vec2 uv = fragCoord / iResolution.xy;
    float aspect = iResolution.x / iResolution.y;
    vec2 p = vec2((uv.x - 0.5) * aspect, uv.y);
    float t = mod(iTime, 3600.0);

    float bass = (band(0.01) + band(0.03)) * 0.5;
    float mids = band(0.15);
    // the shutter: 24 fps flicker, deeper on the beat
    float shutter = 0.90 + 0.10 * step(0.5, fract(t * 24.0)) - 0.05 * bass;

    vec3 col = vec3(0.028, 0.026, 0.025);

    // the beam: from the booth (top right) onto the screen (left)
    vec2 lens = vec2(aspect * 0.42, 0.93);
    vec2 sc = vec2(-aspect * 0.10, 0.56);                                       // screen centre
    vec2 sz = vec2(aspect * 0.30, 0.25);                                        // screen half-size
    vec2 toScreen = normalize(sc - lens);
    vec2 q = p - lens;
    float along = dot(q, toScreen);
    float across = abs(q.x * toScreen.y - q.y * toScreen.x);
    float width = 0.02 + along * 0.26;
    float beam = smoothstep(width, width * 0.55, across) * step(0.0, along) * smoothstep(1.7, 0.6, along);
    // dust drifting in the beam
    float dust = noise(p * 9.0 + vec2(t * 0.15, -t * 0.08)) * noise(p * 23.0 - vec2(t * 0.05, t * 0.12));
    float motes = step(0.985, hash(floor(p * 220.0) + floor(t * 3.0))) * 0.8;
    col += LAMP * beam * (0.06 + dust * 0.22 + motes * 0.25) * shutter * (0.8 + mids * 0.6);
    col += LAMP * 0.6 * smoothstep(0.035, 0.0, length(q)) * shutter;         // the lens itself

    // the screen
    vec2 s = (p - sc) / sz;                                                   // -1..1 inside
    float inScreen = step(abs(s.x), 1.0) * step(abs(s.y), 1.0);
    float edge = smoothstep(1.0, 0.96, max(abs(s.x), abs(s.y)));
    vec3 screen = LAMP * 0.10 * shutter * (0.85 + 0.15 * noise(s * 40.0));
    // the waveform, drawn by light
    float x = s.x * 0.5 + 0.5;
    float w = wave(x) * 1.6 + wave(x + 0.003) * 0.4;
    float dy = abs(s.y - w * 1.4);
    float line = exp(-dy * dy * 900.0) + 0.35 * exp(-dy * dy * 60.0);
    screen += mix(LAMP, EMBER, 0.55) * line * (0.9 + bass) * shutter;
    // spectrum as a soft horizon along the bottom of the screen
    float spec = band(0.01 + x * 0.5);
    screen += EMBER * 0.45 * smoothstep(spec * 0.9, 0.0, s.y + 1.0) * step(s.y + 1.0, spec * 0.9);
    col = mix(col, screen, inScreen * edge);
    col += LAMP * 0.05 * smoothstep(0.35, 0.0, length(max(abs(s) - 1.0, 0.0)) * 3.0) * (1.0 - inScreen);  // spill

    // seats: silhouettes along the bottom
    float seats = smoothstep(0.003, 0.0, uv.y - (0.07 + 0.025 * abs(sin(p.x * 22.0))));
    col = mix(col, vec3(0.012), seats);

    // vignette, grain, scratches
    col *= smoothstep(1.15, 0.3, length((uv - 0.5) * vec2(1.1, 1.3)));
    col += (hash(fragCoord + fract(t) * 37.1) - 0.5) * 0.045;
    float scratch = step(0.9975, hash(vec2(floor(uv.x * 400.0), floor(t * 24.0)))) * 0.08;
    col += LAMP * scratch * inScreen;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
