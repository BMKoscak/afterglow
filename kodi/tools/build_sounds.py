"""Synthesizes the Late Show UI sounds (cinema + vinyl) into resource.uisounds.afterglow.

Physical-modelling style: mechanical clicks are struck resonant modes (how plastic, wood and
metal actually ring), the chime is a vibraphone bar with its real overtone ratios, surfaces are
pink noise, and everything passes through a small synthesized room. All sounds are generated
here from noise and sine waves, so they are original and share Afterglow's licence.

Run: python3 kodi/tools/build_sounds.py
"""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'resource.uisounds.afterglow')
OUT = os.path.join(ROOT, 'resources')
rng = np.random.default_rng(1979)


# ---------------------------------------------------------------- building blocks
def t(sec):
    return np.arange(int(SR * sec)) / SR


def n_(sec):
    return int(SR * sec)


def filt(x, kind, f):
    sos = butter(2, f, btype=kind, fs=SR, output='sos')
    return sosfilt(sos, x)


def band(x, lo, hi):
    return filt(filt(x, 'highpass', lo), 'lowpass', hi)


def white(sec):
    return rng.standard_normal(max(1, n_(sec)))


def pink(sec):
    n = n_(sec); spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR); f[0] = f[1]
    x = np.fft.irfft(spec / np.sqrt(f), n)
    return x / (np.abs(x).max() or 1)


def env(n, attack=.001, decay=.05):
    x = np.arange(n) / SR
    return np.clip(x / max(attack, 1e-6), 0, 1) * np.exp(-np.maximum(x - attack, 0) / decay)


def place(x, at_sec, total):
    out = np.zeros(n_(total)); s = n_(at_sec)
    e = min(len(out), s + len(x)); out[s:e] += x[:e - s]
    return out


def mix(*parts):
    n = max(len(p) for p in parts); out = np.zeros(n)
    for p in parts: out[:len(p)] += p
    return out


def modes(freqs, decays, amps, sec, exciter_ms=1.2, brightness=9000):
    """struck object: a short noise burst through a bank of decaying resonances"""
    x = t(sec); body = np.zeros_like(x)
    for f, d, a in zip(freqs, decays, amps):
        f = f * (1 + rng.uniform(-.004, .004))
        body += a * np.sin(2 * np.pi * f * x + rng.uniform(0, 6.28)) * np.exp(-x / d)
    k = max(8, n_(exciter_ms / 1000))
    exc = filt(rng.standard_normal(k), 'lowpass', brightness) * np.hanning(k)
    return fftconvolve(exc, body)[:len(x)]


def room(x, size=.22, wet=.16, damp=5500, width=.0006):
    """small room: decaying stereo noise IR, darker as it decays; returns (left, right)"""
    ir_t = t(size * 3)
    def ir():
        r = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / size)
        dark = filt(r, 'lowpass', damp * .4)
        blend = np.exp(-ir_t / (size * .5))
        r = filt(r, 'lowpass', damp) * blend + dark * (1 - blend)
        r[:n_(.004)] = 0  # pre-delay
        return r / np.sqrt((r ** 2).sum())
    l = fftconvolve(x, ir()); r = fftconvolve(x, ir())
    dry = np.concatenate([x, np.zeros(len(l) - len(x))])
    d = n_(width)
    dry_r = np.concatenate([np.zeros(d), dry[:-d]]) if d else dry
    return dry + wet * l, dry_r + wet * r


def trim(l, r, floor_db=-54):
    a = np.maximum(np.abs(l), np.abs(r)); lim = a.max() * 10 ** (floor_db / 20)
    idx = np.nonzero(a > lim)[0]; end = (idx[-1] + n_(.02)) if len(idx) else len(l)
    return l[:end].copy(), r[:end].copy()


# ---------------------------------------------------------------- sound design
def gate_click(level=1.0, pitch=1.0):
    """film gate / projector claw: small hard-plastic + steel click"""
    c = modes([1720 * pitch, 3180 * pitch, 4930 * pitch, 7400 * pitch], [.010, .006, .004, .0025], [1, .55, .35, .25], .06, .6, 12000)
    thock = modes([310 * pitch, 640 * pitch], [.012, .006], [.6, .25], .06, 2, 3000)
    return (c + thock) * level


def cursor():
    return gate_click(1.0)


def needle_drop():
    """select: tonearm lands (low wooden thump), stylus click, a breath of groove noise"""
    sec = .45; x = t(sec)
    thump = modes([58, 96, 171], [.08, .045, .02], [1, .5, .25], sec, 4, 900) * 1.4
    stylus = filt(white(.003) * np.hanning(n_(.003)), 'highpass', 1800)
    stylus = place(stylus * .9, .006, sec)
    surface = band(pink(sec), 300, 7000) * .08 * env(len(x), .01, .18)
    pops = np.zeros(len(x))
    for at in rng.uniform(.02, .3, 5):
        w = n_(rng.uniform(.0004, .0012)); s = n_(at)
        pops[s:s + w] += rng.choice([-1, 1]) * rng.uniform(.15, .45) * np.hanning(w)
    pops = filt(pops, 'highpass', 900)
    return mix(thump, stylus, surface, pops)


def curtain():
    """back: velvet curtain swish, a resonant band sweeping down, soft attack and tail"""
    sec = .34; x = t(sec); src = pink(sec)
    out = np.zeros_like(x); hop = n_(.01); win = np.hanning(hop * 2)
    for s in range(0, len(x) - hop * 2, hop):
        p = s / len(x); fc = 3200 * (1 - p) + 700 * p
        out[s:s + hop * 2] += band(src[s:s + hop * 2], fc * .55, fc * 1.6) * win
    return out * np.sin(np.pi * np.clip(x / sec, 0, 1)) ** 1.4


def page():
    """page up/down: two claw clicks, the second slightly lower"""
    return mix(place(gate_click(1), 0, .14), place(gate_click(.75, .92), .062, .14))


def chime():
    """notification: three-note intermission chime on vibraphone bars (soft mallet, motor tremolo)"""
    total = 2.7; out = np.zeros(n_(total))
    for k, (f, at) in enumerate([(1046.5, 0), (880.0, .2), (698.46, .4)]):
        x = t(2.3)
        bar = (np.sin(2 * np.pi * f * x) * np.exp(-x / .6)
               + .35 * np.sin(2 * np.pi * f * 4.0 * x) * np.exp(-x / .25)    # tuned vibraphone overtone
               + .12 * np.sin(2 * np.pi * f * 10.0 * x) * np.exp(-x / .06))
        mallet = filt(white(.004) * np.hanning(n_(.004)), 'bandpass', [f * .8, min(f * 6, 20000)]) * .5
        trem = 1 - .18 * (1 - np.cos(2 * np.pi * 5.2 * x)) / 2
        note = bar * trem * np.clip(x / .002, 0, 1) * np.clip((x[-1] - x) / .4, 0, 1) * (1 - k * .1)  # ring out, no cut
        note[:len(mallet)] += mallet
        out += place(note, at, total)
    return out


def soft_out():
    return filt(gate_click(.7, .85), 'lowpass', 3500)


def error():
    """error: two dull knocks on a wooden panel"""
    def knock():
        return modes([180, 410, 690, 1150], [.03, .018, .01, .006], [1, .5, .3, .15], .2, 3, 2500)
    return mix(place(knock(), 0, .38), place(knock() * .8, .15, .38))


def projector(sec, spin_up=True):
    """motor hum + gear whine + a 24 fps shutter clatter that comes up to speed"""
    x = t(sec)
    speed = np.clip(x / (sec * .55), 0, 1) ** .7 if spin_up else np.ones_like(x)
    phase = 2 * np.pi * np.cumsum(55 + 45 * speed) / SR
    hum = .25 * np.sin(phase) + .12 * np.sin(2 * phase) + .05 * np.sin(3 * phase)
    whine = .03 * np.sin(2 * np.pi * np.cumsum(700 + 900 * speed) / SR)
    fan = band(pink(sec), 250, 2500) * .25 * speed
    clatter = np.zeros_like(x); pos = 0.0
    while pos < sec - .03:
        rate = 6 + 18 * ((np.clip(pos / (sec * .55), 0, 1) ** .7) if spin_up else 1)
        clatter += place(gate_click(.55 + .25 * rng.random(), 1 + rng.uniform(-.03, .03)), pos, sec)[:len(x)]
        pos += 1 / rate
    fade = np.clip((sec - x) / .08, 0, 1)
    return (hum + whine + fan + clatter * .5) * fade * np.clip(x / .03, 0, 1)


def window_open():
    return mix(projector(.26) * .45, place(gate_click(.9), 0, .26))


def window_close():
    return filt(mix(place(gate_click(.6, .8), 0, .2), projector(.2, spin_up=False)[::-1] * .25), 'lowpass', 4000)


def startup():
    """Kodi starts: projector spins up, needle drops, intermission chime"""
    total = 4.0
    return mix(place(projector(1.3) * .8, 0, total), place(needle_drop() * .85, 1.2, total), place(chime() * .5, 1.45, total))


def shutter():
    return mix(place(gate_click(1.1, 1.15), 0, .12), place(gate_click(.8, .9), .045, .12))


def screensaver():
    """screensaver in: the record starts, surface noise and dust pops fade up"""
    sec = 1.8; x = t(sec)
    surf = band(pink(sec), 200, 6000) * .35
    pops = np.zeros(len(x))
    for at in rng.uniform(0, sec, 70):
        w = n_(rng.uniform(.0003, .0015)); s = n_(at)
        if s + w < len(x): pops[s:s + w] += rng.choice([-1, 1]) * rng.uniform(.2, 1) * np.hanning(w)
    rumble = filt(white(sec), 'lowpass', 70) * .9
    return (surf + filt(pops, 'highpass', 700) * .8 + rumble) * np.clip(x / 1.1, 0, 1) * np.clip((sec - x) / .25, 0, 1)


def play():
    """fullscreen video opens: short projector spin-up"""
    return projector(.7) * .9


SOUNDS = {  # file: (builder, peak dB, room size, reverb mix)
    'cursor.wav': (cursor, -18, .05, .07), 'select.wav': (needle_drop, -11, .12, .12), 'back.wav': (curtain, -15, .12, .12),
    'page.wav': (page, -17, .05, .07), 'notify.wav': (chime, -11, .4, .2), 'out.wav': (soft_out, -21, .05, .07),
    'error.wav': (error, -11, .1, .1), 'open.wav': (window_open, -17, .1, .12), 'close.wav': (window_close, -20, .1, .12),
    'startup.wav': (startup, -9, .5, .2), 'shutter.wav': (shutter, -13, .06, .08), 'screensaver.wav': (screensaver, -16, .3, .15),
    'play.wav': (play, -14, .25, .14),
}
ACTIONS = {'left': 'cursor', 'right': 'cursor', 'up': 'cursor', 'down': 'cursor', 'select': 'select', 'parentdir': 'back',
           'previousmenu': 'back', 'back': 'back', 'pageup': 'page', 'pagedown': 'page', 'screenshot': 'shutter', 'error': 'error'}
WINDOWS = {'notification': ('notify', 'out'), 'contextmenu': ('open', 'close'), 'movieinformation': ('open', 'close'),
           'musicinformation': ('open', 'close'), 'shutdownmenu': ('open', 'close'), 'startup': ('startup', ''),
           'screensaver': ('screensaver', ''), 'fullscreenvideo': ('play', ''), 'yesnodialog': ('open', 'close'), 'selectdialog': ('open', 'close')}


def write(name, l, r, peak_db):
    l, r = trim(l, r)
    p = max(np.abs(l).max(), np.abs(r).max()) or 1
    g = 10 ** (peak_db / 20) / p; l, r = l * g, r * g
    i = n_(.0005); o = min(n_(.04), len(l) // 4)
    for ch in (l, r):
        ch[:i] *= np.linspace(0, 1, i); ch[-o:] *= np.linspace(1, 0, o)
    data = (np.stack([l, r], 1) * 32767).astype('<i2')
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


def main():
    os.makedirs(OUT, exist_ok=True)
    for f, (fn, db, size, wet) in SOUNDS.items():
        x = filt(fn(), 'highpass', 35)
        l, r = room(x, size, wet)
        write(f, l, r, db)
    acts = ''.join(f'\n    <action><name>{a}</name><file>{s}.wav</file></action>' for a, s in ACTIONS.items())
    wins = ''.join(f'\n    <window><name>{w}</name><activate>{a + ".wav" if a else ""}</activate><deactivate>{d + ".wav" if d else ""}</deactivate></window>' for w, (a, d) in WINDOWS.items())
    open(os.path.join(OUT, 'sounds.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<!-- Afterglow · Late Show UI sounds (generated by kodi/tools/build_sounds.py) -->\n'
        f'<sounds>\n  <actions>{acts}\n  </actions>\n  <windows>{wins}\n  </windows>\n</sounds>\n')
    print('sounds:', ', '.join(SOUNDS))


if __name__ == '__main__':
    main()
