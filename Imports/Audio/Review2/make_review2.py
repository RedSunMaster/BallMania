"""Second set of sounds for review: longer, softer music and gentler effects.
Run: python make_review2.py   (writes .wav files next to this script)
Everything is synthesised here from scratch, so there is nothing to license.

Why the first music annoyed: 7 and 10 second loops, mono, dry, pure tones, a melody on
every half beat. These are 30 to 96 seconds, stereo, with reverb, and the melody rests."""
import wave
from pathlib import Path

import numpy as np

SR = 44100
OUT = Path(__file__).parent
rng = np.random.default_rng(21)


# ------------------------------------------------------------------ basics
def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def tt(d):
    return np.arange(int(d * SR)) / SR


def shape(x, attack=0.004, release=0.05):
    """Linear fade in, raised-cosine fade out."""
    a, r = min(len(x), int(attack * SR)), min(len(x), int(release * SR))
    x = x.copy()
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if r:
        x[-r:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, r))
    return x


def noise(d, lo=20, hi=20000, r=rng):
    """Band-limited noise. FFT filtered, so it loops seamlessly."""
    n = int(d * SR)
    spec = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    mask = 1 / (1 + (lo / np.maximum(f, 1e-3)) ** 6) / (1 + (f / hi) ** 6)
    x = np.fft.irfft(spec * mask, n)
    return x / np.abs(x).max()


def sweep(f0, f1, d, curve=1.0):
    return f0 * (f1 / f0) ** (np.linspace(0, 1, int(d * SR)) ** curve)


def osc(f):
    """Sine from a per-sample frequency curve."""
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


# ------------------------------------------------------------------ instruments (mono)
def epiano(f, d, vel=0.7):
    """Soft electric piano: FM whose brightness dies away, plus a short tine."""
    t = tt(d)
    ph = 2 * np.pi * f * t
    idx = 0.25 + 1.3 * vel * np.exp(-t / 0.22)
    x = np.sin(ph + idx * np.sin(ph))
    x += 0.08 * vel * np.sin(7 * ph) * np.exp(-t / 0.035)
    return shape(x * np.exp(-t / (1.5 * (220 / f) ** 0.3)), 0.004, 0.09)


def pad(f, d, attack=1.2, release=1.6):
    t = tt(d)
    x = np.zeros(len(t))
    for cents in (-7, 0, 6):
        ff = f * 2 ** (cents / 1200)
        for k, a in ((1, 1), (2, 0.3), (3, 0.14), (4, 0.05)):
            x += a * np.sin(2 * np.pi * ff * k * t + rng.uniform(0, 6.28))
    return shape(x / 3, min(attack, d / 2), min(release, d / 2))


def mallet(f, vel=0.8, d=0.7):
    t = tt(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / (0.26 * (330 / f) ** 0.5))
    x += 0.2 * vel * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t / 0.03)
    return shape(x, 0.002, 0.05)


def kalimba(f, vel=0.8, d=1.0):
    t = tt(d)
    w = 2 * np.pi * f * t
    x = np.sin(w) * np.exp(-t / 0.42) + 0.28 * np.sin(2 * w) * np.exp(-t / 0.18)
    x += 0.1 * vel * np.sin(5.6 * w) * np.exp(-t / 0.025)
    return shape(x, 0.002, 0.08)


def glock(f, d=1.6):
    t = tt(d)
    w = 2 * np.pi * f * t
    x = np.sin(w) * np.exp(-t / 0.6) + 0.22 * np.sin(2.76 * w) * np.exp(-t / 0.22)
    x += 0.06 * np.sin(5.4 * w) * np.exp(-t / 0.07)
    return shape(x, 0.003, 0.1)


def bass(f, d, pluck=False):
    t = tt(d)
    w = 2 * np.pi * f * t
    x = np.sin(w) + 0.35 * np.sin(2 * w) + 0.1 * np.sin(3 * w)
    e = np.exp(-t / 0.16) if pluck else 0.55 + 0.45 * np.exp(-t / 0.2)
    return shape(x * e, 0.008, 0.05) * 0.7  # kept under the tune, so it isn't boomy


def kick():
    d = 0.3
    return shape(osc(48 + 75 * np.exp(-tt(d) / 0.03)) * np.exp(-tt(d) / 0.1), 0.002, 0.05)


def tom(f=90):
    d = 0.35
    return shape(osc(f * (1 + 0.5 * np.exp(-tt(d) / 0.04))) * np.exp(-tt(d) / 0.12), 0.003, 0.05)


def wood(f=820):
    d = 0.09
    t = tt(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.012) + 0.45 * np.sin(2 * np.pi * f * 2.35 * t) * np.exp(-t / 0.006)
    return shape(x, 0.0008, 0.02)


def pool(make, count=8):
    """A few takes of a noise hit, so repeats don't sound stamped out."""
    takes = [make() for _ in range(count)]
    return lambda: takes[rng.integers(count)]


def _hit(d, lo, hi, attack, decay):
    t = tt(d)
    return shape(noise(d, lo, hi) * np.minimum(t / attack, 1) * np.exp(-np.maximum(t - attack, 0) / decay), 0, 0.02)


shaker = pool(lambda: _hit(0.09, 5000, 11000, 0.006, 0.016))
brush = pool(lambda: _hit(0.22, 500, 6500, 0.005, 0.045))


# ------------------------------------------------------------------ mixing
def make_ir(seconds=2.4, decay=0.45, seed=5):
    """Stereo reverb impulse: decaying band-limited noise, different per ear."""
    r = np.random.default_rng(seed)
    ir = np.stack([noise(seconds, 250, 5500, r) * np.exp(-tt(seconds) / decay) for _ in range(2)])
    ir = np.concatenate([np.zeros((2, int(0.015 * SR))), ir], axis=1)
    return ir / np.sqrt((ir ** 2).sum(axis=1, keepdims=True))


HALL, ROOM = make_ir(2.6, 0.5), make_ir(1.0, 0.18, 9)


def _put(buf, x, i):
    """Add x into buf at sample i, wrapping round the end."""
    n = len(buf)
    i %= n
    while len(x):
        k = min(len(x), n - i)
        buf[i:i + k] += x[:k]
        x, i = x[k:], 0


class Loop:
    """A stereo loop. Notes and the reverb tail wrap round, so the seam is silent."""

    def __init__(self, seconds):
        self.n = int(round(seconds * SR))
        self.dry, self.wet = np.zeros((2, self.n)), np.zeros((2, self.n))

    def add(self, x, at, gain=1.0, pan=0.0, send=0.2):
        i = int(round(at * SR))
        for c, g in enumerate((np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4))):
            _put(self.dry[c], x * (gain * g), i)
            _put(self.wet[c], x * (gain * g * send), i)

    def render(self, ir=HALL):
        out = self.dry.copy()
        for c in range(2):
            out[c] += np.fft.irfft(np.fft.rfft(self.wet[c]) * np.fft.rfft(ir[c], self.n), self.n)
        return master(out)


def master(x, rms_db=-19.0):
    spec = np.fft.rfft(x, axis=1)  # drop rumble below 35 Hz that only eats headroom
    f = np.fft.rfftfreq(x.shape[1], 1 / SR)
    x = np.fft.irfft(spec / (1 + (35 / np.maximum(f, 1e-3)) ** 6), x.shape[1], axis=1)
    x = x * (10 ** (rms_db / 20) / np.sqrt(np.mean(x ** 2)))
    return np.tanh(x * 1.2) / 1.2  # gentle limiting of the peaks


def room(x, wet=0.25, ir=ROOM, tail=0.5):
    """Mono reverb for one-shots, with room for the tail."""
    n = len(x) + int(tail * SR)
    y = np.zeros(n)
    y[: len(x)] = x
    y += wet * np.fft.irfft(np.fft.rfft(y) * np.fft.rfft(ir[0][: n], n), n)
    return shape(y, 0, 0.08)


def seq(d, *parts):
    """parts are (sound, start seconds, gain)."""
    buf = np.zeros(int(d * SR))
    for x, at, gain in parts:
        i = int(at * SR)
        x = x[: len(buf) - i]
        buf[i:i + len(x)] += x * gain
    return buf


def save(name, x, peak=0.8):
    x = np.atleast_2d(x)
    x = x / np.abs(x).max() * peak
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(len(x))
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x.T * 32767).astype("<i2").tobytes())
    print(f"{name:26s} {x.shape[1] / SR:6.2f}s  rms {20 * np.log10(np.sqrt(np.mean(x ** 2))):6.1f} dB")


# ------------------------------------------------------------------ harmony and melody
CHORDS = {  # name: (root pitch class, intervals)
    "Cmaj9": (0, (4, 7, 11, 14)), "Am9": (9, (3, 7, 10, 14)), "Fmaj9": (5, (4, 7, 11, 14)),
    "G7sus": (7, (5, 7, 10, 14)), "Em7": (4, (3, 7, 10)), "Dm9": (2, (3, 7, 10, 14)),
    "G": (7, (0, 4, 7)), "Em": (4, (0, 3, 7, 10)), "Cmaj7": (0, (0, 4, 7, 11)), "D": (2, (0, 4, 7)),
    "Dsus": (2, (0, 5, 7)), "G/B": (7, (0, 4, 7)), "Am7": (9, (0, 3, 7, 10)), "D7sus": (2, (0, 5, 7, 10)),
    "Am": (9, (0, 3, 7)), "F": (5, (0, 4, 7)), "Dm": (2, (0, 3, 7)), "E": (4, (0, 4, 7)),
    "Bbmaj7": (10, (0, 4, 7, 11)), "A7": (9, (0, 4, 7, 10)), "Gm": (7, (0, 3, 7)),
}
BASS_OVERRIDE = {"G/B": 11}


def voicing(name, lo=55):
    root, ivs = CHORDS[name]
    return sorted(lo + (root + iv - lo) % 12 for iv in ivs)


def bass_note(name):
    pc = BASS_OVERRIDE.get(name, CHORDS[name][0])
    return 36 + pc if pc <= 7 else 24 + pc


def scale(pcs, lo, hi):
    return [m for m in range(lo, hi + 1) if m % 12 in pcs]


RHYTHMS = (  # one bar, in eighths: (start, length)
    ((0, 3), (3, 1), (4, 4)), ((2, 2), (4, 2), (6, 2)), ((0, 2), (3, 3)),
    ((1, 1), (2, 2), (4, 4)), ((0, 4), (6, 2)), ((4, 2), (6, 2)), ((0, 2), (2, 2), (5, 3)),
)
ENDINGS = (((0, 6),), ((0, 2), (2, 6)), ((0, 3), (3, 5)))


def phrase(r, notes, chords):
    """A four-bar tune: a two-bar idea, then the same rhythm moved a step and resolved.
    Returns (bar, eighth, length in eighths, midi)."""
    def snap(i, name):
        root, ivs = CHORDS[name]
        tones = [k for k, m in enumerate(notes) if (m - root) % 12 in {iv % 12 for iv in ivs}]
        return min(tones, key=lambda k: abs(k - i))

    rhythm = [RHYTHMS[r.integers(len(RHYTHMS))], ENDINGS[r.integers(len(ENDINGS))]]
    i = int(r.integers(len(notes) // 3, 2 * len(notes) // 3))
    walk = []
    for bar in range(2):
        for _ in rhythm[bar]:
            walk.append(i)
            i = int(np.clip(i + r.choice((-2, -1, -1, 1, 1, 2)), 0, len(notes) - 1))
    out, shift = [], int(r.choice((-1, 1)))
    for half in range(2):
        k = 0
        for bar in range(2):
            for j, (start, length) in enumerate(rhythm[bar]):
                idx = int(np.clip(walk[k] + shift * half, 0, len(notes) - 1))
                if bar == 1 and j == len(rhythm[bar]) - 1:
                    idx = snap(idx, chords[half * 2 + 1])
                out.append((half * 2 + bar, start, length, notes[idx]))
                k += 1
    return out


class Grid:
    def __init__(self, bpm, bars, swing=0.0, seed=1):
        self.beat = 60 / bpm
        self.swing = swing * self.beat
        self.r = np.random.default_rng(seed)
        self.loop = Loop(bars * 4 * self.beat)

    def at(self, bar, eighth, loose=0.004):
        late = self.swing if int(eighth) == eighth and int(eighth) % 2 else 0
        return (bar * 4 + eighth / 2) * self.beat + late + self.r.normal(0, loose)

    def vel(self, v=1.0):
        return v * self.r.uniform(0.85, 1.1)

    def chance(self, p):
        return self.r.random() < p


# ------------------------------------------------------------------ music
def bakery():
    """Main A. 84 bpm, swung. Electric piano, soft bass, brushes, a glockenspiel now and then."""
    p1 = ["Cmaj9", "Am9", "Fmaj9", "G7sus"]
    p2 = ["Fmaj9", "Em7", "Dm9", "G7sus", "Fmaj9", "Em7", "Am9", "G7sus"]
    prog = p1 + p1 + p2 + p1 + p1
    g = Grid(84, len(prog), swing=0.1, seed=3)
    L, b = g.loop, g.beat
    for bar, name in enumerate(prog):
        v = voicing(name)
        for k, n in enumerate(v):
            L.add(epiano(hz(n), 2.6 * b, g.vel(0.65)), g.at(bar, 0) + 0.009 * k, 0.15, (-0.25, 0.25)[k % 2], 0.35)
        if g.chance(0.6):
            for k, n in enumerate(v[1:]):
                L.add(epiano(hz(n), 1.2 * b, g.vel(0.4)), g.at(bar, 5) + 0.007 * k, 0.09, (0.3, -0.3)[k % 2], 0.35)
        root = bass_note(name)
        L.add(bass(hz(root), 1.5 * b), g.at(bar, 0), 0.42, 0, 0.04)
        if g.chance(0.5):
            L.add(bass(hz(root), 0.4 * b), g.at(bar, 3), 0.3, 0, 0.04)
        L.add(bass(hz(root + (7 if g.chance(0.6) else 0)), 1.0 * b), g.at(bar, 4), 0.36, 0, 0.04)
        if g.chance(0.35):
            L.add(bass(hz(root + 7), 0.4 * b), g.at(bar, 7), 0.28, 0, 0.04)
        full = bar >= 8
        for e in range(8):
            L.add(shaker(), g.at(bar, e), g.vel(0.035 if e % 2 == 0 else 0.06), 0.4, 0.15)
        for e in (2, 6):
            L.add(brush(), g.at(bar, e), g.vel(0.11 if full else 0.06), -0.15, 0.25)
        if full:
            L.add(kick(), g.at(bar, 0), 0.4, 0, 0.02)
            L.add(kick(), g.at(bar, 5 if g.chance(0.5) else 4), 0.28, 0, 0.02)
    notes = scale({0, 2, 4, 7, 9}, 72, 88)
    for start in (4, 12, 16, 20):
        for bar, e, length, n in phrase(g.r, notes, prog[start:start + 4]):
            if start == 20 and bar >= 2:
                continue  # leave room before the loop comes round
            L.add(glock(hz(n), max(0.8, length * b / 2 + 0.6)), g.at(start + bar, e), g.vel(0.15), 0.15, 0.55)
    return L.render()


def bounce():
    """Main B. 108 bpm, straight. Marimba pattern, plucked bass, kalimba tune, a calmer middle."""
    a = ["G", "Em", "Cmaj7", "Dsus"]
    mid = ["Cmaj7", "G/B", "Am7", "D7sus"]
    prog = a * 4 + mid * 2 + a * 2
    g = Grid(108, len(prog), seed=8)
    L, b = g.loop, g.beat
    for bar, name in enumerate(prog):
        v = voicing(name, 55)
        calm = 16 <= bar < 24
        if calm:
            for k, n in enumerate(v):
                L.add(epiano(hz(n), 3.6 * b, g.vel(0.55)), g.at(bar, 0) + 0.01 * k, 0.13, (-0.3, 0.3)[k % 2], 0.4)
                L.add(pad(hz(n), 4.4 * b, 0.6, 1.0), g.at(bar, 0, 0), 0.035, (0.5, -0.5)[k % 2], 0.5)
        else:
            tones = [v[0], v[2 % len(v)], v[0] + 12, v[2 % len(v)], v[1], v[2 % len(v)], v[0] + 12, v[2 % len(v)]]
            for e, n in enumerate(tones):
                if e in (0, 4) or g.chance(0.8):
                    L.add(mallet(hz(n), g.vel(0.7)), g.at(bar, e), g.vel(0.13 if e in (0, 4) else 0.085), -0.3, 0.28)
        root = bass_note(name)
        for e, n in ((0, root), (3, root), (4, root + 7), (6, root)):
            if e != 3 or not calm:
                L.add(bass(hz(n), 0.55 * b, pluck=True), g.at(bar, e), 0.42 if e == 0 else 0.32, 0, 0.05)
        for e in range(8):
            L.add(shaker(), g.at(bar, e), g.vel(0.03 if e % 2 == 0 else 0.055), 0.45, 0.15)
        if bar >= 4 and not calm:
            for e in (0, 4):
                L.add(kick(), g.at(bar, e), 0.36, 0, 0.02)
            if g.chance(0.3):
                L.add(kick(), g.at(bar, 7), 0.22, 0, 0.02)
            for e in (2, 6):
                L.add(wood(), g.at(bar, e), g.vel(0.09), 0.2, 0.3)
        elif calm:
            for e in (2, 6):
                L.add(brush(), g.at(bar, e), g.vel(0.07), -0.15, 0.3)
    low, high = scale({7, 9, 11, 2, 4}, 67, 84), scale({7, 9, 11, 2, 4}, 74, 91)
    for start, notes, voice, gain in ((8, low, kalimba, 0.2), (12, low, kalimba, 0.2), (20, high, glock, 0.12),
                                      (24, low, kalimba, 0.2)):
        for bar, e, length, n in phrase(g.r, notes, prog[start:start + 4]):
            L.add(voice(hz(n)), g.at(start + bar, e), g.vel(gain), 0.2, 0.45)
    return L.render()


def drift():
    """Main C. No beat at all: slow pads and a few bells. For menus, the lobby or under play."""
    prog = ["Cmaj9", "Am9", "Fmaj9", "G7sus", "Cmaj9", "Em7", "Fmaj9", "G7sus", "Am9", "Fmaj9", "Dm9", "G7sus"]
    step = 8.0
    L = Loop(step * len(prog))
    r = np.random.default_rng(14)
    notes = scale({0, 2, 4, 7, 9}, 67, 86)
    for i, name in enumerate(prog):
        at = i * step
        for k, n in enumerate(voicing(name, 52)):
            L.add(pad(hz(n), step + 3.5, 2.5, 3.5), at - 1.0, 0.07, (-0.6, 0.6, -0.2, 0.2)[k % 4], 0.5)
        L.add(pad(hz(bass_note(name) + 12), step + 3.0, 3.0, 3.0), at - 0.5, 0.09, 0, 0.3)
        root, ivs = CHORDS[name]
        fits = [m for m in notes if (m - root) % 12 in {iv % 12 for iv in ivs}]
        when = at + r.uniform(0.5, 2.0)
        for _ in range(int(r.integers(1, 4))):  # one to three bells per chord, then quiet
            L.add(glock(hz(r.choice(fits)), 2.5), when, r.uniform(0.06, 0.11), r.uniform(-0.6, 0.6), 0.8)
            when += r.choice((0.5, 0.75, 1.0, 1.5))
        if r.random() < 0.5:
            L.add(epiano(hz(r.choice(fits) - 12), 3.0, 0.3), at + r.uniform(4.5, 6.5), 0.07, r.uniform(-0.4, 0.4), 0.7)
    return L.render(make_ir(4.0, 0.9, 12))


def crunch():
    """Intense A. 132 bpm, A minor. Pulsing bass, steady kick, marimba stabs; nothing shrill."""
    half = ["Am", "Am", "F", "G"] * 2 + ["Dm", "Am", "F", "E"] * 2
    prog = half * 2
    g = Grid(132, len(prog), seed=5)
    L, b = g.loop, g.beat
    notes = scale({9, 0, 2, 4, 7}, 69, 84)
    for bar, name in enumerate(prog):
        v = voicing(name, 57)
        root = bass_note(name)
        for e in range(8):
            L.add(bass(hz(root + (12 if e in (2, 6) else 0)), 0.42 * b, pluck=True), g.at(bar, e, 0.002),
                  g.vel(0.34 if e % 2 == 0 else 0.26), 0, 0.03)
            L.add(shaker(), g.at(bar, e), g.vel(0.04 if e % 2 == 0 else 0.065), 0.45, 0.12)
            L.add(shaker(), g.at(bar, e + 0.5), g.vel(0.025), 0.45, 0.12)
        for e in (0, 2, 4, 6):
            L.add(kick(), g.at(bar, e, 0.002), 0.42, 0, 0.02)
        for e in (2, 6):
            L.add(brush(), g.at(bar, e), g.vel(0.12), -0.15, 0.22)
        for e in (0, 3, 6):  # 3 + 3 + 2
            for n in (v[0] + 12, v[-1] + 12):
                L.add(mallet(hz(n), g.vel(0.8), 0.4), g.at(bar, e), g.vel(0.1), -0.3, 0.25)
        for e in (2, 5):
            L.add(mallet(hz(v[1] + 12), 0.6, 0.3), g.at(bar, e), g.vel(0.06), 0.3, 0.25)
        for k, n in enumerate(v):
            L.add(pad(hz(n), 4.3 * b, 0.3, 0.5), g.at(bar, 0, 0), 0.04, (-0.5, 0.5)[k % 2], 0.4)
        if bar % 8 == 7:
            for e, f in ((5, 110), (6, 98), (7, 82)):
                L.add(tom(f), g.at(bar, e), 0.3, (e - 6) * 0.3, 0.2)
    for start in (8, 16, 24):
        for bar, e, length, n in phrase(g.r, notes, prog[start:start + 4]):
            L.add(epiano(hz(n), max(0.5, length * b / 2 + 0.2), 0.9), g.at(start + bar, e), g.vel(0.2), 0.15, 0.4)
    return L.render(make_ir(1.6, 0.3, 7))


def tiptoe():
    """Intense B. 120 bpm. Suspense instead of drive: ticking wood, creeping bass, low pad."""
    prog = ["Dm", "Dm", "Bbmaj7", "A7"] * 2 + ["Gm", "Dm", "Bbmaj7", "A7"] * 2
    g = Grid(120, len(prog), seed=11)
    L, b = g.loop, g.beat
    notes = scale({2, 5, 7, 9, 0}, 69, 84)
    for bar, name in enumerate(prog):
        v = voicing(name, 53)
        root = bass_note(name)
        for e, n in ((0, root), (2, root), (4, root + 7), (6, root + (8 if name == "Dm" else 7))):
            L.add(bass(hz(n), 0.45 * b, pluck=True), g.at(bar, e), 0.4, 0, 0.06)
        for e in range(8):
            L.add(wood(820 if e % 2 == 0 else 1090), g.at(bar, e, 0.002), g.vel(0.07 if e % 2 == 0 else 0.04), 0.35, 0.3)
        if bar >= 4:
            L.add(kick(), g.at(bar, 0), 0.4, 0, 0.02)
            L.add(kick(), g.at(bar, 3), 0.25, 0, 0.02)
            L.add(brush(), g.at(bar, 6), g.vel(0.09), -0.2, 0.3)
        for k, n in enumerate(v):
            L.add(pad(hz(n - 12), 4.4 * b, 0.8, 1.0), g.at(bar, 0, 0), 0.07, (-0.5, 0.5)[k % 2], 0.4)
        for e in (3, 7):
            if g.chance(0.7):
                for n in v[-2:]:
                    L.add(mallet(hz(n + 12), 0.6, 0.3), g.at(bar, e), g.vel(0.08), -0.3, 0.35)
    for start in (4, 12):
        for bar, e, length, n in phrase(g.r, notes, prog[start:start + 4]):
            L.add(kalimba(hz(n)), g.at(start + bar, e), g.vel(0.17), 0.2, 0.5)
    return L.render(make_ir(2.0, 0.4, 3))


# ------------------------------------------------------------------ effects (mono)
def roll_a():
    """Smooth low rumble that drifts instead of the old steady 6 Hz wobble."""
    d = 4.0
    drift_ = 1 + 0.18 * noise(d, 0.4, 2.5)
    return noise(d, 45, 170) * drift_ + 0.07 * noise(d, 200, 500) * (1 + 0.3 * noise(d, 0.4, 3))


def roll_b():
    """The same rumble, quieter, with fine surface grit on top."""
    d = 4.0
    buf = roll_a() * 0.75
    for at in rng.uniform(0, d, 240):
        _put(buf, _hit(0.03, 500, 1800, 0.002, 0.006) * rng.uniform(0.03, 0.14), int(at * SR))
    return buf


def jump_a():  # soft hop: a low rising note with a breath of air
    d = 0.2
    f = sweep(170, 340, d, 0.7)
    x = (osc(f) + 0.2 * osc(2 * f)) * np.minimum(tt(d) / 0.008, 1) * np.exp(-tt(d) / 0.06)
    return shape(x + 0.15 * noise(d, 500, 2000) * np.hanning(len(x)) ** 2, 0, 0.03)


def jump_b():  # pip: short and light
    d = 0.14
    f = sweep(330, 500, d, 0.5)
    x = (osc(f) + 0.2 * osc(2 * f) * np.exp(-tt(d) / 0.015)) * np.minimum(tt(d) / 0.004, 1) * np.exp(-tt(d) / 0.035)
    return shape(x, 0, 0.02)


def jump_c():  # puff: mostly air, with a soft push underneath
    d = 0.22
    x = noise(d, 300, 1500) * np.hanning(int(d * SR)) ** 1.5
    return shape(x * 0.6 + osc(sweep(120, 70, d)) * np.exp(-tt(d) / 0.05) * 0.8, 0.004, 0.03)


def hit_a(h):  # thud: low and round, no distortion
    d = 0.3
    low = osc(sweep(150 - 30 * h, 55, d, 0.4)) * np.exp(-tt(d) / (0.05 + 0.04 * h))
    slap = _hit(d, 300, 1500 + 800 * h, 0.001, 0.012)
    return shape(low + slap * (0.35 + 0.25 * h), 0.002, 0.05)


def hit_b(h):  # tok: two hard balls knocking
    d = 0.3
    f, t = 340 - 70 * h, tt(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.035) + 0.3 * np.sin(2 * np.pi * 2.6 * f * t) * np.exp(-t / 0.012)
    x += osc(sweep(120, 60, d)) * np.exp(-t / 0.05) * (0.4 + 0.6 * h) + 0.2 * _hit(d, 1000, 5000, 0.0005, 0.004)
    return shape(x, 0.001, 0.05)


def hits(make):
    return seq(1.1, (make(0), 0.0, 0.5), (make(1), 0.7, 1.0))


def tick_a():
    return seq(0.5, (mallet(hz(67)), 0, 1.0), (mallet(hz(79)), 0, 0.3))


def go_a():  # marimba chord with a glockenspiel on top
    parts = [(mallet(hz(n), 0.9, 1.0), 0.015 * k, 0.6) for k, n in enumerate((72, 76, 79, 84))]
    return room(seq(1.2, *parts, (glock(hz(84), 1.1), 0.045, 0.25)), 0.3)


def tick_b():
    return seq(0.2, (wood(700), 0, 1.0))


def go_b():  # warm chord with a quick run up
    chord = [(epiano(hz(n), 1.3, 0.8), 0.01 * k, 0.5) for k, n in enumerate((60, 64, 67, 74))]
    run = [(glock(hz(n), 0.9), 0.05 * k, 0.2) for k, n in enumerate((79, 84, 88))]
    return room(seq(1.3, *chord, *run), 0.3)


def countdown(tick, go):
    return seq(4.8, *[(tick, i, 0.8) for i in range(3)], (go / np.abs(go).max(), 3.0, 1.0))


def win_a():  # marimba run up to a held chord
    run = [(mallet(hz(n), 0.8), 0.08 * k, 0.6) for k, n in enumerate((60, 64, 67, 72, 76, 79))]
    chord = [(mallet(hz(n), 0.9, 1.2), 0.56 + 0.012 * k, 0.6) for k, n in enumerate((72, 76, 79, 84))]
    return room(seq(2.2, *run, *chord, (glock(hz(84)), 0.56, 0.3), (glock(hz(91)), 0.72, 0.2)), 0.35, HALL, 1.2)


def win_b():  # two warm chords and a sparkle
    first = [(epiano(hz(n), 0.6, 0.8), 0.01 * k, 0.45) for k, n in enumerate((53, 57, 60, 65))]
    home = [(epiano(hz(n), 2.2, 0.9), 0.36 + 0.012 * k, 0.5) for k, n in enumerate((48, 55, 64, 67, 72))]
    sparkle = [(glock(hz(n)), 0.5 + 0.09 * k, 0.2) for k, n in enumerate((79, 84, 88, 91))]
    return room(seq(2.6, *first, *home, *sparkle), 0.35, HALL, 1.2)


def pickup():  # new: two kalimba notes, up a fourth
    return room(seq(0.5, (kalimba(hz(76), 0.8, 0.4), 0, 0.8), (kalimba(hz(81), 0.8, 0.45), 0.065, 1.0)), 0.2, ROOM, 0.2)


def ui_click():  # new: a soft wooden tick for buttons
    return seq(0.1, (wood(620), 0, 1.0))


if __name__ == "__main__":
    for name, make in (("music_main_A_bakery", bakery), ("music_main_B_bounce", bounce), ("music_main_C_drift", drift),
                       ("music_intense_A_crunch", crunch), ("music_intense_B_tiptoe", tiptoe)):
        x = make()
        seam = np.abs(x[:, 0] - x[:, -1]).max() / np.abs(np.diff(x, axis=1)).max()
        save(name, x)
        print(f"{'':26s} seam step is {seam:.2f} of the biggest step inside the loop")
    for name, x in {
        "sfx_roll_A_smooth": roll_a(), "sfx_roll_B_grit": roll_b(),
        "sfx_jump_A_hop": jump_a(), "sfx_jump_B_pip": jump_b(), "sfx_jump_C_puff": jump_c(),
        "sfx_hit_A_thud": hits(hit_a), "sfx_hit_B_tok": hits(hit_b),
        "sfx_countdown_A_marimba": countdown(tick_a(), go_a()), "sfx_countdown_B_wood": countdown(tick_b(), go_b()),
        "sfx_win_A_marimba": win_a(), "sfx_win_B_warm": win_b(),
        "sfx_new_pickup": pickup(), "sfx_new_ui_click": ui_click(),
    }.items():
        save(name, x)
