#!/usr/bin/env python3
"""Afterglow visualiser: copy the shaders into screensaver.afterglow/resources/visualiser
and write the presets.json that Kodi's Shadertoy visualiser reads.

If glslangValidator is installed, every shader is compiled the way Shadertoy compiles it
on GLES 2 devices (Raspberry Pi and friends) and the build stops on any error.
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'visualiser')
OUT = os.path.join(HERE, '..', 'screensaver.afterglow', 'resources', 'visualiser')

PRESETS = [
    ('Afterglow · Vinyl', 'vinyl.frag.glsl'),
    ('Afterglow · Marquee', 'marquee.frag.glsl'),
    ('Afterglow · Projector', 'projector.frag.glsl'),
]

# The header and footer Shadertoy wraps around a preset on GLES (visualization.shadertoy, src/main.cpp)
GLES_HEAD = '''#version 100
#extension GL_OES_standard_derivatives : enable
precision mediump float;
precision mediump int;
uniform vec3 iResolution;
uniform float iGlobalTime;
uniform float iChannelTime[4];
uniform vec4 iMouse;
uniform vec4 iDate;
uniform float iSampleRate;
uniform vec3 iChannelResolution[4];
uniform sampler2D iChannel0;
uniform sampler2D iChannel1;
uniform sampler2D iChannel2;
uniform sampler2D iChannel3;
#define iTime iGlobalTime
#ifndef texture
#define texture texture2D
#endif
'''
GLES_FOOT = '''
void main(void)
{
  vec4 color = vec4(0.0, 0.0, 0.0, 1.0);
  mainImage(color, gl_FragCoord.xy);
  color.w = 1.0;
  gl_FragColor = color;
}
'''


def validate(path):
    tool = shutil.which('glslangValidator')
    if not tool:
        return None
    with tempfile.NamedTemporaryFile('w', suffix='.frag', delete=False) as f:
        f.write(GLES_HEAD + open(path).read() + GLES_FOOT)
        tmp = f.name
    r = subprocess.run([tool, '-S', 'frag', tmp], capture_output=True, text=True)
    os.remove(tmp)
    if r.returncode != 0:
        sys.exit(f'GLES compile failed: {os.path.basename(path)}\n{r.stdout}{r.stderr}')
    return True


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    presets = []
    for name, fn in PRESETS:
        src = os.path.join(SRC, fn)
        ok = validate(src)
        shutil.copy(src, os.path.join(OUT, fn))
        presets.append([name, './' + fn, 'audio', '', '', ''])
        print(f'  {fn:22s} {"GLES ok" if ok else "copied (no validator)"}')
    with open(os.path.join(OUT, 'presets.json'), 'w') as f:
        f.write('{ "presets":[\n' + ',\n'.join(json.dumps(p, ensure_ascii=False) for p in presets) + '\n]}\n')
    print(f'visualiser: {len(presets)} presets -> {os.path.relpath(OUT)}')


if __name__ == '__main__':
    main()
