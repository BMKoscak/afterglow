"""Synthesizes the Late Show UI sounds (cinema + vinyl) into resource.uisounds.afterglow.

Everything is generated from noise and sine waves, so the sounds are original and live
under the same licence as the rest of Afterglow. Run: python3 kodi/tools/build_sounds.py
"""
import os, wave
import numpy as np

SR = 48000
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'resource.uisounds.afterglow')
OUT = os.path.join(ROOT, 'resources')
rng = np.random.default_rng(1979)


def t(sec):
    return np.arange(int(SR * sec)) / SR


def env(n, attack=0.002, decay=0.05, curve=1.0):
    x = np.arange(n) / SR
    a = np.clip(x / max(attack, 1e-6), 0, 1)
    d = np.exp(-np.maximum(x - attack, 0) / decay) ** curve
    return a * d


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc; y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def bandpass(x, lo, hi):
    return lowpass(highpass(x, lo), hi)


def noise(sec):
    return rng.standard_normal(int(SR * sec))


def pad(x, sec):
    return np.concatenate([x, np.zeros(int(SR * sec))])


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def at(x, sec, total):
    out = np.zeros(int(SR * total)); s = int(SR * sec)
    out[s:s + len(x)] = x[:len(out) - s]
    return out


def crackle(sec, density=60, level=0.25):
    """vinyl surface noise: sparse clicks over soft hiss"""
    n = int(SR * sec); out = lowpass(noise(sec), 3500) * 0.035
    for _ in range(int(density * sec)):
        i = rng.integers(0, n - 200); w = rng.integers(8, 60)
        out[i:i + w] += rng.choice([-1, 1]) * rng.uniform(.2, 1) * np.exp(-np.arange(w) / (w / 4))
    return highpass(out, 300) * level


def tone(freq, sec, partials=((1, 1.0), (2, .35), (3, .12), (4.2, .06)), decay=.6):
    x = t(sec); out = np.zeros_like(x)
    for mult, amp in partials:
        out += amp * np.sin(2 * np.pi * freq * mult * x) * np.exp(-x / (decay / mult ** .6))
    return out * np.clip(x / .004, 0, 1)  # 4 ms attack, like a felt hammer


def normalize(x, peak_db):
    p = np.max(np.abs(x)) or 1
    return x / p * 10 ** (peak_db / 20)


def fade(x, ms_in=.5, ms_out=6):
    i, o = max(2, int(SR * ms_in / 1000)), int(SR * ms_out / 1000); x = x.copy()
    x[:i] *= np.linspace(0, 1, i); x[-o:] *= np.linspace(1, 0, o)
    return x


def save(name, x, peak_db=-12, stereo_width=0.0):
    x = fade(normalize(x, peak_db))
    l = x; r = x
    if stereo_width:
        d = int(SR * 0.0004 * stereo_width)
        r = np.concatenate([np.zeros(d), x[:-d]]) if d else x
    data = (np.stack([l, r], 1) * 32767).astype('<i2')
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


# ---------------------------------------------------------------------------------------------
def projector_tick():
    """film gate tick: a tiny bright click on a short wooden body"""
    n = noise(.04); click = highpass(n, 2500) * env(len(n), .0003, .004)
    body = np.sin(2 * np.pi * 1850 * t(.04)) * env(len(n), .0005, .012) * .5
    low = np.sin(2 * np.pi * 420 * t(.04)) * env(len(n), .001, .018) * .35
    return mix(click, body, low)


def needle_drop():
    """select: the needle lands: soft thump, a click and a breath of crackle"""
    x = t(.32)
    thump = np.sin(2 * np.pi * (95 - 40 * x) * x) * env(len(x), .002, .07)
    n = noise(.32); click = bandpass(n, 900, 6000) * env(len(x), .0004, .006) * .8
    surf = crackle(.32, 90, .6) * env(len(x), .02, .12)
    return mix(thump * 1.0, click, surf)


def curtain():
    """back: a soft velvet swish, falling in pitch"""
    sec = .26; n = noise(sec); x = t(sec)
    lo = lowpass(n, 2200) - lowpass(n, 500)
    shape = np.sin(np.pi * np.clip(x / sec, 0, 1)) ** 1.6
    sweep = lowpass(lo * shape, 1600)
    return sweep


def reel():
    """page up / down: two quick reel clicks"""
    a = projector_tick(); total = .12
    return mix(at(a, 0, total), at(a * .7, .055, total))


def chime():
    """notification: three-note intermission chime"""
    total = 1.6
    notes = [(1046.5, 0), (880.0, .16), (698.5, .32)]
    return mix(*[at(tone(f, 1.25, decay=.55) * (1 - i * .12), s, total) for i, (f, s) in enumerate(notes)])


def soft_out():
    """notification gone: a single muted tick"""
    return lowpass(projector_tick(), 2400) * .7


def error():
    """error: two low muted thunks"""
    def thunk():
        x = t(.16); return np.sin(2 * np.pi * (140 - 60 * x) * x) * env(len(x), .002, .04) + lowpass(noise(.16), 600) * env(len(x), .001, .02) * .3
    return mix(at(thunk(), 0, .34), at(thunk() * .85, .14, .34))


def whirr(sec=.5, rise=True):
    """projector motor + 24 fps shutter flutter"""
    x = t(sec); n = noise(sec)
    speed = np.clip(x / (sec * .6), 0, 1) if rise else np.ones_like(x)
    hum = np.sin(2 * np.pi * (60 + 40 * speed) * x) * .35 + np.sin(2 * np.pi * (120 + 80 * speed) * x) * .15
    flutter = (np.sin(2 * np.pi * 24 * speed * x) > .2) * .6 + .4
    air = bandpass(n, 400, 3000) * flutter * .35
    return (hum + air) * np.sin(np.pi * np.clip(x / sec, 0, 1)) ** .7


def window_open():
    return mix(whirr(.28) * .6, at(projector_tick(), .02, .28))


def window_close():
    return lowpass(whirr(.22, rise=False)[::-1] * .5, 2500)


def startup():
    """Kodi starts: projector spins up, needle drops, intermission chime"""
    total = 2.6
    return mix(at(whirr(1.3) * .9, 0, total), at(needle_drop() * .9, 1.05, total), at(chime() * .55, 1.25, total), at(crackle(1.3, 50, .5), 1.1, total))


def shutter():
    a = projector_tick(); return mix(at(a, 0, .1), at(highpass(noise(.03), 3000) * env(int(SR * .03), .001, .008) * .6, .035, .1))


def screensaver():
    """screensaver in: a record starts, surface crackle fading in"""
    sec = 1.4; x = t(sec)
    return mix(crackle(sec, 70, 1) * np.clip(x / .9, 0, 1), np.sin(2 * np.pi * 55 * x) * .25 * np.clip(x / .6, 0, 1) * np.exp(-x / 1.2))


def play():
    """fullscreen video opens: short projector spin-up"""
    return mix(whirr(.6) * .8, at(projector_tick(), .5, .6))


SOUNDS = {  # file: (builder, peak dB, stereo width)
    'cursor.wav': (projector_tick, -17, 0), 'select.wav': (needle_drop, -11, .6), 'back.wav': (curtain, -15, 1),
    'page.wav': (reel, -16, 0), 'notify.wav': (chime, -11, 1.2), 'out.wav': (soft_out, -19, 0), 'error.wav': (error, -11, 0),
    'open.wav': (window_open, -17, .8), 'close.wav': (window_close, -19, .8), 'startup.wav': (startup, -9, 1.2),
    'shutter.wav': (shutter, -12, 0), 'screensaver.wav': (screensaver, -16, 1.5), 'play.wav': (play, -14, .8),
}

ACTIONS = {'left': 'cursor', 'right': 'cursor', 'up': 'cursor', 'down': 'cursor', 'select': 'select', 'parentdir': 'back',
           'previousmenu': 'back', 'back': 'back', 'pageup': 'page', 'pagedown': 'page', 'screenshot': 'shutter', 'error': 'error'}
WINDOWS = {'notification': ('notify', 'out'), 'contextmenu': ('open', 'close'), 'movieinformation': ('open', 'close'),
           'musicinformation': ('open', 'close'), 'shutdownmenu': ('open', 'close'), 'startup': ('startup', ''),
           'screensaver': ('screensaver', ''), 'fullscreenvideo': ('play', ''), 'yesnodialog': ('open', 'close'), 'selectdialog': ('open', 'close')}


def main():
    os.makedirs(OUT, exist_ok=True)
    for f, (fn, db, width) in SOUNDS.items():
        save(f, fn(), db, width)
    acts = ''.join(f'\n    <action><name>{a}</name><file>{s}.wav</file></action>' for a, s in ACTIONS.items())
    wins = ''.join(f'\n    <window><name>{w}</name><activate>{a + ".wav" if a else ""}</activate><deactivate>{d + ".wav" if d else ""}</deactivate></window>' for w, (a, d) in WINDOWS.items())
    open(os.path.join(OUT, 'sounds.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<!-- Afterglow · Late Show UI sounds (generated by kodi/tools/build_sounds.py) -->\n'
        f'<sounds>\n  <actions>{acts}\n  </actions>\n  <windows>{wins}\n  </windows>\n</sounds>\n')
    print('sounds:', ', '.join(SOUNDS))


if __name__ == '__main__':
    main()
