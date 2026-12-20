"""Synthesise the Rock Paper Stampede sounds: three catches, the flip, the hunter-near tick, the school bell,
the ruler scrape, and a toy-piano and pizzicato tune with a more urgent version of itself.

Run: python Tools/audio/make_desk_audio.py
  ->  Imports/Audio/Final/
        S_RPS_CatchRock.wav        (0.22 s one-shot: stone clunk)
        S_RPS_CatchPaper.wav       (0.32 s one-shot: rustle, then slap)
        S_RPS_CatchScissors.wav    (0.22 s one-shot: blades slide, then snip)
        S_RPS_Flip.wav             (0.42 s one-shot: pop and whoosh)
        S_RPS_Near.wav             (0.42 s one-shot: lub-dub with a tick on each beat)
        S_RPS_Bell.wav             (2.4 s one-shot: two rings)
        S_RPS_Ruler.wav            (2.0 s seamless loop)
        S_Music_Desk.wav           (38.4 s seamless loop)
        S_Music_DeskIntense.wav    (38.4 s seamless loop, same tune and tempo)
Then import to /Game/BallMania/Audio (music: looping, SCL_Music; ruler: looping, SCL_Effects).

Loops have no click at the join: notes that run past the end are folded back onto the start, noise is shaped
in the frequency domain (periodic by nature), and every wobble fits the loop a whole number of times.
"""
import os
import wave

import numpy as np

RATE = 44100
BEAT = 0.4                      # 150 bpm
BARS = 24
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

def toy_piano(f, length=0.9):
    """Struck metal tines: a clear note with a glassy, slightly out-of-tune top that dies at once."""
    t = tt(length)
    sig = (np.sin(TAU * f * t)
           + 0.35 * np.sin(TAU * 2 * f * t) * np.exp(-t * 5)
           + 0.22 * np.sin(TAU * 3.01 * f * t) * np.exp(-t * 9)
           + 0.18 * np.sin(TAU * 5.4 * f * t) * np.exp(-t * 30))
    return sig * np.exp(-t * 5.5) * np.minimum(t / 0.002, 1.0)


def pizz(f, length=0.5):
    """A plucked string: the higher the harmonic, the sooner it goes."""
    t = tt(length)
    sig = sum(np.sin(TAU * f * k * t) / k * np.exp(-t * (5.0 + 3.0 * k)) for k in range(1, 7))
    return sig * np.minimum(t / 0.003, 1.0) * np.clip((length - t) / 0.02, 0.0, 1.0)


def glock(f, length=0.5):
    t = tt(length)
    sig = np.sin(TAU * f * t) + 0.3 * np.sin(TAU * 2.76 * f * t) * np.exp(-t * 14)
    return sig * np.exp(-t * 9) * np.minimum(t / 0.002, 1.0)


def block(f, length=0.07):
    t = tt(length)
    return (np.sin(TAU * f * t) + 0.4 * np.sin(TAU * 2.6 * f * t)) * np.exp(-t * 55) * np.minimum(t / 0.001, 1.0)


def kick(length=0.18):
    t = tt(length)
    return np.sin(sweep(60.0 + 80.0 * np.exp(-t * 32))) * np.exp(-t * 16) * np.minimum(t / 0.002, 1.0)


def shaker(seed, length=0.05):
    t = tt(length)
    rng = np.random.default_rng(seed)
    return np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 70) * np.minimum(t / 0.003, 1.0)


def rim(seed, length=0.1):
    t = tt(length)
    rng = np.random.default_rng(seed)
    return (rng.standard_normal(len(t)) * np.sin(TAU * 1900 * t) * np.exp(-t * 45)
            + 0.6 * np.sin(TAU * 420 * t) * np.exp(-t * 40)) * np.minimum(t / 0.001, 1.0)


# ---------------------------------------------------------------- music

CHORD = {'F': ('F4', 'A4', 'C5'), 'Dm': ('F4', 'A4', 'D5'), 'Bb': ('F4', 'Bb4', 'D5'), 'C': ('E4', 'G4', 'C5')}
ROOT = {'F': ('F2', 'C3'), 'Dm': ('D3', 'A2'), 'Bb': ('Bb2', 'F3'), 'C': ('C3', 'G2')}     # bass and its fifth
# eight bars, two chords a bar
PROG = [('F', 'F'), ('Dm', 'Dm'), ('Bb', 'Bb'), ('C', 'C'), ('F', 'F'), ('Dm', 'Dm'), ('Bb', 'C'), ('F', 'F')]
# melody: (eighth-note step in the bar, note)
TUNE = [
    [(0, 'A5'), (2, 'C6'), (4, 'A5'), (6, 'F5')],
    [(0, 'D5'), (1, 'F5'), (2, 'A5'), (4, 'D6'), (6, 'A5')],
    [(0, 'Bb5'), (2, 'D6'), (4, 'Bb5'), (6, 'G5')],
    [(0, 'G5'), (1, 'A5'), (2, 'Bb5'), (3, 'C6'), (4, 'E6'), (6, 'C6')],
    [(0, 'F6'), (2, 'C6'), (4, 'A5'), (6, 'C6')],
    [(0, 'D6'), (1, 'C6'), (2, 'A5'), (4, 'F5'), (6, 'A5')],
    [(0, 'Bb5'), (2, 'D6'), (4, 'C6'), (6, 'E5')],
    [(0, 'F5'), (2, 'A5'), (3, 'C6'), (4, 'F6')],
]


def music(intense):
    buf = np.zeros(N)
    step = BEAT / 2
    for bar in range(BARS):
        bar_t = bar * BEAT * 4
        verse = bar // 8                    # 0: toy piano; 1: plucked strings answer an octave down; 2: both
        for s, name in TUNE[bar % 8]:
            if verse != 1:
                add(buf, bar_t + s * step, 0.30 * toy_piano(p(name)))
            if verse != 0:
                add(buf, bar_t + s * step, (0.34 if verse == 1 else 0.2) * pizz(p(name) / 2, 0.6))
            if intense:                                     # the same line an octave up, on a glockenspiel
                add(buf, bar_t + s * step, 0.085 * glock(p(name) * 2))
        for half, chord in enumerate(PROG[bar % 8]):
            half_t = bar_t + half * BEAT * 2
            root, fifth = ROOT[chord]
            low = fifth if half == 1 and PROG[bar % 8][0] == chord else root
            if intense:                                     # polka: bass on every beat, chords between
                add(buf, half_t, 0.30 * pizz(p(root), 0.4))
                add(buf, half_t + BEAT, 0.27 * pizz(p(fifth), 0.4))
                for s in (1, 3):
                    for name in CHORD[chord]:
                        add(buf, half_t + s * step, 0.10 * pizz(p(name), 0.3))
            else:                                           # oom-pah: bass, chord, bass, chord
                add(buf, half_t, 0.36 * pizz(p(low), 0.6))
                for name in CHORD[chord]:
                    add(buf, half_t + BEAT, 0.12 * pizz(p(name), 0.4))
        # a clock's tick-tock on the beats
        for b in range(4):
            add(buf, bar_t + b * BEAT, 0.07 * block(1500.0 if b % 2 == 0 else 1150.0))
        if intense:
            for b in range(4):
                add(buf, bar_t + b * BEAT, 0.26 * kick())
                add(buf, bar_t + b * BEAT + step, 0.06 * block(1900.0))
            for s in range(16):
                add(buf, bar_t + s * BEAT / 4, (0.04 if s % 4 == 2 else 0.024) * shaker(bar * 16 + s))
            for b in (1, 3):
                add(buf, bar_t + b * BEAT, 0.10 * rim(bar * 4 + b))
    return buf


# ---------------------------------------------------------------- effects

def catch_rock():
    """Stone on stone: a few dull, unrelated tones that die in a blink, with a hard click on the front."""
    dur = 0.22
    t = tt(dur)
    sig = (1.0 * np.sin(TAU * 185 * t) * np.exp(-t * 30)
           + 0.8 * np.sin(TAU * 430 * t + 0.5) * np.exp(-t * 45)
           + 0.6 * np.sin(TAU * 960 * t + 1.1) * np.exp(-t * 70)
           + 0.35 * np.sin(TAU * 1730 * t) * np.exp(-t * 110))
    sig += 0.7 * noise(len(t), 11, 800, 4000) * np.exp(-t * 220)
    return sig * np.minimum(t / 0.001, 1.0) * np.clip((dur - t) / 0.03, 0.0, 1.0)


def catch_paper():
    """A sheet rustles in, then slaps flat."""
    dur = 0.32
    t = tt(dur)
    n = len(t)
    rng = np.random.default_rng(12)
    slap_at = 0.12
    flutter = 0.35 + 0.65 * np.interp(t, np.linspace(0, dur, 40), rng.uniform(0, 1, 40))
    rustle = noise(n, 13, 2500, 8000) * flutter * np.clip(t / slap_at, 0, 1) ** 1.5 * (t < slap_at)
    ts = np.maximum(t - slap_at, 0)
    slap = (noise(n, 14, 700, 3500, 0.8) * np.exp(-ts * 38) + 0.5 * noise(n, 15, 3000, 9000) * np.exp(-ts * 22)) \
        * (t >= slap_at)
    return (0.45 * rustle + 1.0 * slap) * np.clip((dur - t) / 0.04, 0.0, 1.0)


def catch_scissors():
    """Blades slide shut (a rising hiss), then a bright metal snip."""
    dur = 0.22
    t = tt(dur)
    n = len(t)
    snip_at = 0.09
    slide = noise(n, 16, 3500, 9000) * np.clip(t / snip_at, 0, 1) ** 2 * (t < snip_at)
    ts = np.maximum(t - snip_at, 0)
    ring = sum(a * np.sin(TAU * f * ts) * np.exp(-ts * d)
               for f, a, d in ((2950, 1.0, 38), (4320, 0.7, 50), (6150, 0.45, 70), (1480, 0.35, 60)))
    click = noise(n, 17, 2000, 8000) * np.exp(-ts * 300)
    snip = (ring + 0.9 * click) * (t >= snip_at)
    return (0.5 * slide + 1.0 * snip) * np.clip((dur - t) / 0.03, 0.0, 1.0)


def flip():
    """A rising 'bloop', then air rushing past."""
    dur = 0.42
    t = tt(dur)
    n = len(t)
    pop = np.sin(sweep(np.interp(t, [0, 0.06, dur], [350, 1100, 1100]))) * np.exp(-t * 32)
    x = np.clip((t - 0.04) / (dur - 0.04), 0, 1)
    whoosh = (noise(n, 18, 500, 1800) * (1 - x) + noise(n, 19, 1800, 6000) * x) * np.sin(np.pi * x) ** 2
    return 1.0 * pop + 0.75 * whoosh


def near():
    """Lub-dub, soft and low, with a short wooden tick on each beat so it cuts through the music."""
    dur = 0.42
    buf = np.zeros(len(tt(dur)))
    for at, f0, tick, level in ((0.0, 150.0, 1900.0, 1.0), (0.17, 120.0, 1500.0, 0.78)):
        t = tt(dur - at)
        ph = sweep(f0 * (0.65 + 0.35 * np.exp(-t * 25)))
        thump = sum(np.sin(k * ph) / k for k in range(1, 7)) * np.exp(-t * 17)
        tock = 1.1 * (np.sin(TAU * tick * t) + 0.4 * np.sin(TAU * tick * 1.5 * t)) * np.exp(-t * 45)
        i = int(at * RATE)
        buf[i:i + len(t)] += level * (thump + tock) * np.minimum(t / 0.003, 1.0)
    t = tt(dur)
    return buf * np.clip((dur - t) / 0.04, 0.0, 1.0)


def school_bell():
    """An electric bell: a clapper hammering a steel gong 24 times a second. Two rings."""
    dur = 2.4
    buf = np.zeros(len(tt(dur)))
    t = tt(0.9)
    rng = np.random.default_rng(20)
    strike = sum(a * np.sin(TAU * f * t) * np.exp(-t * d)
                 for f, a, d in ((1480, 1.0, 8), (2370, 0.9, 10), (3210, 0.7, 13), (4150, 0.45, 17), (5560, 0.3, 24)))
    strike += 0.6 * rng.standard_normal(len(t)) * np.exp(-t * 900)          # the clapper's click
    strike *= np.minimum(t / 0.0005, 1.0)
    for ring_at in (0.0, 0.95):
        for k in range(16):                                                 # 16 strikes = 0.67 s a ring
            i = int((ring_at + k / 24.0) * RATE)
            m = min(len(strike), len(buf) - i)
            buf[i:i + m] += strike[:m]
    t = tt(dur)
    return buf * np.clip((dur - t) / 0.25, 0.0, 1.0)


def ruler():
    """Wood dragged over wood: a woody note under gritty noise, juddering as it sticks and slips."""
    dur = 2.0
    n = int(round(dur * RATE))
    t = np.arange(n) / RATE
    frac = (t * 32.0) % 1.0                                 # 64 judders a loop
    judder = np.minimum(frac / 0.08, 1.0) * np.exp(-frac * 3.0)
    drift = 0.8 + 0.2 * np.sin(TAU * 3 * t / dur)
    grit = noise(n, 21, 600, 3200) * (0.35 + 0.65 * judder)
    wood = noise(n, 22, 400, 460, 0.1) + 0.7 * noise(n, 23, 1100, 1250, 0.1)
    low = noise(n, 24, 120, 350)
    return (0.8 * grit + 0.55 * wood * (0.5 + 0.5 * judder) + 0.35 * low) * drift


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
    save_shot('S_RPS_CatchRock', catch_rock())
    save_shot('S_RPS_CatchPaper', catch_paper())
    save_shot('S_RPS_CatchScissors', catch_scissors())
    save_shot('S_RPS_Flip', flip())
    save_shot('S_RPS_Near', near())
    save_shot('S_RPS_Bell', school_bell())
    save_loop('S_RPS_Ruler', ruler())
    save_loop('S_Music_Desk', music(False), limit=True)
    save_loop('S_Music_DeskIntense', music(True), limit=True)
