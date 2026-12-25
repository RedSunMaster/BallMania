"""Shunt!'s sounds and music, made from sums and filtered noise. Same output every run. Python with numpy: python Tools/audio/make_rail_audio.py
Loops (Roll, Yard and the music) wrap round: anything that rings past the end is added at the start."""
from pathlib import Path
import wave
import numpy as np

OUT = Path(__file__).resolve().parents[2] / 'Imports/Audio/Final'
RATE, TAU = 44100, 2 * np.pi
rng = np.random.default_rng(1825)
clock = lambda d: np.arange(round(RATE * d)) / RATE


def write(name, x, peak=.8):
    if not name.endswith(('Roll', 'Yard')) and 'Music' not in name:
        n = 220; x = x.copy(); x[-n:] *= np.linspace(1, 0, n); x[:8] *= np.linspace(0, 1, 8)
    data = np.round(x * (peak * 32767 / np.max(np.abs(x)))).astype('<i2')
    with wave.open(str(OUT / ('S_' + name + '.wav')), 'wb') as f:
        f.setparams((1, 2, RATE, 0, 'NONE', 'NONE')); f.writeframes(data.tobytes())


def noise(d, lo, hi, loop=False):
    """noise between two frequencies, made in the frequency domain, so a loop has no seam"""
    n = round(RATE * d); m = n if loop else n * 2; f = np.fft.rfftfreq(m, 1 / RATE)
    s = np.fft.rfft(rng.normal(size=m)) / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6)
    x = np.fft.irfft(s, m)[:n]; return x / np.std(x)


def decay(d, k, attack=900): t = clock(d); return (1 - np.exp(-attack * t)) * np.exp(-k * t)


def ring(freqs, d, k, drop=0.):
    """struck iron: partials that don't line up, the high ones dying first"""
    t = clock(d); return sum(a * np.sin(TAU * (f * t + drop * f * .02 * (1 - np.exp(-30 * t)))) * np.exp(-k * (1 + i * .55) * t) for i, (f, a) in enumerate(freqs)) * (1 - np.exp(-1500 * t))


def put(x, t, y, gain=1., wrap=False):
    i = round(t * RATE)
    if wrap: np.add.at(x, (np.arange(len(y)) + i) % len(x), gain * y)
    else: j = min(len(x), i + len(y)); x[i:j] += gain * y[:j - i]


def clunk(size=1.):
    x = clock(.62) * 0
    put(x, 0, ring([(74 / size, 1.), (131 / size, .7), (287 / size, .4)], .6, 9, 3)); put(x, 0, noise(.09, 300, 2600) * decay(.09, 55), .32)
    put(x, .012, ring([(413, .5), (678, .4), (1127, .22), (1730, .12)], .5, 13), .55); put(x, .075, ring([(352, .4), (905, .2)], .3, 20), .35)
    return x


def whistle(d=1.15):
    t = clock(d); env = np.minimum(1, t / .07) * np.minimum(1, (d - t) / .22); bend = 1 - .035 * np.exp(-t * 16) - .02 * np.maximum(0, t - (d - .25)) / .25
    ph = np.cumsum(bend) / RATE; vib = .0022 * np.sin(TAU * 5.6 * t)
    x = sum(a * (np.sin(TAU * f * (ph + vib / 5.6)) + .28 * np.sin(TAU * 2 * f * ph) + .1 * np.sin(TAU * 3 * f * ph)) for f, a in ((622, 1.), (740, .85), (932, .7)))
    return env * (x + .22 * noise(d, 900, 5200))


def sounds():
    write('Rail_Clunk', clunk())
    # lever clack, then a short wheel screech that sinks as it grips
    x = clock(.78) * 0; put(x, 0, ring([(890, .7), (1410, .5), (2230, .3)], .16, 34)); put(x, .045, ring([(520, .8), (1180, .4)], .2, 28), .9)
    t = clock(.62); f = 2350 - 620 * t; ph = TAU * np.cumsum(f) / RATE; env = np.minimum(1, t / .03) * np.exp(-4.4 * t)
    put(x, .09, env * (np.sin(ph + 1.4 * np.sin(TAU * 71 * t)) * .5 + .3 * np.sin(1.5 * ph) + .16 * noise(.62, 1800, 6500)), .62); put(x, .09, noise(.5, 90, 420) * decay(.5, 7), .22); write('Rail_Brake', x)
    # crunch, the buffer springs, then bits coming down
    x = clock(1.55) * 0; put(x, 0, clunk(1.35), 1.5); put(x, 0, noise(.55, 70, 1500) * decay(.55, 8), .55); put(x, .03, noise(.2, 1200, 6000) * decay(.2, 26), .3)
    t = clock(.6); put(x, .13, np.sin(TAU * (118 * t + 5 * np.sin(TAU * 8.5 * t) / 8.5)) * np.exp(-6 * t) * np.minimum(1, t * 60), .55)
    for i in range(13): put(x, .24 + .085 * i + rng.uniform(0, .05), ring([(rng.uniform(380, 1500), 1.), (rng.uniform(1600, 3200), .4)], .14, 38), .3 * .87 ** i)
    write('Rail_Crash', x); write('Rail_Whistle', whistle())
    # wheels: a low rumble and the double knock of two axles over a joint, twice in two seconds
    x = noise(2, 45, 210, True) * .34 + noise(2, 700, 1900, True) * .045
    for b in (0, 1):
        for q, g in ((.06, 1.), (.22, .8)): put(x, b + q, ring([(96, 1.), (208, .5), (640, .22)], .24, 21), 1.25 * g, True); put(x, b + q, noise(.05, 500, 2600) * decay(.05, 80), .22 * g, True)
    write('Rail_Roll', x, .75)
    # the yard: a light wind, small birds, wagons shunted far away
    t = clock(20); x = noise(20, 120, 620, True) * (.1 + .03 * np.sin(TAU * 3 * t / 20))
    for s in (1.1, 2.9, 5.2, 7.6, 9.3, 12.4, 14.8, 16.1, 18.7):
        f0 = rng.uniform(2600, 4100)
        for k in range(rng.integers(2, 6)):
            d = rng.uniform(.06, .12); q = clock(d); put(x, s + k * rng.uniform(.13, .17), np.sin(TAU * (f0 * q + rng.uniform(-3800, 5200) * q * q)) * np.sin(np.pi * q / d) ** 2, rng.uniform(.1, .2), True)
    for s, g in ((4., .3), (4.42, .2), (4.8, .14), (13.5, .26), (13.95, .18), (14.3, .1)): put(x, s, np.convolve(clunk(1.2), np.ones(24) / 24, 'same'), g, True)
    put(x, 10.6, np.convolve(whistle(.8), np.ones(16) / 16, 'same'), .035, True); write('Rail_Yard', x, .6)


def music(intense):
    """a railway shuffle in G: 16 bars of 4 at 101 beats a minute in 38 s. Brush train beat, plucked bass, banjo rolls, a harmonica line"""
    beat = 38 / 64; x = clock(38) * 0; hz = lambda n: 440 * 2 ** ((n - 69) / 12)

    def pluck(n, d, bright=.5):
        t = clock(d); f = hz(n); return sum(bright ** (k - 1) / k * np.sin(TAU * f * k * t * (1 + .00025 * k * k)) * np.exp(-(3.2 + 1.7 * k) * t / d ** .5) for k in range(1, 8)) * (1 - np.exp(-1200 * t)) * np.minimum(1, (d - t) * 90)

    def reed(n, d):
        t = clock(d); f = hz(n); v = 1 + .004 * np.sin(TAU * 5.2 * t) * np.minimum(1, t * 3); ph = np.cumsum(f * v) / RATE
        return sum(a * np.sin(TAU * k * ph) for k, a in ((1, 1.), (2, .55), (3, .5), (4, .2), (5, .22))) * np.minimum(1, t * 22) * np.minimum(1, (d - t) * 14) * (.86 + .14 * np.sin(TAU * 5.2 * t))
    G, Cc, D, E = (43, (55, 59, 62, 67)), (48, (55, 60, 64, 67)), (50, (54, 57, 62, 66)), (40, (52, 55, 59, 64))
    bars = [G, G, Cc, G, G, E, D, D, G, G, Cc, G, E, Cc, D, G]
    tune = {0: [(0, 67, 1.4), (1.5, 71, .4), (2, 74, 1.7)], 1: [(0, 71, .9), (1, 69, .4), (1.5, 67, 2.)], 2: [(0, 72, 1.4), (1.5, 76, .4), (2, 79, 1.7)], 3: [(0, 74, 2.6)], 5: [(0, 71, .9), (1, 74, .4), (1.5, 71, 1.3)], 6: [(0, 69, 2.6)],
            8: [(0, 67, 1.4), (1.5, 71, .4), (2, 74, 1.7)], 9: [(0, 79, .9), (1, 78, .4), (1.5, 74, 2.)], 10: [(0, 76, 1.4), (1.5, 72, .4), (2, 67, 1.7)], 12: [(0, 76, .9), (1, 74, .4), (1.5, 71, 1.3)], 13: [(0, 72, .9), (1, 76, 1.6)], 14: [(0, 74, .9), (1, 69, .9), (2, 66, 1.6)], 15: [(0, 67, 2.6)]}
    for b, (root, ch) in enumerate(bars):
        for q in range(4):
            at = (4 * b + q) * beat; put(x, at, pluck(root if q % 2 == 0 else root + (7 if root < 48 else -5), .52, .32), .95 if q % 2 == 0 else .75, True)
            if q % 2 == 0: put(x, at, ring([(58, 1.), (92, .3)], .22, 20, 4), .5, True)
            for h, g in ((0, .5), (.25, .2), (.5, .95), (.75, .3)):                         # chuff-a-chuff
                if h in (.25, .75) and not intense: g *= .55
                put(x, at + h * beat, noise(.075, 1500, 7000) * decay(.075, 52), .075 * g * (1.5 if intense else 1), True)
            roll = (0, 2, 1, 3) if (b + q) % 2 else (0, 1, 2, 3)
            for h in range(4 if intense else 2):
                put(x, at + h * beat / (4 if intense else 2), pluck(ch[roll[h if intense else (2 * h + q) % 4]] + 12, .3, .68), .27 if h == 0 else .2, True)
            if intense and q % 2: put(x, at, noise(.13, 700, 4200) * decay(.13, 30), .11, True)
        for s, n, d in tune.get(b, []): put(x, (4 * b + s) * beat, reed(n, d * beat), .12, True)
        if intense and b % 4 == 3: put(x, (4 * b + 2) * beat, whistle(2 * beat), .055, True)
    write('Music_Rail' + ('Intense' if intense else ''), np.tanh(x * .75))


def check():
    """what went to disk: format, length, no clipping, and no click where a loop meets itself"""
    want = dict(Rail_Roll=2, Rail_Yard=20, Music_Rail=38, Music_RailIntense=38, Rail_Clunk=0, Rail_Brake=0, Rail_Crash=0, Rail_Whistle=0); bad = []
    for n, d in want.items():
        with wave.open(str(OUT / ('S_' + n + '.wav'))) as f: p = f.getparams(); x = np.frombuffer(f.readframes(p.nframes), '<i2').astype(float)
        step = np.abs(np.diff(x)); seam = abs(x[0] - x[-1])
        if p[:3] != (1, 2, RATE): bad.append((n, 'format', p))
        if d and p.nframes != d * RATE: bad.append((n, 'length', p.nframes))
        if np.max(np.abs(x)) > 32000 or np.sqrt(np.mean(x ** 2)) < 500: bad.append((n, 'level'))
        if d and seam > max(400, np.percentile(step, 99.9)): bad.append((n, 'seam', seam))
        if not d and (abs(x[0]) > 60 or abs(x[-1]) > 60): bad.append((n, 'does not start and end at silence', x[0], x[-1]))
        print(f'S_{n}: {p.nframes / RATE:.2f} s, peak {np.max(np.abs(x)):.0f}, rms {np.sqrt(np.mean(x ** 2)):.0f}' + (f', seam {seam:.0f}' if d else ''))
    print('PROBLEMS', bad or 'none'); return not bad


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); sounds(); music(False); music(True); raise SystemExit(not check())
