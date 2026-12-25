"""Synthesise the Ducks in a Row sounds: a bouncy bath-time track, a hurried version of it, and the bath itself.

Run: python Tools/audio/make_bath_audio.py  ->  Imports/Audio/Final/S_Bath_*.wav, S_Music_Bath.wav, S_Music_BathIntense.wav
Looping: S_Bath_Drain (6 s), S_Bath_Drip (20 s), both tracks (38.4 s). The loops don't click: steady tones fit the loop a whole number of
times, noise is filtered in the frequency domain, and tails that run past the end are folded back onto the start.
"""
import os
import wave

import numpy as np

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Imports', 'Audio', 'Final')
rng = np.random.default_rng(1512)
SEMI = {'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'Bb': 1, 'B': 2}


def hz(n, o): return 440.0 * 2 ** ((SEMI[n] + (o - 4) * 12) / 12)
def time(s): return np.arange(int(RATE * s)) / RATE


def noise(s, low, high):
    """Band of noise that loops by itself."""
    n = int(RATE * s)
    f = np.fft.rfftfreq(n, 1 / RATE)
    spec = np.fft.rfft(rng.standard_normal(n)) * np.exp(-(low / np.maximum(f, 1)) ** 4) * np.exp(-(f / high) ** 4)
    x = np.fft.irfft(spec, n)
    return x / np.abs(x).max()


def put(buf, at, sig, wrap=False):
    i = int(at * RATE)
    if wrap:
        np.add.at(buf, (i + np.arange(len(sig))) % len(buf), sig)
    else:
        sig = sig[:max(0, len(buf) - i)]
        buf[i:i + len(sig)] += sig


def sweep(f, s):
    """A tone that follows the frequencies f over s seconds."""
    t = time(s)
    return np.sin(2 * np.pi * np.cumsum(np.interp(t / s, np.linspace(0, 1, len(f)), f)) / RATE)


def squeak(up=1.0):
    """A rubber duck pressed and let go."""
    a, b = sweep([900 * up, 1500 * up, 1350 * up], .09), sweep([1250 * up, 1050 * up, 760 * up], .1)
    e = lambda x: np.tanh(2.2 * x) * np.sin(np.pi * np.linspace(0, 1, len(x))) ** .6
    return np.concatenate([e(a), np.zeros(int(.015 * RATE)), .7 * e(b)])


def blip(f=420.0, s=.09):
    """One bubble."""
    t = time(s)
    return sweep([f, f * 1.25, f * 1.9], s) * np.exp(-t * 28) * np.minimum(t / .004, 1)


def bell(f, s=2.2):
    t = time(s)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 2.2), (2.0, .55, 3.2), (2.76, .4, 5), (5.4, .22, 9), (8.9, .1, 14))) * np.minimum(t / .002, 1)


def splash(s=.5):
    t = time(s)
    return noise(s, 700, 6000) * np.exp(-t * 9) * np.minimum(t / .008, 1)


def snip():
    out = np.zeros(int(.75 * RATE))
    for at, f in ((0, 3100), (.07, 4300)):                 # two blades
        t = time(.05)
        put(out, at, .8 * (noise(.05, 2500, 9000) + .5 * np.sin(2 * np.pi * f * t)) * np.exp(-t * 70))
    put(out, .1, .55 * splash())
    for at, u in ((.17, 1.0), (.29, 1.14), (.4, 1.28)):
        put(out, at, .32 * squeak(u))
    return out


def bubbles(s=2.8):
    out = np.zeros(int(s * RATE))
    for at in np.sort(rng.uniform(0, 1, 46)) ** .8 * (s - .2):
        put(out, at, rng.uniform(.25, .8) * blip(rng.uniform(260, 900), rng.uniform(.05, .12)))
    return out


def gurgle():
    out = np.zeros(int(2.8 * RATE))
    for i, at in enumerate(np.arange(0, 2.4, .13)):
        put(out, at, (.4 + .025 * i) * np.tanh(2 * blip(150 + 40 * np.sin(i * 1.7), .22)))
    return out + .1 * noise(2.8, 120, 900) * np.linspace(0, 1, len(out)) * np.minimum(1, (2.8 - time(2.8)) / .1)


def plug():
    out = np.zeros(int(1.3 * RATE))
    t = time(.35)
    put(out, 0, sweep([120, 420, 240], .35) * np.exp(-t * 9) * np.minimum(t / .003, 1) * 1.2)
    for i in range(7):                                     # the chain whipping away
        put(out, .1 + .07 * i, .3 * (1 - i / 9) * bell(2300 + 170 * i, .12))
    t = time(1.1)
    put(out, .15, .45 * noise(1.1, 250, 2600) * np.minimum(t / .2, 1) * np.exp(-t * 2.4))
    return out


def drain(s=6.0):
    t = time(s)
    x = noise(s, 180, 1500) * (.75 + .25 * np.sin(2 * np.pi * 7 / s * t)) + .5 * noise(s, 60, 260)
    for at in rng.uniform(0, s, 40):
        put(x, at, .35 * blip(rng.uniform(150, 420), .16), True)
    return x


def drip(s=20.0):
    x = np.zeros(int(s * RATE))
    for at, f in ((1.2, 980), (4.9, 1120), (8.1, 940), (11.8, 1050), (15.0, 990), (18.4, 1180)):
        d = blip(f, .1)
        for k in range(5):                                 # a tiled room answers
            put(x, at + .09 * k + .03 * k * k, .8 * .45 ** k * d, True)
    return x + .02 * noise(s, 200, 900)


BEAT, BARS = .6, 16
LOOP = BEAT * 4 * BARS


def pluck(f, s, d, h=.35):
    t = time(s)
    return (np.sin(2 * np.pi * f * t) + h * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)) * np.exp(-t * d) * np.minimum(t / .003, 1)


def music(fast=False):
    """C, A minor, F, G with a waddling bass, a marimba tune and rubber squeaks. The hurried one adds off-beat plucks, a shaker and a rising gurgle."""
    x = np.zeros(int(round(LOOP * RATE)))
    chords = [('C', 'E', 'G'), ('A', 'C', 'E'), ('F', 'A', 'C'), ('G', 'B', 'D')]
    tune = [[(0, 'E', 5), (.75, 'G', 5), (1.5, 'E', 5), (2, 'C', 5), (3, 'D', 5)], [(0, 'C', 5), (.75, 'E', 5), (1.5, 'C', 5), (2, 'A', 4), (3, 'B', 4)],
            [(0, 'A', 4), (.75, 'C', 5), (1.5, 'F', 5), (2.5, 'E', 5), (3, 'C', 5)], [(0, 'D', 5), (.5, 'E', 5), (1, 'D', 5), (2, 'B', 4), (2.5, 'G', 4), (3, 'G', 4)]]
    for bar in range(BARS):
        at, c = bar * 4 * BEAT, chords[bar % 4]
        for b, n in ((0, c[0]), (1.5, c[2]), (2, c[0]), (3, c[1])):
            put(x, at + b * BEAT, .55 * pluck(hz(n, 2), .7, 5.5, .15), True)
        for b in (1, 3):
            for n in c:
                put(x, at + b * BEAT, .11 * pluck(hz(n, 4), .5, 9), True)
        if bar % 8 != 7 or fast:
            for b, n, o in tune[bar % 4]:
                put(x, at + b * BEAT, .3 * pluck(hz(n, o), .9, 5), True)
        if bar % 4 == 3:
            put(x, at + 3.5 * BEAT, .07 * squeak(1.0 + .1 * (bar // 4)), True)
        for b in (.5, 2.5):
            put(x, at + b * BEAT, .1 * blip(520 + 60 * (bar % 3), .08), True)
        if fast:
            for b in np.arange(0, 4, .5):
                t = time(.06)
                put(x, at + b * BEAT, (.1 if b % 1 else .06) * noise(.06, 4000, 11000) * np.exp(-t * 60), True)
                put(x, at + (b + .25) * BEAT, .1 * pluck(hz(c[int(b * 2) % 3], 5), .25, 14), True)
            for b in range(4):
                t = time(.25)
                put(x, at + b * BEAT, .5 * sweep([130, 60, 48], .25) * np.exp(-t * 14), True)
    return x


def write(name, x, peak, loop=False):
    x = x / np.abs(x).max() * peak
    if not loop:
        n = int(.01 * RATE)
        x[-n:] *= np.linspace(1, 0, n)
        x[:88] *= np.linspace(0, 1, 88)
    step = np.abs(np.diff(x))
    if loop:
        assert abs(x[0] - x[-1]) <= max(np.percentile(step, 99.9), .01), (name, 'clicks at the join', abs(x[0] - x[-1]))
    else:
        assert abs(x[0]) < .05 and abs(x[-1]) < .001, (name, 'starts or ends with a click')
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((x * 32767).astype('<i2').tobytes())
    print('%-22s %5.2f s  peak %.2f  loud %.3f%s' % (name, len(x) / RATE, np.abs(x).max(), np.sqrt((x ** 2).mean()), '  loops' if loop else ''))


if __name__ == '__main__':
    write('S_Bath_Squeak', squeak(), .6)
    write('S_Bath_Snip', snip(), .8)
    write('S_Bath_Bell', bell(hz('E', 5)) + .8 * bell(hz('B', 5)), .75)
    write('S_Bath_Bubbles', bubbles(), .6)
    write('S_Bath_Gurgle', gurgle(), .7)
    write('S_Bath_Plug', plug(), .85)
    write('S_Bath_Drain', drain(), .5, True)
    write('S_Bath_Drip', drip(), .35, True)
    write('S_Music_Bath', music(), .6, True)
    write('S_Music_BathIntense', music(True), .6, True)
