"""Synthesise the Mole in One sounds: the dig rumble, the mole popping up, the putt, the sink, the spit,
the golden mole's fanfare, a birdsong loop, and a lilting whistled tune with a more urgent version of itself.

Run: python Tools/audio/make_garden_audio.py
  ->  Imports/Audio/Final/
        S_Garden_Dig.wav           (2.0 s seamless loop)
        S_Garden_Pop.wav           (0.45 s one-shot: soil pop, then a squeak)
        S_Garden_Putt.wav          (0.13 s one-shot: wooden tock)
        S_Garden_Sink.wav          (0.4 s one-shot; the game pitches it up with each place)
        S_Garden_Spit.wav          (0.32 s one-shot: "ptoo")
        S_Garden_Gold.wav          (1.4 s one-shot: fanfare)
        S_Garden_Birds.wav         (20.0 s seamless loop)
        S_Music_Garden.wav         (38.4 s seamless loop)
        S_Music_GardenIntense.wav  (38.4 s seamless loop, same tune and tempo)
Then import to /Game/BallMania/Audio (music: looping, SCL_Music; dig and birds: looping, SCL_Effects).

Loops have no click at the join: notes that run past the end are folded back onto the start, noise is shaped
in the frequency domain (periodic by nature), and every wobble fits the loop a whole number of times.
"""
import os
import wave

import numpy as np

RATE = 44100
STEP = 0.2                      # an eighth note; six to a bar (6/8, 100 dotted beats a minute)
BARS = 32
LOOP = STEP * 6 * BARS          # 38.4 s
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

def whistle(f, length):
    """A person whistling: nearly a pure tone, scooping up into the note, with vibrato once it settles."""
    t = tt(length)
    vib = 1.0 + 0.006 * np.sin(TAU * 5.5 * t) * np.clip((t - 0.12) / 0.15, 0, 1)
    scoop = 1.0 - 0.03 * np.exp(-t * 40)
    ph = sweep(f * vib * scoop)
    sig = np.sin(ph) + 0.10 * np.sin(2 * ph) + 0.03 * np.sin(3 * ph)
    env = np.minimum(t / 0.035, 1.0) * np.clip((length - t) / 0.06, 0.0, 1.0)
    return sig * env * env * (3 - 2 * env)                  # smooth ends


def harp(f, length=1.2):
    """A soft pluck."""
    t = tt(length)
    sig = sum(np.sin(TAU * f * k * t) / k ** 2 * np.exp(-t * 1.5 * k) for k in range(1, 6))
    return sig * np.exp(-t * 3.0) * np.minimum(t / 0.004, 1.0) * np.clip((length - t) / 0.05, 0.0, 1.0)


def kalimba(f, length=0.7):
    t = tt(length)
    sig = np.sin(TAU * f * t) + 0.25 * np.sin(TAU * 5.4 * f * t) * np.exp(-t * 35)
    return sig * np.exp(-t * 6.5) * np.minimum(t / 0.003, 1.0)


def soft_bass(f, length=1.0):
    t = tt(length)
    sig = np.sin(TAU * f * t) + 0.5 * np.sin(TAU * 2 * f * t) + 0.15 * np.sin(TAU * 3 * f * t)
    return sig * np.exp(-t * 3.5) * np.minimum(t / 0.012, 1.0) * np.clip((length - t) / 0.08, 0.0, 1.0)


def kick(length=0.18):
    t = tt(length)
    return np.sin(sweep(60.0 + 70.0 * np.exp(-t * 30))) * np.exp(-t * 16) * np.minimum(t / 0.003, 1.0)


def shaker(seed, length=0.06):
    t = tt(length)
    rng = np.random.default_rng(seed)
    return np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 55) * np.minimum(t / 0.006, 1.0)


def block(f, length=0.07):
    t = tt(length)
    return (np.sin(TAU * f * t) + 0.4 * np.sin(TAU * 2.6 * f * t)) * np.exp(-t * 55) * np.minimum(t / 0.001, 1.0)


# ---------------------------------------------------------------- music

ARP = {'G': ('G3', 'D4', 'G4', 'B4'), 'C': ('C4', 'E4', 'G4', 'C5'), 'Em': ('E3', 'B3', 'E4', 'G4'),
       'D': ('D4', 'F#4', 'A4', 'D5')}
ROOT = {'G': 'G2', 'C': 'C3', 'Em': 'E3', 'D': 'D3'}
PROG_A = ['G', 'G', 'C', 'G', 'Em', 'C', 'D', 'G']
PROG_B = ['C', 'G', 'C', 'D', 'Em', 'C', 'D', 'D']
# melody: (eighth-note step in the bar, note, length in eighths)
TUNE_A = [
    [(0, 'D6', 2), (2, 'B5', 1), (3, 'G5', 2), (5, 'B5', 1)],
    [(0, 'D6', 3), (3, 'B5', 3)],
    [(0, 'E6', 2), (2, 'C6', 1), (3, 'G5', 2), (5, 'C6', 1)],
    [(0, 'D6', 5)],
    [(0, 'E6', 2), (2, 'G6', 1), (3, 'E6', 2), (5, 'D6', 1)],
    [(0, 'C6', 2), (2, 'E6', 1), (3, 'C6', 2), (5, 'B5', 1)],
    [(0, 'A5', 2), (2, 'B5', 1), (3, 'C6', 2), (5, 'A5', 1)],
    [(0, 'G5', 5)],
]
TUNE_B = [
    [(0, 'E6', 2), (2, 'E6', 1), (3, 'G6', 2), (5, 'E6', 1)],
    [(0, 'D6', 3), (3, 'B5', 2), (5, 'D6', 1)],
    [(0, 'C6', 2), (2, 'C6', 1), (3, 'E6', 2), (5, 'C6', 1)],
    [(0, 'A5', 3), (3, 'D6', 3)],
    [(0, 'G6', 2), (2, 'E6', 1), (3, 'B5', 2), (5, 'E6', 1)],
    [(0, 'E6', 2), (2, 'C6', 1), (3, 'E6', 2), (5, 'G6', 1)],
    [(0, 'F#6', 3), (3, 'A5', 1), (4, 'B5', 1), (5, 'C6', 1)],
    [(0, 'D6', 5)],
]
FORM = [(TUNE_A, PROG_A), (TUNE_A, PROG_A), (TUNE_B, PROG_B), (TUNE_A, PROG_A)]


def music(intense):
    buf = np.zeros(N)
    for bar in range(BARS):
        bar_t = bar * STEP * 6
        verse = bar // 8
        tune, prog = FORM[verse]
        chord = prog[bar % 8]
        for s, name, length in tune[bar % 8]:
            add(buf, bar_t + s * STEP, 0.16 * whistle(p(name), length * STEP * 0.96))
            if verse == 1 or verse == 3:                    # second time round a kalimba joins an octave down
                add(buf, bar_t + s * STEP, 0.13 * kalimba(p(name) / 2))
            if intense:                                     # and a bright one an octave up when it gets urgent
                add(buf, bar_t + s * STEP, 0.06 * kalimba(p(name) * 2, 0.4))
        notes = ARP[chord]
        if intense:                                         # the harp runs twice as fast
            for s in range(12):
                name = notes[(0, 1, 2, 3, 2, 1)[s % 6]]
                add(buf, bar_t + s * STEP / 2, (0.17 if s % 6 == 0 else 0.11) * harp(p(name), 0.8))
        else:
            for s in range(6):
                name = notes[(0, 1, 2, 3, 2, 1)[s]]
                add(buf, bar_t + s * STEP, (0.20 if s % 3 == 0 else 0.13) * harp(p(name)))
        add(buf, bar_t, 0.22 * soft_bass(p(ROOT[chord])))
        if intense:
            add(buf, bar_t + 3 * STEP, 0.17 * soft_bass(p(ROOT[chord]) * 1.5, 0.5))     # the fifth, on the second beat
            add(buf, bar_t, 0.20 * kick())
            add(buf, bar_t + 3 * STEP, 0.07 * block(1300.0))
            for s in range(6):
                add(buf, bar_t + s * STEP, (0.045 if s % 3 == 0 else 0.028) * shaker(bar * 6 + s))
    return buf


# ---------------------------------------------------------------- effects

def dig():
    """Soil being churned: a low rumble that throbs, with gritty crunches on top so it is heard on small speakers."""
    dur = 2.0
    n = int(round(dur * RATE))
    t = np.arange(n) / RATE
    rng = np.random.default_rng(31)
    rumble = noise(n, 32, 70, 240) * (0.7 + 0.3 * np.sin(TAU * 5 * t))            # 10 throbs a loop
    grit = noise(n, 33, 700, 2600) * (0.5 + 0.5 * np.sin(TAU * 7 * t + 1.0)) ** 2  # 14 scrapes a loop
    buf = 0.5 * rumble + 0.85 * grit
    for _ in range(60):                                     # stones and roots
        st = tt(0.03)
        grain = rng.standard_normal(len(st)) * np.sin(TAU * rng.uniform(900, 3200) * st) * np.exp(-st * 170)
        grain *= np.minimum(st / 0.001, 1.0)
        add(buf, rng.uniform(0, dur), rng.uniform(0.08, 0.2) * grain)
    return buf


def pop():
    """Soil bursts (a quick rising 'bup' and a spray of dirt), then the mole squeaks."""
    dur = 0.45
    t = tt(dur)
    n = len(t)
    bup = np.sin(sweep(np.interp(t, [0, 0.05, dur], [180, 680, 680]))) * np.exp(-t * 38)
    dirt = noise(n, 34, 300, 2500, 0.8) * np.exp(-t * 22)
    at = 0.14
    length = 0.25
    ts = np.clip(t - at, 0, length)
    f = np.interp(ts, [0, 0.06, 0.14, length], [1900, 2900, 2500, 2100]) + 70 * np.sin(TAU * 28 * ts)
    ph = sweep(f)
    squeak = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * np.sin(np.pi * ts / length) ** 0.7
    return 1.0 * bup + 0.6 * dirt + 0.7 * squeak


def putt():
    """A soft wooden tock, like a mallet on a croquet ball."""
    dur = 0.13
    t = tt(dur)
    sig = (np.sin(TAU * 520 * t) * np.exp(-t * 42)
           + 0.5 * np.sin(TAU * 1380 * t) * np.exp(-t * 70)
           + 0.2 * np.sin(TAU * 2450 * t) * np.exp(-t * 120))
    return sig * np.minimum(t / 0.002, 1.0) * np.clip((dur - t) / 0.03, 0.0, 1.0)


def sink():
    """A deep plop: the pitch dips then bubbles up, as a drop does in water."""
    dur = 0.4
    t = tt(dur)
    ph = sweep(np.interp(t, [0, 0.05, 0.16, dur], [220, 120, 360, 420]))
    tone = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.exp(-t * 11)
    thud = noise(len(t), 35, 80, 300) * np.exp(-t * 30)
    return (tone + 0.5 * thud) * np.minimum(t / 0.004, 1.0) * np.clip((dur - t) / 0.05, 0.0, 1.0)


def spit():
    """'Ptoo': a burst of air on the lips, then a voice-like note that drops fast."""
    dur = 0.32
    t = tt(dur)
    n = len(t)
    ph = sweep(650.0 * np.exp(-t * 7) + 180.0)
    too = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.minimum(t / 0.012, 1.0) * np.exp(-t * 9)
    puh = noise(n, 36, 1000, 6000, 0.7) * np.exp(-t * 110)
    air = noise(n, 37, 800, 3000) * np.exp(-t * 14)
    return (too + 0.9 * puh + 0.3 * air) * np.clip((dur - t) / 0.04, 0.0, 1.0)


def brass(f, length):
    t = tt(length)
    vib = 1.0 + 0.004 * np.sin(TAU * 6 * t) * np.clip((t - 0.15) / 0.1, 0, 1)
    ph = sweep(f * vib)
    sig = sum(np.sin(k * ph) / k for k in range(1, 7))
    return sig * np.minimum(t / 0.015, 1.0) * np.clip((length - t) / 0.08, 0.0, 1.0)


def gold():
    """Ta-ta-ta-TAAA: a G major chord climbed in three quick notes, the top one held over the chord, with sparkles."""
    dur = 1.4
    buf = np.zeros(len(tt(dur)))

    def put(at, sig, level):
        i = int(at * RATE)
        m = min(len(sig), len(buf) - i)
        buf[i:i + m] += level * sig[:m]

    for i, name in enumerate(('G5', 'B5', 'D6')):
        put(i * 0.12, brass(p(name), 0.115), 0.8)
    put(0.36, brass(p('G6'), 0.95), 1.0)
    for name in ('G5', 'B5', 'D6'):
        put(0.36, brass(p(name), 0.95), 0.3)
    for at, name in ((0.5, 'D7'), (0.62, 'G7'), (0.74, 'B7')):
        t = tt(0.5)
        put(at, np.sin(TAU * p(name) * t) * np.exp(-t * 10) * np.minimum(t / 0.002, 1.0), 0.25)
    t = tt(dur)
    return buf * np.clip((dur - t) / 0.12, 0.0, 1.0)


def tweets(rng):
    """A run of quick chirps that each slide up or down."""
    out = np.zeros(int(1.5 * RATE))
    at = 0.0
    lo, hi = rng.uniform(2800, 3600), rng.uniform(4200, 5200)
    if rng.random() < 0.4:
        lo, hi = hi, lo
    for _ in range(int(rng.integers(3, 7))):
        length = rng.uniform(0.05, 0.09)
        t = tt(length)
        chirp = np.sin(sweep(np.linspace(lo, hi, len(t)))) * np.sin(np.pi * t / length) ** 2
        i = int(at * RATE)
        out[i:i + len(chirp)] += chirp
        at += length + rng.uniform(0.03, 0.08)
    return out[:int(at * RATE)]


def warble(rng):
    length = rng.uniform(0.4, 0.7)
    t = tt(length)
    f = rng.uniform(2800, 3600) + rng.uniform(300, 600) * np.sin(TAU * rng.uniform(14, 22) * t)
    return np.sin(sweep(f)) * np.sin(np.pi * t / length) ** 0.8


def tee_too(rng):
    """Two notes back and forth, like a great tit."""
    out = np.zeros(int(1.5 * RATE))
    high = rng.uniform(3900, 4500)
    at = 0.0
    for k in range(2 * int(rng.integers(2, 4))):
        t = tt(0.12)
        f = high if k % 2 == 0 else high * 0.78
        note = np.sin(TAU * f * t) * np.sin(np.pi * t / 0.12) ** 0.6
        i = int(at * RATE)
        out[i:i + len(note)] += note
        at += 0.15
    return out[:int(at * RATE)]


def coo(rng):
    """A wood pigeon, low and round: coo COO coo, coo-coo."""
    out = np.zeros(int(2.4 * RATE))
    base = rng.uniform(430, 480)
    for at, length, level in ((0.0, 0.28, 0.7), (0.38, 0.45, 1.0), (0.93, 0.28, 0.8), (1.4, 0.2, 0.7), (1.68, 0.3, 0.8)):
        t = tt(length)
        ph = sweep(base * (1.0 + 0.05 * np.sin(np.pi * t / length)))
        note = (np.sin(ph) + 0.2 * np.sin(2 * ph)) * np.sin(np.pi * t / length) ** 0.8
        i = int(at * RATE)
        out[i:i + len(note)] += level * note
    return out[:int(2.0 * RATE)]


def birds():
    """A quiet garden: a breath of air in the leaves, and birds near and far."""
    dur = 20.0
    n = int(round(dur * RATE))
    t = np.arange(n) / RATE
    rng = np.random.default_rng(38)
    buf = 0.035 * noise(n, 39, 2000, 7000) * (0.6 + 0.4 * np.sin(TAU * 2 * t / dur))
    buf += 0.03 * noise(n, 40, 200, 700) * (0.6 + 0.4 * np.sin(TAU * 3 * t / dur + 1.0))
    kinds = [tweets, warble, tee_too, tweets, warble, tweets, tee_too, tweets, warble, tweets, tee_too, tweets,
             warble, tweets]
    slot = dur / len(kinds)
    for k, kind in enumerate(kinds):
        add(buf, k * slot + rng.uniform(0, slot * 0.7), rng.uniform(0.12, 0.6) * kind(rng))
    for at in (4.2, 13.1):
        add(buf, at, 0.16 * coo(rng))
    return buf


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
    if limit:                                               # tame peaks so the tune sits louder
        sig = np.tanh(sig / (4.0 * np.sqrt(np.mean(sig ** 2))))
    write(name, sig / np.max(np.abs(sig)) * peak)


if __name__ == '__main__':
    save_loop('S_Garden_Dig', dig())
    save_shot('S_Garden_Pop', pop())
    save_shot('S_Garden_Putt', putt())
    save_shot('S_Garden_Sink', sink())
    save_shot('S_Garden_Spit', spit())
    save_shot('S_Garden_Gold', gold())
    save_loop('S_Garden_Birds', birds())
    save_loop('S_Music_Garden', music(False), limit=True)
    save_loop('S_Music_GardenIntense', music(True), limit=True)
