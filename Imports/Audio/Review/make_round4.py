"""Cookie cracks and breaks cut from real cracker recordings. Run: python make_round4.py"""
import wave

import numpy as np

from make_test_sounds import OUT, SR, mix, save


def load(n):
    with wave.open(str(OUT / "source" / f"{n}.wav")) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768


def cut(n, at, length=0.22):
    """One snap, starting just before the onset, faded out and normalised."""
    x = load(n)[int((at - 0.012) * SR) : int((at + length) * SR)].copy()
    x[:88] *= np.linspace(0, 1, 88)
    tail = len(x) // 3
    x[-tail:] *= np.linspace(1, 0, tail)
    return x / np.abs(x).max()


def deepen(x, p):
    """Play slower (p < 1 is lower) and lift the low mids so it keeps some weight."""
    x = np.interp(np.arange(0, len(x) - 1, p), np.arange(len(x)), x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    gain = 1 + (1.8 if p < 1 else 0) / (1 + (f / 700) ** 4)
    gain *= (f / 60) ** 4 / (1 + (f / 60) ** 4)
    x = np.fft.irfft(np.fft.rfft(x) * gain, len(x))
    return x / np.abs(x).max()


SNAPS = [cut(415630, 1.52), cut(415640, 0.64), cut(415638, 0.61), cut(415638, 1.23),
         cut(415638, 5.76), cut(415638, 3.96), cut(415630, 0.29)]


def crack(p):
    s = [deepen(x, p) for x in SNAPS]
    plan = ((2, 0.0, 0.8), (6, 0.34, 0.4), (3, 0.62, 0.6), (4, 0.9, 0.65),
            (5, 1.08, 0.5), (0, 1.22, 0.9), (1, 1.34, 1.0))
    return mix(1.6, *[(s[i], at, g) for i, at, g in plan])


def breaking(p):
    s = [deepen(x, p) for x in SNAPS]
    return mix(0.9, (s[1], 0.0, 1.0), (s[0], 0.06, 0.8), (s[3], 0.17, 0.35), (s[6], 0.3, 0.2), (s[5], 0.42, 0.12))


for name, p in (("G", 1.0), ("H", 0.65), ("I", 0.45)):
    save(f"04_crack_{name}", crack(p))
    save(f"05_fall_{name}", breaking(p))
