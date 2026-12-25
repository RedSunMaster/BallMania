"""Crate Expectations' nine sounds, made from nothing but numpy: python Tools/audio/make_drydock_audio.py  ->  Imports/Audio/Final/S_DryDock_*.wav and S_Music_DryDock*.wav.
Mono, 44.1 kHz. Water, Harbour and the two tunes are seamless loops. The tunes have the same bars, so one can fade into the other."""
from pathlib import Path
import wave

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "Imports/Audio/Final"
R, TAU = 44100, 2 * np.pi
rng = np.random.default_rng(1217)
clock = lambda s: np.arange(round(s * R)) / R
exp = np.exp


def save(name, x, peak=.7, loop=False):
    if not loop:
        n = 220
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
    with wave.open(str(OUT / ("S_" + name + ".wav")), "wb") as f:
        f.setparams((1, 2, R, 0, "NONE", ""))
        f.writeframes((x * (32766 * peak / np.abs(x).max())).astype("<i2").tobytes())
    return len(x) / R


def air(n, mid, width):
    """noise in a band. Made in the frequency domain, so its end meets its start"""
    f = np.fft.rfftfreq(n, 1 / R)
    y = np.fft.irfft(exp(-((f - mid) / width) ** 2 + 1j * TAU * rng.random(len(f))), n)
    return y / np.abs(y).max()


def add(x, at, y):
    """into a loop: what runs over the end comes round to the start"""
    i = (round(at * R) + np.arange(len(y))) % len(x)
    x[i] += y


def ring(t, f, decay, parts=((1, 1), (2.76, .5), (5.4, .25))):
    return sum(g * np.sin(TAU * f * k * t) * exp(-decay * (.6 + .4 * k) * t) for k, g in parts)


def effects():
    t = clock(1.5)                                                   # the winch: a motor that spins up and down, with a ratchet
    speed = np.sin(np.pi * t / 1.5) ** .5
    phase = TAU * np.cumsum(70 + 85 * speed) / R
    x = speed * (np.sin(phase) + .5 * np.sin(2 * phase) + .3 * np.sign(np.sin(phase * 3)) * .4 + .25 * air(len(t), 1500, 700))
    for k in range(17):
        a = clock(.05)
        i = round((.08 + k * .08) * R)
        x[i:i + len(a)] += .7 * ring(a, 1250 + 90 * (k % 2), 90)
    yield "DryDock_Winch", x, .5, False
    t = clock(.7)                                                    # a wooden crate comes down: low knock, boards, a little dust
    x = 1.6 * np.sin(TAU * (62 * t - 9 * t * t)) * exp(-9 * t) + .8 * ring(t, 188, 26) + .5 * ring(t, 311, 34) + .5 * air(len(t), 500, 450) * exp(-24 * t) + .12 * air(len(t), 3000, 1500) * exp(-7 * t)
    yield "DryDock_Thud", x, .8, False
    t = clock(.9)                                                    # wood splits, then three bright coins' worth of brass
    x = .9 * air(len(t), 1900, 1300) * exp(-38 * t) + .8 * ring(t, 260, 30)
    for k, f in enumerate((784, 988, 1319)):
        a = clock(.62)
        i = round((.05 + .07 * k) * R)
        x[i:i + len(a)] += .55 * ring(a, f, 6, ((1, 1), (2, .4), (3.01, .2)))
    for at in (.02, .045, .09):
        a = clock(.05)
        x[round(at * R):round(at * R) + len(a)] += .7 * air(len(a), 2600, 1300) * exp(-90 * a)
    yield "DryDock_Crack", x, .7, False
    t = clock(.45)                                                   # a ball hit on the head: hollow, and up it goes
    x = np.sin(TAU * (150 * t + 190 * t * t)) * exp(-9 * t) + .6 * ring(t, 420, 22) + .3 * air(len(t), 900, 600) * exp(-60 * t)
    yield "DryDock_Bonk", x, .75, False
    t = clock(2)                                                     # the tide siren: two slow rises, far away
    phase = TAU * np.cumsum(330 + 190 * np.sin(np.pi * (t % 1)) ** 1.5) / R
    x = (np.sin(phase) + .35 * np.sin(2 * phase) + .15 * np.sin(3 * phase)) * np.sin(np.pi * t / 2) ** .4
    late = np.zeros_like(x)
    late[round(.17 * R):] = x[:-round(.17 * R)]
    yield "DryDock_Siren", x + .35 * late, .5, False


def loops():
    t = clock(10)                                                    # water pouring through the gates
    x = 1.0 * air(len(t), 650, 500) + .55 * air(len(t), 2600, 1700) * (1 + .25 * np.sin(TAU * 3 * t / 10)) + .5 * air(len(t), 130, 90)
    for _ in range(70):
        a = clock(rng.uniform(.04, .1))
        f = rng.uniform(350, 900)
        add(x, rng.uniform(0, 10), .12 * np.sin(TAU * (f * a + 1800 * a * a)) * np.sin(np.pi * a / a[-1]))
    yield "DryDock_Water", x, .5, True
    t = clock(20)                                                    # the harbour: slow swell, gulls, a hammer on steel, one far horn
    x = .55 * air(len(t), 260, 210) * (.6 + .4 * np.sin(TAU * 3 * t / 20)) + .12 * air(len(t), 1800, 900) * (.6 + .4 * np.sin(TAU * 3 * t / 20 + 1))
    for at in (1.8, 2.3, 9.4, 14.9, 15.35, 15.8):
        a = clock(.34)
        f = 1150 + 420 * np.sin(np.pi * a / .34)
        phase = TAU * np.cumsum(f) / R
        add(x, at, .2 * (np.sin(phase) + .4 * np.sin(2 * phase)) * np.sin(np.pi * a / .34) ** 2)
    for at in (5.2, 5.75, 6.3, 12.4, 12.95):
        add(x, at, .13 * ring(clock(.8), 930, 7))
    a = clock(2.6)
    add(x, 17, .2 * (np.sin(TAU * 98 * a) + .5 * np.sin(TAU * 147 * a) + .3 * np.sin(TAU * 196 * a)) * np.sin(np.pi * a / 2.6) ** .7)
    yield "DryDock_Harbour", x, .4, True
    for hard in (False, True):
        yield "Music_DryDock" + ("Intense" if hard else ""), tune(hard), .55, True


def reed(f, long, gain):
    """a squeeze box: two reeds a hair apart"""
    a = clock(long)
    y = sum(g * (np.sin(TAU * f * k * a) + np.sin(TAU * f * k * 1.004 * a)) for k, g in ((1, 1), (2, .5), (3, .34), (4, .16), (5, .1)))
    return gain * y * np.minimum(1, a * 60) * np.minimum(1, (long - a) * 25)


def tune(hard):
    """a jig in D: sixteen bars of six, twice round, 38 s. The fast one adds the off beats, a drum and an octave"""
    beat = 38 / (32 * 6)
    x = np.zeros(round(38 * R))
    hz = lambda n: 440 * 2 ** ((n - 69) / 12)
    chords = [50, 50, 48, 50, 53, 48, 45, 50] * 2
    A = [(74, 2), (69, 1), (66, 2), (69, 1), (74, 1), (76, 1), (78, 1), (76, 3), (72, 2), (67, 1), (64, 2), (67, 1), (69, 2), (66, 1), (62, 3)]
    B = [(69, 2), (72, 1), (77, 2), (72, 1), (76, 1), (74, 1), (72, 1), (67, 3), (69, 2), (73, 1), (76, 2), (73, 1), (74, 3), (74, 3)]
    for turn in range(4):
        at = turn * 48
        for n, d in A + B:
            add(x, at * beat, reed(hz(n), d * beat * .92, .33))
            if hard:
                add(x, at * beat, reed(hz(n + 12), d * beat * .6, .12))
            at += d
        assert at == turn * 48 + 48, at
    for bar in range(32):
        root = chords[bar % 16]
        for k in range(2):
            s = (bar * 6 + 3 * k) * beat
            a = clock(.5)
            add(x, s, .9 * np.sin(TAU * hz(root - 12 + 7 * k) * a) * exp(-5 * a))                      # bass: one, five
            add(x, s, .75 * np.sin(TAU * (74 * a - 55 * a * a)) * exp(-15 * a) * (1 if k == 0 or hard else .5))      # a boot on a deck
            for j in ((1, 2) if hard else (2,)):
                b = clock(.12)
                add(x, s + j * beat, .28 * air(len(b), 3400, 1500) * exp(-45 * b))
                for up in (0, 4, 7):
                    c = clock(.22)
                    add(x, s + j * beat, .13 * (np.sin(TAU * hz(root + 12 + up) * c) + .4 * np.sin(TAU * hz(root + 24 + up) * c)) * exp(-13 * c))
        if hard and bar % 4 == 3:
            add(x, (bar * 6 + 5) * beat, .3 * ring(clock(.5), 1180, 9))
    return x


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, x, peak, loop in [*effects(), *loops()]:
        jump = abs(x[0] - x[-1]) / np.abs(x).max()
        assert not loop or jump < .06, (name, "the loop clicks", jump)
        print("S_%s  %.1f s%s" % (name, save(name, x, peak, loop), "  loop" if loop else ""))
