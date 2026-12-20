"""Synthesise the Meltdown sounds: the swirl rumble, sink, chimney, gear reverse and driving foundry music.

Run: python Tools/audio/make_foundry_audio.py
  ->  Imports/Audio/Final/
        S_Foundry_Swirl.wav         (10.0 s seamless loop; the game raises its pitch and volume each pull stage)
        S_Foundry_Sink.wav          (1.1 s one-shot)
        S_Foundry_Chimney.wav       (1.1 s one-shot)
        S_Foundry_Reverse.wav       (1.4 s one-shot)
        S_Music_Foundry.wav         (38.4 s seamless loop)
        S_Music_FoundryIntense.wav  (38.4 s seamless loop, same tune and tempo)

Then import to /Game/BallMania/Audio (music: looping, SCL_Music; swirl: looping, SCL_Effects; the rest one-shot).

Loops are seamless because every note is mixed in with add(), which wraps tails round to the start, every steady
tone and wobble fits the loop a whole number of times, and every noise bed is filtered in the frequency domain,
which is periodic by nature.
"""
import os
import wave

import numpy as np

RATE = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'Imports', 'Audio', 'Final')
os.makedirs(OUT, exist_ok=True)

NOTE = {'C': -9, 'C#': -8, 'D': -7, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'Ab': -1, 'A': 0, 'Bb': 1, 'B': 2}


# ---------------------------------------------------------------- shared helpers

def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + (octave - 4) * 12) / 12.0)


def tt(length):
    return np.arange(int(round(length * RATE))) / RATE


def add(buf, start, sig):
    """Mix sig into a loop at start seconds; what runs past the end wraps round to the beginning."""
    n = len(buf)
    i = int(round(start * RATE)) % n
    while len(sig):
        m = min(n - i, len(sig))
        buf[i:i + m] += sig[:m]
        sig = sig[m:]
        i = 0


def put(buf, start, sig):
    """Mix sig into a one-shot at start seconds; what runs past the end is cut (the save fades the end)."""
    i = int(round(start * RATE))
    m = min(len(buf) - i, len(sig))
    if m > 0:
        buf[i:i + m] += sig[:m]


def band_noise(n, seed, low, high):
    """Noise between about low and high Hz, peak 1. Filtered by FFT, so it is periodic over n samples."""
    spec = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    width = np.log(high / low) / 2.0
    spec *= np.exp(-0.5 * ((np.log(np.maximum(f, 1.0)) - np.log(np.sqrt(low * high))) / width) ** 2)
    spec[0] = 0.0
    sig = np.fft.irfft(spec, n)
    return sig / (np.max(np.abs(sig)) + 1e-9)


def slow(n, seed, max_hz):
    """A slow random wobble between -1 and 1, periodic over n samples."""
    spec = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    spec *= np.exp(-(f / max_hz) ** 2)
    spec[0] = 0.0
    sig = np.fft.irfft(spec, n)
    return sig / (np.max(np.abs(sig)) + 1e-9)


def sweep_noise(n, seed, f0, f1, steps=5):
    """Noise whose centre glides from f0 to f1: a cross-fade through a row of bands."""
    x = np.linspace(0.0, 1.0, n) * (steps - 1)
    out = np.zeros(n)
    for i, c in enumerate(np.geomspace(f0, f1, steps)):
        out += np.clip(1.0 - np.abs(x - i), 0.0, 1.0) * band_noise(n, seed + i, c / 1.4, c * 1.4)
    return out


def glide(t, times, freqs):
    """Phase of a tone whose pitch follows the given points (log interpolation)."""
    return 2 * np.pi * np.cumsum(np.exp(np.interp(t, times, np.log(freqs)))) / RATE


def burst(seed, length, low, high, decay, attack=0.002):
    t = tt(length)
    return band_noise(len(t), seed, low, high) * np.exp(-t * decay) * np.minimum(t / attack, 1.0)


def reverb_loop(buf, seed, decay, mix):
    """A wash of echoes on a loop. The convolution is circular, so the loop stays seamless."""
    n = len(buf)
    t = tt(decay)
    ir = np.zeros(n)
    ir[:len(t)] = np.random.default_rng(seed).standard_normal(len(t)) * np.exp(-t * 6.9 / decay)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.fft.irfft(np.fft.rfft(buf) * np.fft.rfft(ir), n)
    return buf + mix * wet


def lowpass_loop(buf, cutoff):
    f = np.fft.rfftfreq(len(buf), 1.0 / RATE)
    return np.fft.irfft(np.fft.rfft(buf) / (1.0 + (f / cutoff) ** 4), len(buf))


def babble(dur, seed, voices, low_f0, high_f0):
    """A crowd: many voices each saying a run of vowel-like syllables. Periodic over dur."""
    n = int(round(dur * RATE))
    buf = np.zeros(n)
    rng = np.random.default_rng(seed)
    for _ in range(voices):
        base = rng.uniform(low_f0, high_f0)
        level = rng.uniform(0.4, 1.0)
        pos = rng.uniform(0, dur)
        end = pos + dur
        while pos < end:
            length = rng.uniform(0.11, 0.3)
            t = tt(length)
            f0 = base * rng.uniform(0.85, 1.2)
            phase = glide(t, [0, length], [f0, f0 * rng.uniform(0.85, 1.18)])
            k = np.arange(1, int(3400 / (f0 * 1.2)) + 1)[:, None]
            f1, f2 = rng.uniform(300, 800), rng.uniform(900, 2300)
            amp = (np.exp(-((k * f0 - f1) / 130.0) ** 2) + 0.6 * np.exp(-((k * f0 - f2) / 220.0) ** 2) + 0.03) / k ** 0.5
            syl = np.sum(amp * np.sin(k * phase + rng.uniform(0, 6.28, k.shape)), axis=0)
            add(buf, pos, level * rng.uniform(0.5, 1.0) * syl * np.sin(np.pi * t / length) ** 0.8)
            pos += length * rng.uniform(0.9, 1.1) + (rng.uniform(0.3, 1.4) if rng.random() < 0.22 else 0.0)
    return buf / (np.max(np.abs(buf)) + 1e-9)


def save(name, sig, peak, loop):
    """Loops: about -3 dBFS, DC removed. One-shots: about -1 dBFS, rumble below 25 Hz removed, ends faded."""
    sig = np.asarray(sig, dtype=float)
    if loop:
        sig = sig - np.mean(sig)
    else:
        f = np.fft.rfftfreq(len(sig), 1.0 / RATE)
        sig = np.fft.irfft(np.fft.rfft(sig) * (f ** 2 / (f ** 2 + 25.0 ** 2)), len(sig))
        t = np.arange(len(sig)) / RATE
        sig = sig * np.minimum(t / 0.003, 1.0) * np.clip((t[-1] - t) / 0.03, 0.0, 1.0)
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * peak
    path = os.path.abspath(os.path.join(OUT, name + '.wav'))
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(np.round(sig * 32767).astype(np.int16).tobytes())
    print(path, '%.2f s' % (len(sig) / RATE))


def soften(sig):
    """Gentle saturation so drum peaks don't leave the tune quiet. No memory, so a loop stays a loop."""
    sig = sig / (np.max(np.abs(sig)) + 1e-9)
    return np.tanh(1.5 * sig)


def parse(bar):
    """'E5:1 G5:2 -:1' -> [(name, octave, units)]; '-' is a rest."""
    out = []
    for tok in bar.split():
        pitch, units = tok.split(':')
        out.append((None, 0, float(units)) if pitch == '-' else (pitch[:-1], int(pitch[-1]), float(units)))
    return out


# ---------------------------------------------------------------- effects

def swirl():
    """A clean churning rumble. The 55 Hz tone and its harmonics give it a pitch, so the game's pitch rise
    per pull stage is heard; the churned mid band keeps it audible on small speakers."""
    dur = 10.0
    n = int(round(dur * RATE))
    t = np.arange(n) / RATE
    rng = np.random.default_rng(1)

    def turn(cycles, phase=0.0):                         # a wobble that fits the loop exactly
        return np.sin(2 * np.pi * cycles * t / dur + phase)

    tone = sum(np.sin(2 * np.pi * 55.0 * k * t + rng.uniform(0, 6.28)) / k ** 1.2 for k in range(1, 11))
    tone /= np.max(np.abs(tone))
    low = band_noise(n, 2, 45, 140)
    mid = band_noise(n, 3, 350, 1100)
    high = band_noise(n, 4, 1200, 2600)
    return (0.5 * low * (0.8 + 0.2 * turn(9))
            + 0.4 * tone * (0.78 + 0.22 * turn(17, 1.0))
            + 0.6 * mid * (0.65 + 0.35 * turn(17))        # 1.7 turns a second: the churn
            + 0.2 * high * (0.6 + 0.4 * turn(17, 2.2)))


def sink():
    """A deep gloop (a glug down, then the bubble's pitch shooting up), a second small bubble, then a hiss."""
    dur = 1.1
    t = tt(dur)
    p = glide(t, [0, 0.10, 0.30, dur], [170, 90, 420, 420])
    buf = (np.sin(p) + 0.3 * np.sin(2 * p)) * np.minimum(t / 0.008, 1.0) * np.exp(-np.maximum(t - 0.2, 0.0) * 18.0)
    bt = tt(0.2)
    put(buf, 0.33, 0.5 * np.sin(glide(bt, [0, 0.12, 0.2], [110, 380, 380])) * np.minimum(bt / 0.006, 1.0) * np.exp(-np.maximum(bt - 0.08, 0.0) * 30.0))
    ht = tt(dur - 0.3)
    put(buf, 0.3, 0.9 * band_noise(len(ht), 5, 3000, 9000) * np.minimum(ht / 0.04, 1.0) * np.exp(-ht * 4.5))
    return buf


def chimney():
    """A two-part cough from the stack, a thump, then the ember's whoosh rising away."""
    dur = 1.1
    t = tt(dur)
    cough = band_noise(len(t), 10, 180, 900) * (np.exp(-((t - 0.03) / 0.02) ** 2) + 0.8 * np.exp(-((t - 0.13) / 0.035) ** 2))
    buf = cough
    tt_ = tt(0.4)
    put(buf, 0.1, 0.8 * np.sin(glide(tt_, [0, 0.1, 0.4], [95, 55, 50])) * np.exp(-tt_ * 14.0) * np.minimum(tt_ / 0.003, 1.0))
    wt = tt(0.93)
    put(buf, 0.15, 1.4 * sweep_noise(len(wt), 11, 300, 3600) * np.minimum(wt / 0.08, 1.0) * np.exp(-wt * 3.2))
    return buf


def clank(pitch=1.0, length=0.8):
    t = tt(length)
    parts = ((196, 1.0, 5), (523, 0.8, 6), (811, 0.7, 8), (1240, 0.6, 10), (1730, 0.5, 13), (2480, 0.35, 17), (3350, 0.25, 22))
    ring = sum(a * np.sin(2 * np.pi * f * pitch * t + i) * np.exp(-t * d) for i, (f, a, d) in enumerate(parts))
    thud = np.sin(glide(t, [0, 0.08, length], [85, 45, 45])) * np.exp(-t * 10.0)
    return (ring + 1.2 * thud) * np.minimum(t / 0.001, 1.0) + 1.5 * burst(20, length, 500, 5000, 60.0, 0.0005)


def reverse():
    """Gears grind to a stop (a ratchet slowing over a rough scrape), a heavy clank, a second as they bite."""
    dur = 1.4
    buf = np.zeros(len(tt(dur)))
    pos, i = 0.0, 0
    while pos < 0.52:
        x = pos / 0.52
        ct = tt(0.03)
        tooth = (np.sin(2 * np.pi * 1400 * ct) + 0.7 * np.sin(2 * np.pi * 2300 * ct) + 0.4 * np.sin(2 * np.pi * 3700 * ct)) * np.exp(-ct * 120)
        put(buf, pos, (0.6 + 0.2 * (i % 3)) * (tooth + 0.6 * burst(30 + i, 0.03, 800, 4000, 150.0, 0.0005)))
        pos += 1.0 / (45.0 - 33.0 * x)                   # 45 teeth a second down to 12
        i += 1
    gt = tt(0.56)
    put(buf, 0.0, 0.55 * band_noise(len(gt), 40, 200, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(45.0 - 33.0 * gt / 0.56) / RATE)) * np.clip((0.56 - gt) / 0.1, 0.0, 1.0) * np.minimum(gt / 0.02, 1.0))
    put(buf, 0.58, 1.0 * clank())
    put(buf, 0.80, 0.55 * clank(1.19, 0.6))
    t = tt(dur)
    return buf * np.clip((dur - t) / 0.08, 0.0, 1.0)


# ---------------------------------------------------------------- music

BEAT = 0.48                     # 125 bpm, four beats a bar
BARS = 20
STEP = BEAT / 2                 # a quaver
BAR = BEAT * 4
LOOP = BAR * BARS               # 38.4 s
N = int(round(RATE * LOOP))

# E minor. The riff hammers E, G, A; the answer lifts it over C and D. Lengths in quavers.
RIFF = ['E4:2 E4:1 G4:1 A4:2 G4:2', 'B4:3 A4:1 G4:2 E4:2', 'E4:2 E4:1 G4:1 A4:2 G4:2', 'C5:2 B4:2 G4:2 F#4:2']
LIFT = ['G4:2 G4:1 C5:1 E5:2 D5:2', 'D5:3 A4:1 F#4:2 A4:2', 'E5:2 E5:1 D5:1 B4:2 G4:2', 'C5:2 B4:2 G4:2 F#4:2']
TUNE = RIFF + RIFF + LIFT + RIFF + LIFT
RIFF_BASS = [[('E', 2)] * 8, [('E', 2)] * 8, [('E', 2)] * 8, [('C', 3)] * 4 + [('B', 2)] * 4]
LIFT_BASS = [[('C', 3)] * 8, [('D', 3)] * 8, [('E', 2)] * 8, [('C', 3)] * 4 + [('B', 2)] * 4]
BASS = RIFF_BASS + RIFF_BASS + LIFT_BASS + RIFF_BASS + LIFT_BASS


def brass(f, length):
    """A bold, slightly rough horn: two voices a hair apart, brightest at the start of the note."""
    t = tt(length)
    env = np.minimum(t / 0.02, 1.0) * (0.8 + 0.2 * np.exp(-t * 8.0)) * np.clip((length - t) / 0.05, 0.0, 1.0)
    sig = sum((np.sin(2 * np.pi * f * k * t) + 0.6 * np.sin(2 * np.pi * f * 1.005 * k * t + k)) / k ** 1.15
              for k in range(1, 11))
    return sig * env


def bass_note(f, length):
    t = tt(length)
    sig = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 9)) + 0.8 * np.sin(2 * np.pi * f * t)
    return sig * np.exp(-t * 5.0) * np.minimum(t / 0.004, 1.0) * np.clip((length - t) / 0.02, 0.0, 1.0)


def kick(length=0.3):
    t = tt(length)
    return np.sin(2 * np.pi * np.cumsum(48.0 + 120.0 * np.exp(-t * 26.0)) / RATE) * np.exp(-t * 11.0) * np.minimum(t / 0.002, 1.0)


def anvil(pitch=1.0, length=0.5):
    """Hammer on iron: a hard tick and a short clashing ring."""
    t = tt(length)
    parts = ((880, 1.0, 9), (2100, 0.8, 12), (2430, 0.6, 14), (3900, 0.4, 18), (4760, 0.25, 25))
    ring = sum(a * np.sin(2 * np.pi * f * pitch * t + i) * np.exp(-t * d) for i, (f, a, d) in enumerate(parts))
    return ring * np.minimum(t / 0.001, 1.0) + 0.8 * burst(50, length, 2000, 8000, 250.0, 0.0004)


def track(intense):
    buf = np.zeros(N)
    hats = [burst(60 + i, 0.05, 6000, 12000, 80.0, 0.0008) for i in range(4)]
    snare = burst(70, 0.14, 700, 5000, 30.0, 0.001)
    steam = burst(71, 0.4, 2500, 8000, 10.0, 0.03)
    for bar in range(BARS):
        bar_t = bar * BAR
        # the heavy pulse: a kick on every beat, the hammer on two and four
        for b in range(4):
            add(buf, bar_t + b * BEAT, 0.6 * kick())
            if b in (1, 3):
                add(buf, bar_t + b * BEAT, 0.16 * anvil())
                if intense:
                    add(buf, bar_t + b * BEAT, 0.2 * snare)
            if intense:
                add(buf, bar_t + b * BEAT + STEP, 0.06 * anvil(1.5, 0.25))       # a lighter hammer between the beats
                for q in range(4):
                    add(buf, bar_t + b * BEAT + q * STEP / 2, (0.05 if q % 2 == 0 else 0.03) * hats[q])
            else:
                add(buf, bar_t + b * BEAT + STEP, 0.04 * hats[b])
        if bar % 4 == 3:
            add(buf, bar_t + 3.5 * BEAT, 0.07 * steam)                           # a puff of steam into the next phrase
        # bass: quavers, or semiquavers jumping the octave when it gets urgent
        for s, (name, octave) in enumerate(BASS[bar]):
            f = hz(name, octave)
            add(buf, bar_t + s * STEP, (0.24 if s % 2 == 0 else 0.16) * bass_note(f, STEP * (0.5 if intense else 0.9)))
            if intense:
                add(buf, bar_t + s * STEP + STEP / 2, 0.16 * bass_note(f * 2, STEP * 0.45))
        # the tune
        pos = 0.0
        for name, octave, units in parse(TUNE[bar]):
            if name:
                f = hz(name, octave)
                add(buf, bar_t + pos * STEP, 0.22 * brass(f, units * STEP * 0.88))
                if intense:
                    add(buf, bar_t + pos * STEP, 0.1 * brass(f * 2, units * STEP * 0.7))
            pos += units
    return soften(buf)


if __name__ == '__main__':
    save('S_Foundry_Swirl', swirl(), 0.707, True)
    save('S_Foundry_Sink', sink(), 0.89, False)
    save('S_Foundry_Chimney', chimney(), 0.89, False)
    save('S_Foundry_Reverse', reverse(), 0.89, False)
    save('S_Music_Foundry', track(False), 0.707, True)
    save('S_Music_FoundryIntense', track(True), 0.707, True)
