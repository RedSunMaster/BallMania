"""Second round of test sounds. Run: python make_round2.py"""
import numpy as np

from make_test_sounds import (BELL, SR, env, mix, noise, rng, save, silence,
                              sine, sweep, t, tone)


def unit(x):
    return x / np.abs(x).max()


def thick(x, drive=2.5):
    return np.tanh(unit(x) * drive)


# ------------------------------------------------------------ jump, thicker
def jump_d():  # fat rubber boing
    d = 0.38
    f = sweep(95, 290, d, 0.55) * (1 + 0.05 * np.sin(2 * np.pi * 22 * t(d)))
    x = sine(f, d) + 0.5 * sine(f * 2, d) + 0.25 * sine(f * 3, d)
    return env(thick(x, 2), 0.006, 0.15)


def jump_e():  # heavy "thwump" push off
    d = 0.35
    punch = env(sine(sweep(170, 55, d, 0.5), d), 0.003, 0.09)
    lift = env(sine(sweep(110, 330, d, 1.4), d), 0.03, 0.12)
    air = env(noise(d, 150, 1100), 0.01, 0.07)
    return thick(punch + 0.7 * lift + 0.6 * air, 2)


def jump_f():  # doughy "bwomp"
    d = 0.34
    f = sweep(130, 245, d, 0.8)
    x = sine(f + f * 0.9 * np.sin(2 * np.pi * np.cumsum(f * 0.5) / SR) * np.exp(-t(d) / 0.08), d)
    return env(thick(x + 0.4 * sine(f / 2, d), 1.8), 0.012, 0.14)


# ------------------------------------------------------------ ball hit, new ideas
def bonk(kind, h):
    """h: 0 soft, 1 hard."""
    if kind == "clack":  # billiard / bowling
        d = 0.25
        x = env(noise(d, 1500, 7000), 0.0005, 0.004)
        x += env(sine(1900 - 500 * h, d), 0.0005, 0.012) * 0.7
        x += env(sine(620 - 200 * h, d), 0.001, 0.025 + 0.02 * h)
        x += env(sine(140, d), 0.002, 0.06) * h
    elif kind == "squish":  # cartoon boop
        d = 0.3
        f = sweep(520 - 160 * h, 170 - 60 * h, d, 0.35)
        x = env(sine(f, d) + 0.35 * sine(2 * f, d), 0.006, 0.07 + 0.05 * h)
        x += env(noise(d, 200, 900), 0.004, 0.03) * 0.5
    elif kind == "punch":  # arcade impact
        d = 0.4
        x = env(sine(sweep(220, 45, d, 0.35), d), 0.001, 0.08 + 0.08 * h)
        x = thick(x + env(noise(d, 500, 3500), 0.001, 0.018) * (0.5 + 0.6 * h), 1.5 + 2 * h)
    elif kind == "bumper":  # pinball bumper
        d = 0.5
        x = env(sine(sweep(150, 380, d, 0.25), d), 0.002, 0.07)
        ding = sum(env(sine(f, d), 0.001, 0.1 + 0.1 * h) for f in (1046, 1568))
        x += ding * (0.18 + 0.22 * h) + env(noise(d, 1000, 6000), 0.0005, 0.006)
    else:  # pomf, two inflatable balls
        d = 0.3
        x = env(noise(d, 80, 700 + 500 * h), 0.008, 0.04 + 0.03 * h)
        x += env(sine(sweep(130, 70, d), d), 0.006, 0.07) * 0.9
    return unit(x)


def hit(kind):
    return mix(1.3, (bonk(kind, 0), 0.0, 0.45), (bonk(kind, 1), 0.7, 1.0))


# ------------------------------------------------------------ cookie cracking
def grain(lo=1200, hi=8000, decay=0.0025):
    return unit(env(noise(0.02, lo, hi), 0.0002, decay))


def snap(size=1.0):
    """One dry break: a sharp click, a short brittle ring and a spray of tiny fractures."""
    d = 0.14
    x = mix(d, (grain(900, 9000, 0.004), 0, 1.0))
    for f, a in ((1750, 0.35), (2900, 0.25), (4300, 0.15)):
        x += env(sine(f * rng.uniform(0.9, 1.1) / size ** 0.3, d), 0.0003, 0.006 * size) * a
    x += env(noise(d, 250, 1100), 0.0005, 0.012 * size) * 0.6 * size
    for at in rng.exponential(0.018 * size, int(14 * size)):
        x += mix(d, (grain(), min(at, 0.11), rng.uniform(0.1, 0.5)))
    return x


def crumbs(d, start, length, count, gain=0.4):
    x = silence(d)
    for u in rng.uniform(0, 1, count):
        x += mix(d, (grain(1800, 7000), start + u * length, gain * rng.uniform(0.3, 1) * (1 - 0.8 * u)))
    return x


def crack_d():  # separate crisp snaps, speeding up
    d = 1.6
    times = (0.0, 0.42, 0.74, 0.99, 1.18, 1.32, 1.43)
    return mix(d, *[(snap(0.7 + 0.1 * i), at, 0.5 + 0.08 * i) for i, at in enumerate(times)])


def crack_e():  # crackle that builds, like biting a biscuit slowly
    d = 1.6
    x = mix(d, (snap(1.2), 0.0, 1.0))
    for u in rng.uniform(0, 1, 150):
        x += mix(d, (grain(), 0.1 + 1.4 * u ** 0.55, rng.uniform(0.05, 0.2) + 0.45 * u ** 2))
    return x + mix(d, (snap(1.0), 0.9, 0.6), (snap(1.4), 1.45, 1.0))


def crack_f():  # one big split, crumbs, then a second split
    d = 1.6
    x = mix(d, (snap(1.6), 0.0, 1.0), (snap(0.6), 0.06, 0.5), (snap(1.8), 1.1, 1.0), (snap(0.7), 1.17, 0.5))
    return x + crumbs(d, 0.1, 0.8, 35) + crumbs(d, 1.2, 0.35, 20)


# ------------------------------------------------------------ chunk breaking off
def fall_d():  # big snap, then crumbs trailing away
    d = 0.9
    return mix(d, (snap(2.2), 0, 1.0), (snap(1.0), 0.05, 0.6)) + crumbs(d, 0.08, 0.75, 55, 0.5)


def fall_e():  # deep "crunk" as it gives way
    d = 0.7
    low = env(sine(sweep(190, 70, d, 0.5), d), 0.002, 0.07)
    return mix(d, (snap(2.0), 0, 0.9)) + low * 0.8 + crumbs(d, 0.05, 0.4, 30)


def fall_f():  # crunchy double break
    d = 0.6
    return mix(d, (snap(1.3), 0, 0.8), (snap(2.0), 0.09, 1.0)) + crumbs(d, 0.14, 0.4, 25)


# ------------------------------------------------------------ into the milk
def bubble(f, d=0.07):
    return env(sine(sweep(f, f * 2.2, d, 1.6), d), 0.004, d / 3)


def bubbles(d, start, length, count, lo, hi, gain):
    x = silence(d)
    for u in rng.uniform(0, 1, count):
        x += mix(d, (bubble(rng.uniform(lo, hi), rng.uniform(0.03, 0.08)), start + u * length, gain * (1 - 0.7 * u)))
    return x


def splash_a():  # deep, thick plunk
    d = 1.1
    plunk = env(sine(sweep(260, 55, d, 0.3), d), 0.003, 0.13)
    body = env(noise(d, 120, 1400), 0.006, 0.11)
    return plunk + body * 0.7 + mix(d, (bubble(180, 0.14), 0.13, 0.8)) + bubbles(d, 0.2, 0.55, 14, 250, 700, 0.35)


def splash_b():  # big splash with droplets raining back
    d = 1.3
    hit_ = env(noise(d, 200, 5000), 0.004, 0.09) + env(noise(d, 80, 600), 0.004, 0.18)
    spray = env(noise(d, 1500, 7000), 0.09, 0.2) * 0.4
    low = env(sine(sweep(170, 60, d, 0.4), d), 0.003, 0.12) * 0.8
    return hit_ + spray + low + bubbles(d, 0.3, 0.8, 30, 700, 2200, 0.3)


def splash_c():  # cartoon "ker-ploosh"
    d = 1.1
    first = mix(d, (bubble(420, 0.09), 0.0, 0.8), (bubble(150, 0.18), 0.09, 1.0))
    wash = mix(d, (env(noise(0.7, 300, 3000), 0.02, 0.15), 0.1, 0.7))
    return first + wash + bubbles(d, 0.25, 0.6, 16, 300, 1100, 0.45)


# ------------------------------------------------------------ go sounds, after countdown A
def pling(f, d=0.9, decay=0.25):
    return tone(f, d, ((1, 1), (2, 0.5), (3, 0.2), (4, 0.1)), decay, 0.001)


def count(go):
    ticks = [(tone(523.25, 0.5, BELL, 0.18), i, 0.8) for i in range(3)]
    return mix(4.2, *ticks, (unit(go), 3.0, 1.0))


def go_1():  # one bright pling, an octave up
    return pling(1046.5)


def go_2():  # quick rising run
    return mix(1.2, *[(pling(f, 0.8, 0.16), i * 0.06, 0.7) for i, f in enumerate((1046.5, 1318.5, 1568, 2093))])


def go_3():  # level-up shimmer chord
    x = mix(1.2, *[(pling(f, 1.1, 0.35), i * 0.025, 0.5) for i, f in enumerate((1046.5, 1568, 2093, 2637))])
    return x * (1 + 0.25 * np.sin(2 * np.pi * 14 * t(1.2)))


SOUNDS = {
    "02_jump_D": jump_d(), "02_jump_E": jump_e(), "02_jump_F": jump_f(),
    "03_hit_D": hit("clack"), "03_hit_E": hit("squish"), "03_hit_F": hit("punch"),
    "03_hit_G": hit("bumper"), "03_hit_H": hit("pomf"),
    "04_crack_D": crack_d(), "04_crack_E": crack_e(), "04_crack_F": crack_f(),
    "05_fall_D": fall_d(), "05_fall_E": fall_e(), "05_fall_F": fall_f(),
    "06_countdown_A1": count(go_1()), "06_countdown_A2": count(go_2()), "06_countdown_A3": count(go_3()),
    "07_splash_D": splash_a(), "07_splash_E": splash_b(), "07_splash_F": splash_c(),
}

for name, x in SOUNDS.items():
    save(name, x)
