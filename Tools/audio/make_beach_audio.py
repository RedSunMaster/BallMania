"""Synthesise the High and Dry sounds: the wave horn, rush and crash, bank and starfish chimes, a perch
crumbling, a surf loop, and a bouncy steel-drum tune with a more urgent version of itself.

Run: python Tools/audio/make_beach_audio.py
  ->  Imports/Audio/Final/
        S_Beach_Horn.wav           (1.5 s one-shot: the wave warning)
        S_Beach_Rush.wav           (1.5 s one-shot: rising roar)
        S_Beach_Crash.wav          (2.0 s one-shot)
        S_Beach_Bank.wav           (0.7 s one-shot; the game pitches it by the number banked)
        S_Beach_Star.wav           (0.6 s one-shot)
        S_Beach_Crumble.wav        (0.9 s one-shot)
        S_Beach_Surf.wav           (20.0 s seamless loop)
        S_Music_Beach.wav          (38.4 s seamless loop)
        S_Music_BeachIntense.wav   (38.4 s seamless loop, same tune and tempo)
Then import to /Game/BallMania/Audio (music: looping, SCL_Music; surf: looping, SCL_Effects).

Loops have no click at the join: notes that run past the end are folded back onto the start, noise is shaped
in the frequency domain (periodic by nature), and every slow wobble fits the loop a whole number of times.
"""
import os
import wave

import numpy as np

RATE = 44100
BEAT = 0.48                     # 125 bpm
BARS = 20
LOOP = BEAT * 4 * BARS          # 38.4 s
N = int(round(RATE * LOOP))
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'Imports', 'Audio', 'Final')
os.makedirs(OUT, exist_ok=True)
TAU = 2 * np.pi

NOTE = {'C': -9, 'C#': -8, 'D': -7, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'Ab': -1, 'A': 0, 'Bb': 1, 'B': 2}


def p(note):
    """'F#5' -> Hz (A4 = 440)."""
    return 440.0 * 2 ** ((NOTE[note[:-1]] + (int(note[-1]) - 4) * 12) / 12.0)


def tt(length):
    return np.arange(int(round(length * RATE))) / RATE


def add(buf, start, sig):
    """Mix sig in at start seconds; what runs past the end wraps round to the beginning."""
    n = len(buf)
    i = int(round(start * RATE)) % n
    while len(sig):
        m = min(len(sig), n - i)
        buf[i:i + m] += sig[:m]
        sig = sig[m:]
        i = 0


def noise(n, seed, low, high, width=0.5):
    """Band noise, periodic over n samples. width is the spread in log frequency."""
    rng = np.random.default_rng(seed)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    spec *= np.exp(-0.5 * ((np.log(np.maximum(f, 1.0)) - np.log(np.sqrt(low * high))) / width) ** 2)
    spec[0] = 0
    sig = np.fft.irfft(spec, n)
    return sig / (np.max(np.abs(sig)) + 1e-9)


def sweep(freqs):
    """Phase of a tone whose frequency follows the array."""
    return TAU * np.cumsum(freqs) / RATE


# ---------------------------------------------------------------- instruments

def steel(f, length=1.1):
    """Steel pan: the note plus a strong octave and twelfth that die sooner."""
    t = tt(length)
    sig = (np.sin(TAU * f * t)
           + 0.55 * np.sin(TAU * 2 * f * t) * np.exp(-t * 3)
           + 0.22 * np.sin(TAU * 3 * f * t) * np.exp(-t * 6)
           + 0.15 * np.sin(TAU * 4 * f * t) * np.exp(-t * 9))
    return sig * np.exp(-t * 4.5) * np.minimum(t / 0.005, 1.0)


def marimba(f, length=0.5):
    t = tt(length)
    sig = np.sin(TAU * f * t) + 0.3 * np.sin(TAU * 4 * f * t) * np.exp(-t * 28)
    return sig * np.exp(-t * 10) * np.minimum(t / 0.003, 1.0)


def bass(f, length=0.45):
    t = tt(length)
    sig = np.sin(TAU * f * t) + 0.45 * np.sin(TAU * 2 * f * t) + 0.15 * np.sin(TAU * 3 * f * t) * np.exp(-t * 8)
    return sig * np.exp(-t * 6) * np.minimum(t / 0.006, 1.0)


def kick(length=0.2):
    t = tt(length)
    return np.sin(sweep(58.0 + 90.0 * np.exp(-t * 30))) * np.exp(-t * 14) * np.minimum(t / 0.002, 1.0)


def shaker(seed, length=0.06):
    t = tt(length)
    rng = np.random.default_rng(seed)
    return np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 60) * np.minimum(t / 0.004, 1.0)


def clave(f=2300.0, length=0.07):
    t = tt(length)
    return np.sin(TAU * f * t) * np.exp(-t * 60) * np.minimum(t / 0.001, 1.0)


def clap(seed, length=0.12):
    t = tt(length)
    rng = np.random.default_rng(seed)
    return rng.standard_normal(len(t)) * np.sin(TAU * 1700 * t) * np.exp(-t * 35) * np.minimum(t / 0.002, 1.0)


# ---------------------------------------------------------------- music

CHORD = {'C': ('C4', 'E4', 'G4'), 'F': ('C4', 'F4', 'A4'), 'G': ('B3', 'D4', 'G4')}
ROOT = {'C': ('C3', 'G3'), 'F': ('F3', 'C3'), 'G': ('G3', 'D3')}     # bass note and its fifth
PROG = ['C', 'F', 'G', 'C']
# melody: (eighth-note step in the bar, note). Syncopated, so it bounces.
TUNE_A = [
    [(0, 'E5'), (1, 'G5'), (3, 'C6'), (4, 'G5'), (6, 'E5')],
    [(0, 'F5'), (1, 'A5'), (3, 'C6'), (4, 'A5'), (6, 'F5')],
    [(0, 'D5'), (1, 'G5'), (3, 'B5'), (4, 'D6'), (6, 'B5'), (7, 'G5')],
    [(0, 'C6'), (2, 'G5'), (3, 'E5'), (4, 'C5')],
]
TUNE_B = [
    [(0, 'G5'), (2, 'E5'), (3, 'G5'), (5, 'C6'), (6, 'E6')],
    [(0, 'D6'), (1, 'C6'), (3, 'A5'), (4, 'F5'), (6, 'A5')],
    [(0, 'B5'), (2, 'D6'), (3, 'B5'), (5, 'G5'), (6, 'D5')],
    [(0, 'E5'), (1, 'G5'), (3, 'C6'), (6, 'C6')],
]
FORM = [TUNE_A, TUNE_B, TUNE_A, TUNE_B, TUNE_A]


def music(intense):
    buf = np.zeros(N)
    step = BEAT / 2
    for bar in range(BARS):
        bar_t = bar * BEAT * 4
        chord = PROG[bar % 4]
        root, fifth = ROOT[chord]
        for s, name in FORM[bar // 4][bar % 4]:
            add(buf, bar_t + s * step, 0.30 * steel(p(name)))
            if intense:                                     # the same line an octave up, on a marimba
                add(buf, bar_t + s * step, 0.13 * marimba(p(name) * 2, 0.35))
        # marimba chords off the beat
        for s in ((1, 2, 3, 5, 6, 7) if intense else (2, 3, 6)):
            for name in CHORD[chord]:
                add(buf, bar_t + s * step, 0.085 * marimba(p(name)))
        # bass: a three-three-two bounce, or running eighths when it gets urgent
        if intense:
            line = [(0, root), (2, root), (3, fifth), (4, root), (5, root), (6, fifth), (7, root)]
        else:
            line = [(0, root), (3, root), (6, fifth)]
        for s, name in line:
            add(buf, bar_t + s * step, 0.25 * bass(p(name)))
        for b in ((0, 1, 2, 3) if intense else (0, 2)):
            add(buf, bar_t + b * BEAT, 0.32 * kick())
        if intense:
            for s in range(16):
                add(buf, bar_t + s * BEAT / 4, (0.045 if s % 2 else 0.028) * shaker(bar * 16 + s))
            for b in (1, 3):
                add(buf, bar_t + b * BEAT, 0.10 * clap(bar * 4 + b))
        else:
            for s in range(8):
                add(buf, bar_t + s * step, (0.05 if s % 2 else 0.028) * shaker(bar * 16 + s))
        for s in ((0, 3, 6) if bar % 2 == 0 else (2, 4)):   # clave over two bars
            add(buf, bar_t + s * step, 0.09 * clave())
    return buf


# ---------------------------------------------------------------- effects

def horn():
    """A foghorn: a buzzy low note that drops a fourth. The buzz reaches 1 to 3 kHz so small speakers carry it."""
    dur = 1.5
    t = tt(dur)
    f = np.interp(t, [0, 0.75, 0.95, dur], [p('D3'), p('D3'), p('A2'), p('A2')])
    ph = sweep(f)
    sig = np.zeros(len(t))
    for k in range(1, 37):
        centre = k * 128.0
        w = (1.0 / k ** 0.8) * (1.0 + 2.5 * np.exp(-0.5 * ((centre - 1700.0) / 700.0) ** 2))
        sig += w * (np.sin(k * ph + k * 0.7) + 0.5 * np.sin(k * ph * 1.006 + k * 1.9))
    return sig * np.minimum(t / 0.05, 1.0) * np.clip((dur - t) / 0.2, 0.0, 1.0)


def rush():
    """A roar that grows and brightens: low water first, then mid, then hiss."""
    dur = 1.5
    t = tt(dur)
    n = len(t)
    x = t / dur
    sig = (noise(n, 21, 150, 600) * (0.5 + 0.5 * x)
           + noise(n, 22, 500, 2000) * x ** 1.5
           + 0.8 * noise(n, 23, 1800, 7000) * x ** 3)
    return sig * (0.08 + 0.92 * x ** 2) * np.minimum(t / 0.05, 1.0) * np.clip((dur - t) / 0.08, 0.0, 1.0)


def crash():
    dur = 2.0
    t = tt(dur)
    n = len(t)
    boom = np.sin(sweep(45.0 + 50.0 * np.exp(-t * 12))) * np.exp(-t * 7)
    body = noise(n, 31, 250, 2800, 0.9) * np.exp(-t * 3.5)
    fizz = noise(n, 32, 3000, 9000) * np.exp(-t * 1.8) * (1.0 - np.exp(-t * 30))
    sig = 0.7 * boom + 1.0 * body + 0.5 * fizz
    return sig * np.minimum(t / 0.008, 1.0) * np.clip((dur - t) / 0.25, 0.0, 1.0)


def bell(f, length, decay):
    t = tt(length)
    sig = (np.sin(TAU * f * t) * np.exp(-t * decay)
           + 0.5 * np.sin(TAU * 2 * f * t) * np.exp(-t * decay * 1.5)
           + 0.25 * np.sin(TAU * 3 * f * t) * np.exp(-t * decay * 2.0)
           + 0.12 * np.sin(TAU * 4.2 * f * t) * np.exp(-t * decay * 2.7))
    return sig * np.minimum(t / 0.002, 1.0)


def bank():
    return bell(p('C6'), 0.7, 6.5)


def star():
    """Four quick rising bells: a sparkle."""
    buf = np.zeros(int(0.6 * RATE))
    for i, name in enumerate(('E6', 'Ab6', 'B6', 'E7')):
        note = bell(p(name), 0.6 - i * 0.055, 9.0 if i < 3 else 7.0)
        start = int(i * 0.055 * RATE)
        buf[start:start + len(note)] += (0.7 if i < 3 else 1.0) * note[:len(buf) - start]
    return buf


def crumble():
    """Wet sand slumping: a soft thud under a gritty hiss that sinks in pitch."""
    dur = 0.9
    t = tt(dur)
    n = len(t)
    x = t / dur
    rng = np.random.default_rng(41)
    grit = noise(n, 42, 1500, 5000) * (1 - x) ** 2 + noise(n, 43, 400, 1500) * np.sin(np.pi * x) ** 0.7
    grain = 0.55 + 0.45 * np.interp(t, np.linspace(0, dur, 46), rng.uniform(0, 1, 46))     # lumpy, not smooth
    thud = np.sin(sweep(55.0 + 60.0 * np.exp(-t * 20))) * np.exp(-t * 12)
    low = noise(n, 44, 70, 260) * np.exp(-t * 5)
    sig = 1.1 * grit * grain * np.exp(-t * 3.2) + 0.5 * thud + 0.45 * low
    return sig * np.minimum(t / 0.006, 1.0) * np.clip((dur - t) / 0.12, 0.0, 1.0)


def gull(seed):
    """A few falling 'kyow' cries."""
    rng = np.random.default_rng(seed)
    cries = int(rng.integers(3, 6))
    out = np.zeros(int(2.0 * RATE))
    at = 0.0
    for _ in range(cries):
        length = rng.uniform(0.16, 0.3)
        t = tt(length)
        top = rng.uniform(2300, 2800)
        f = np.interp(t / length, [0, 0.15, 1.0], [top * 0.85, top, top * 0.6])
        ph = sweep(f)
        cry = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.sin(np.pi * t / length) ** 0.6
        i = int(at * RATE)
        out[i:i + len(cry)] += cry
        at += length + rng.uniform(0.04, 0.12)
    return out[:int(at * RATE)]


def surf():
    """Waves rolling in and hissing back, with far-off gulls. Three big waves and two small ones a loop."""
    dur = 20.0
    n = int(round(dur * RATE))
    t = np.arange(n) / RATE

    def swell(cycles, shift):
        ph = (t / dur * cycles + shift) % 1.0
        rise = (ph / 0.45) ** 2
        fall = np.exp(-(ph - 0.45) * 5.0) * (1.0 - ph) / 0.55
        return np.where(ph < 0.45, rise, fall)

    low = noise(n, 51, 120, 500)
    mid = noise(n, 52, 400, 1800)
    hiss = noise(n, 53, 1800, 6500)
    sig = (low * (0.25 + 0.75 * swell(3, 0.0))
           + 0.8 * mid * (0.15 + 0.85 * swell(3, 0.97))
           + 0.55 * hiss * (0.12 + 0.88 * swell(3, 0.90))          # the foam comes a moment later
           + 0.35 * mid * swell(2, 0.3) + 0.25 * hiss * swell(2, 0.22))
    for seed, at, level in ((61, 2.6, 0.16), (62, 9.3, 0.10), (63, 15.4, 0.13)):
        add(sig, at, level * gull(seed))
    return sig


# ---------------------------------------------------------------- output

def write(name, sig):
    path = os.path.abspath(os.path.join(OUT, name + '.wav'))
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(np.round(sig * 32767).astype(np.int16).tobytes())
    print('%s  %.2f s  peak %.1f dBFS' % (path, len(sig) / RATE, 20 * np.log10(np.max(np.abs(sig)))))


def save_shot(name, sig, peak=0.89):
    """A one-shot: no offset, short fades so it can't click, peak about -1 dBFS."""
    sig = sig - np.mean(sig)
    a, r = int(0.002 * RATE), int(0.006 * RATE)
    sig[:a] *= np.linspace(0, 1, a)
    sig[-r:] *= np.linspace(1, 0, r)
    write(name, sig / np.max(np.abs(sig)) * peak)


def save_loop(name, sig, peak=0.707, limit=False):
    """A loop: no fades (they would break the join), peak about -3 dBFS."""
    sig = sig - np.mean(sig)
    if limit:                                               # tame drum peaks so the tune sits louder
        sig = np.tanh(sig / (4.0 * np.sqrt(np.mean(sig ** 2))))
    write(name, sig / np.max(np.abs(sig)) * peak)


if __name__ == '__main__':
    save_shot('S_Beach_Horn', horn())
    save_shot('S_Beach_Rush', rush())
    save_shot('S_Beach_Crash', crash())
    save_shot('S_Beach_Bank', bank())
    save_shot('S_Beach_Star', star())
    save_shot('S_Beach_Crumble', crumble())
    save_loop('S_Beach_Surf', surf())
    save_loop('S_Music_Beach', music(False), limit=True)
    save_loop('S_Music_BeachIntense', music(True), limit=True)
