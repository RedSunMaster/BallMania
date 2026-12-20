"""Synthesise the Shade Parade sounds: dust devil warning, parasol fold, shade chime, market ambience and music.

Run: python Tools/audio/make_bazaar_audio.py
  ->  Imports/Audio/Final/
        S_Bazaar_Devil.wav         (3.0 s one-shot: a whistle rising for 2 s, the telegraph time, then a sandy roar)
        S_Bazaar_Fold.wav          (0.45 s one-shot)
        S_Bazaar_Shade.wav         (0.9 s one-shot)
        S_Bazaar_Crowd.wav         (20.0 s seamless loop)
        S_Music_Bazaar.wav         (38.4 s seamless loop)
        S_Music_BazaarIntense.wav  (38.4 s seamless loop, same tune and tempo)

Then import to /Game/BallMania/Audio (music: looping, SCL_Music; crowd: looping, SCL_Effects; the rest one-shot).

Loops are seamless because every note is mixed in with add(), which wraps tails round to the start, and every
noise bed is filtered (and reverberated) in the frequency domain, which is periodic by nature.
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


# ---------------------------------------------------------------- one-shots

def devil():
    """The warning is the whistle: it climbs two octaves in 2 s and shivers faster as it goes. Then the roar."""
    dur, warn = 3.0, 2.0
    t = tt(dur)
    n = len(t)
    x = np.clip(t / warn, 0.0, 1.0)
    p = glide(t, [0, warn, dur], [700, 2800, 2800])
    p += 0.025 * 1500 / 10.0 * np.sin(2 * np.pi * np.cumsum(6.0 + 8.0 * x) / RATE)        # vibrato, 6 to 14 Hz
    whistle = np.sin(p) + 0.3 * np.sin(2 * p) + 0.15 * np.sin(3 * p)
    shiver = 1.0 - 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(5.0 + 11.0 * x) / RATE))
    whistle *= (0.45 + 0.55 * x) * shiver * np.minimum(t / 0.04, 1.0) * np.clip((warn + 0.05 - t) / 0.05, 0.0, 1.0)
    wt = tt(warn)
    wind = np.zeros(n)
    put(wind, 0.0, sweep_noise(len(wt), 1, 500, 3000) * (0.2 + 0.8 * wt / warn) * np.clip((warn - wt) / 0.05, 0.0, 1.0))
    rt = tt(dur - warn)
    m = len(rt)
    roar = 0.9 * band_noise(m, 7, 150, 900) + 0.6 * band_noise(m, 8, 900, 4000) + 0.25 * band_noise(m, 9, 4000, 9000)
    roar *= (1.0 + 0.4 * np.sin(2 * np.pi * 11.0 * rt)) * np.minimum(rt / 0.05, 1.0) * np.exp(-rt * 2.2)
    buf = 0.8 * whistle + 0.22 * wind
    put(buf, warn, 1.1 * roar)
    return buf


def knock(freqs, decays, length, pitch=1.0):
    t = tt(length)
    return sum(np.sin(2 * np.pi * f * pitch * t) * np.exp(-t * d) / (i + 1) ** 0.5 for i, (f, d) in enumerate(zip(freqs, decays)))


def fold():
    """Canvas: a quick fwip and a sharp snap. Wood: two dry clacks as the ribs close."""
    dur = 0.45
    buf = np.zeros(len(tt(dur)))
    ft = tt(0.07)
    put(buf, 0.0, 0.35 * band_noise(len(ft), 1, 800, 5000) * (ft / 0.07) ** 2)
    st = tt(0.12)
    put(buf, 0.07, burst(2, 0.12, 1200, 7000, 70.0, 0.0008) + 0.5 * np.sin(2 * np.pi * 180 * st) * np.exp(-st * 40))
    wood = ((780, 1260, 1990, 3100), (55, 70, 90, 120))
    put(buf, 0.20, 0.85 * knock(*wood, 0.12) + 0.5 * burst(3, 0.12, 1500, 6000, 400.0, 0.0004))
    put(buf, 0.275, 0.45 * knock(*wood, 0.12, 1.12) + 0.25 * burst(4, 0.12, 1500, 6000, 400.0, 0.0004))
    return buf


def shade():
    """A soft cool chime: three glassy notes (A, E, B) a moment apart, each with a slow shimmer."""
    dur = 0.9
    buf = np.zeros(len(tt(dur)))
    for i, (f, level) in enumerate(((hz('A', 5), 1.0), (hz('E', 6), 0.7), (hz('B', 6), 0.45))):
        t = tt(dur - i * 0.07)
        note = np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.003 * t) + 0.2 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)
        put(buf, i * 0.07, level * note * np.minimum(t / 0.01, 1.0) * np.exp(-t * 5.0))
    t = tt(dur)
    return buf * np.clip((dur - t) / 0.12, 0.0, 1.0)


def bell(f, length=2.2):
    t = tt(length)
    parts = ((0.5, 0.5, 1.6), (1.0, 1.0, 2.2), (1.2, 0.5, 2.8), (1.5, 0.35, 3.2), (2.0, 0.6, 3.6), (2.67, 0.25, 5.0), (3.0, 0.2, 6.0))
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in parts) * np.minimum(t / 0.003, 1.0)


def crowd():
    """Market murmur, close and busy, with small bells somewhere off down the street."""
    dur = 20.0
    n = int(round(dur * RATE))
    near = babble(dur, 50, 30, 95.0, 250.0)
    far = lowpass_loop(reverb_loop(babble(dur, 51, 26, 110.0, 280.0), 52, 1.0, 1.4), 1500.0)
    far /= np.max(np.abs(far))
    near = lowpass_loop(reverb_loop(near, 53, 0.5, 0.6), 3000.0)
    near /= np.max(np.abs(near))
    buf = 0.6 * near * (0.8 + 0.2 * slow(n, 54, 0.5)) + 0.6 * far
    buf += 0.1 * band_noise(n, 55, 300, 1400) * (0.7 + 0.3 * slow(n, 56, 0.4))
    rng = np.random.default_rng(57)
    bells = np.zeros(n)
    pos = 1.0
    tones = [hz('D', 6), hz('A', 5), hz('F#', 6), hz('G', 5)]
    while pos < dur - 0.5:                               # a camel bell or two, then a long gap
        for i in range(rng.integers(1, 4)):
            add(bells, pos + i * rng.uniform(0.28, 0.45), rng.uniform(0.4, 1.0) * bell(tones[rng.integers(0, 4)]))
        pos += rng.uniform(2.5, 5.0)
    bells = reverb_loop(bells, 58, 1.5, 1.0)
    return buf + 0.1 * bells / np.max(np.abs(bells))


# ---------------------------------------------------------------- music

BEAT = 0.4                      # 150 bpm, four beats a bar
BARS = 24
STEP = BEAT / 2                 # a quaver
BAR = BEAT * 4
LOOP = BAR * BARS               # 38.4 s
N = int(round(RATE * LOOP))

# D "Hijaz" (D Eb F# G A Bb C): the flat second and sharp third are the desert flavour. Lengths in quavers.
PART_A = ['D5:2 Eb5:1 F#5:1 G5:2 F#5:1 Eb5:1', 'D5:2 F#5:1 Eb5:1 D5:4',
          'A5:2 Bb5:1 A5:1 G5:2 F#5:1 G5:1', 'A5:3 G5:1 F#5:2 Eb5:2',
          'D5:2 Eb5:1 F#5:1 G5:2 F#5:1 Eb5:1', 'D5:2 F#5:1 Eb5:1 D5:4',
          'G5:1 F#5:1 Eb5:1 D5:1 C5:2 Eb5:2', 'D5:6 -:2']
PART_B = ['D6:2 C6:1 Bb5:1 A5:2 Bb5:1 C6:1', 'D6:3 C6:1 Bb5:2 A5:2',
          'G5:2 A5:1 Bb5:1 A5:2 G5:1 F#5:1', 'G5:2 F#5:2 Eb5:2 D5:2',
          'D6:2 C6:1 Bb5:1 A5:2 Bb5:1 C6:1', 'D6:3 Eb6:1 D6:2 C6:2',
          'Bb5:1 A5:1 G5:1 F#5:1 Eb5:2 F#5:2', 'D5:6 -:2']
TUNE = PART_A + PART_B + PART_A
ROOTS = list('DDGDDDCD' + 'GGGDGGCD' + 'DDGDDDCD')
ROOT = {'D': (('D', 2), ('A', 2)), 'G': (('G', 2), ('D', 3)), 'C': (('C', 3), ('G', 2))}
MAQSUM = {0: 'D', 1: 'T', 3: 'T', 4: 'D', 6: 'T'}        # doum tek . tek doum . tek .


def pluck(f, length=0.9):
    """An oud-like string: two strings a hair apart, the high harmonics dying first."""
    t = tt(length)
    sig = sum((np.sin(2 * np.pi * f * k * t) + 0.7 * np.sin(2 * np.pi * f * 1.003 * k * t + k)) * np.exp(-t * (2.5 + 0.9 * k)) / k
              for k in range(1, 11) if f * k < 9000)
    return sig * np.minimum(t / 0.003, 1.0) * np.clip((length - t) / 0.05, 0.0, 1.0)


def reed(f, length):
    """A nasal reed pipe for the urgent version."""
    t = tt(length)
    p = 2 * np.pi * f * t + 0.005 * f / 6.0 * np.sin(2 * np.pi * 6.0 * t)
    sig = sum(a * np.sin(k * p) for k, a in enumerate((1.0, 0.5, 0.7, 0.35, 0.4, 0.18, 0.15, 0.07), 1))
    return sig * np.minimum(t / 0.025, 1.0) * np.clip((length - t) / 0.04, 0.0, 1.0)


def doum(length=0.3):
    t = tt(length)
    return np.sin(2 * np.pi * np.cumsum(70.0 + 70.0 * np.exp(-t * 35.0)) / RATE) * np.exp(-t * 12.0) * np.minimum(t / 0.002, 1.0)


def tek(seed, length=0.09):
    t = tt(length)
    return burst(seed, length, 1500, 6000, 55.0, 0.0008) + 0.6 * np.sin(2 * np.pi * 920 * t) * np.exp(-t * 60)


def zill(length=0.9):
    t = tt(length)
    return (np.sin(2 * np.pi * 2637 * t) + 0.7 * np.sin(2 * np.pi * 4186 * t) + 0.4 * np.sin(2 * np.pi * 6200 * t)) * np.exp(-t * 6.0) * np.minimum(t / 0.002, 1.0)


def track(intense):
    buf = np.zeros(N)
    teks = [tek(60 + i) for i in range(4)]
    kas = [burst(70 + i, 0.05, 2500, 8000, 90.0, 0.0008) for i in range(4)]
    jingles = [burst(80 + i, 0.08, 6000, 12000, 45.0, 0.001) for i in range(4)]
    for bar in range(BARS):
        bar_t = bar * BAR
        root, fifth = ROOT[ROOTS[bar]]
        # hand drum
        for s in range(8):
            hit = MAQSUM.get(s)
            if hit == 'D':
                add(buf, bar_t + s * STEP, 0.45 * doum())
            elif hit == 'T':
                add(buf, bar_t + s * STEP, 0.16 * teks[(bar + s) % 4])
            if intense:
                add(buf, bar_t + s * STEP, 0.05 * jingles[s % 4])                 # tambourine on every quaver
                add(buf, bar_t + s * STEP + STEP / 2, 0.06 * kas[(bar + s) % 4])  # ghost taps between: semiquavers
                if hit is None:
                    add(buf, bar_t + s * STEP, 0.07 * kas[s % 4])
        if bar % 2 == 0:
            add(buf, bar_t, 0.035 * zill())
        # bass string and a strummed fifth
        steps = range(8) if intense else (0, 3, 4, 6)
        for s in steps:
            name, octave = root if s in (0, 4) or (intense and s % 2 == 0) else fifth
            add(buf, bar_t + s * STEP, (0.22 if s in (0, 4) else 0.15) * pluck(hz(name, octave), 0.6))
        for s in (0, 4):
            add(buf, bar_t + s * STEP, 0.07 * pluck(hz(root[0], root[1] + 1)))
            add(buf, bar_t + s * STEP + 0.015, 0.06 * pluck(hz(fifth[0], 3)))
        # the tune
        pos = 0.0
        for name, octave, units in parse(TUNE[bar]):
            if name:
                f = hz(name, octave)
                when = bar_t + pos * STEP
                add(buf, when, 0.27 * pluck(f))
                if intense:
                    add(buf, when, 0.045 * reed(f, units * STEP * 0.9))
                    for r in range(1, int(units * 2)):                            # tremolo picking under long notes
                        add(buf, when + r * STEP / 2, 0.09 * pluck(f, 0.4))
            pos += units
    return soften(buf)


if __name__ == '__main__':
    save('S_Bazaar_Devil', devil(), 0.89, False)
    save('S_Bazaar_Fold', fold(), 0.89, False)
    save('S_Bazaar_Shade', shade(), 0.89, False)
    save('S_Bazaar_Crowd', crowd(), 0.707, True)
    save('S_Music_Bazaar', track(False), 0.707, True)
    save('S_Music_BazaarIntense', track(True), 0.707, True)
