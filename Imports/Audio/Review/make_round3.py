"""Deeper versions of crack F and break D. Run: python make_round3.py"""
from make_test_sounds import env, mix, noise, rng, save, silence, sine, sweep
from make_round2 import grain, unit


def snap(size, p):
    """A cookie break with every layer scaled down in pitch by p, plus a low body."""
    d = 0.22
    x = mix(d, (grain(900 * p, 9000 * p ** 1.6, 0.004 / p), 0, 0.9))
    for f, a in ((1750, 0.35), (2900, 0.2), (4300, 0.08)):
        x += env(sine(f * p * rng.uniform(0.9, 1.1) / size ** 0.3, d), 0.0003, 0.006 * size / p) * a
    x += env(noise(d, 90, 900 * p + 150), 0.0008, 0.022 * size) * 0.7 * size
    x += env(sine(sweep(230 * p, 90 * p, d, 0.5), d), 0.001, 0.02 * size) * 0.45 * size
    for at in rng.exponential(0.02 * size, int(12 * size)):
        x += mix(d, (grain(1200 * p, 8000 * p, 0.0025 / p), min(at, 0.19), rng.uniform(0.1, 0.45)))
    return x


def crumbs(d, start, length, count, p, gain):
    x = silence(d)
    for u in rng.uniform(0, 1, count):
        g = grain(1600 * p, 6500 * p, 0.003 / p)
        x += mix(d, (g, start + u * length, gain * rng.uniform(0.3, 1) * (1 - 0.8 * u)))
    return x


def crack(p):
    d = 1.6
    x = mix(d, (snap(1.6, p), 0.0, 1.0), (snap(0.6, p), 0.06, 0.5), (snap(1.8, p), 1.1, 1.0), (snap(0.7, p), 1.17, 0.5))
    return x + crumbs(d, 0.1, 0.8, 22, p, 0.25) + crumbs(d, 1.2, 0.35, 12, p, 0.25)


def fall(p):
    d = 0.9
    return mix(d, (snap(2.2, p), 0, 1.0), (snap(1.0, p), 0.05, 0.6)) + crumbs(d, 0.08, 0.75, 35, p, 0.3)


for name, x in {
    "04_crack_F2": crack(0.6), "04_crack_F3": crack(0.4),
    "05_fall_D2": fall(0.55), "05_fall_D3": fall(0.35),
}.items():
    save(name, unit(x))
