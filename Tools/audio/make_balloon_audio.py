"""Synthesise the Up and Away sounds: burner warning, lift-off, seat, throw, sandbag, fair ambience and a waltz.

Run: python Tools/audio/make_balloon_audio.py
  ->  Imports/Audio/Final/
        S_Balloon_Burner.wav        (2.0 s one-shot, the lift warning)
        S_Balloon_Lift.wav          (1.5 s one-shot)
        S_Balloon_Seat.wav          (0.3 s one-shot)
        S_Balloon_Throw.wav         (0.65 s one-shot)
        S_Balloon_Sandbag.wav       (1.6 s one-shot: the whistle falls for 1.2 s, the SandbagFall time, then the thud)
        S_Balloon_Fair.wav          (20.0 s seamless loop)
        S_Music_Balloon.wav         (38.4 s seamless loop)
        S_Music_BalloonIntense.wav  (38.4 s seamless loop, same tune and tempo)

Then import to /Game/BallMania/Audio (music: looping, SCL_Music; fair: looping, SCL_Effects; the rest one-shot).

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

def burner():
    """The lift warning: a pop of ignition, then a fluttering gas roar with plenty between 1 and 4 kHz."""
    dur = 2.0
    t = tt(dur)
    n = len(t)
    roar = 0.6 * band_noise(n, 1, 110, 480) + 0.9 * band_noise(n, 2, 800, 3000) + 0.4 * band_noise(n, 3, 3000, 7000)
    flutter = (1.0 + 0.4 * slow(n, 4, 45.0)) * (1.0 + 0.28 * np.sin(2 * np.pi * 27.0 * t))   # the "brrr" of a jet
    env = np.minimum(t / 0.04, 1.0) * (1.0 + 0.5 * np.exp(-t * 9.0)) * np.clip((dur - t) / 0.3, 0.0, 1.0) ** 1.5
    pop = np.sin(glide(t, [0, 0.12, dur], [160, 70, 70])) * np.exp(-t * 16.0)
    return roar * flutter * env + 0.7 * pop


def lift():
    """Rope and wicker creak, then the balloon's whoosh of air as it goes."""
    dur = 1.5
    buf = np.zeros(len(tt(dur)))
    # the creak: a stick-slip run of little wooden knocks that speeds up and rises
    pos, i = 0.02, 0
    while pos < 0.5:
        x = pos / 0.5
        ct = tt(0.03)
        knock = (np.sin(2 * np.pi * 620 * (1 + 0.25 * x) * ct) + 0.6 * np.sin(2 * np.pi * 1480 * (1 + 0.15 * x) * ct)) * np.exp(-ct * 95)
        put(buf, pos, (0.35 + 0.3 * np.sin(np.pi * x)) * (0.8 + 0.4 * ((i * 7) % 5) / 5) * knock)
        pos += 1.0 / (26.0 + 26.0 * x)
        i += 1
    wt = tt(1.15)
    whoosh = sweep_noise(len(wt), 10, 250, 1900) * np.sin(np.pi * (wt / 1.15) ** 0.75) ** 1.3
    put(buf, 0.35, 0.9 * whoosh)
    return buf


def seat():
    """A wicker thump: a low knock, a dull puff and a few dry crackles."""
    dur = 0.3
    t = tt(dur)
    p = glide(t, [0, 0.08, dur], [155, 88, 80])
    buf = (np.sin(p) + 0.5 * np.sin(2 * p) + 0.3 * np.sin(3 * p)) * np.exp(-t * 22.0)
    buf += 1.0 * burst(20, dur, 300, 1400, 40.0)
    rng = np.random.default_rng(21)
    for i in range(6):
        put(buf, rng.uniform(0.004, 0.085), rng.uniform(0.45, 0.7) * burst(22 + i, 0.012, 1500, 5000, 300.0, 0.0005))
    return buf


def throw():
    """A sprung boing: a rising tone with a wide wobble that settles."""
    dur = 0.65
    t = tt(dur)
    f = 230.0 * (1.0 + 1.1 * t / dur) + 75.0 * np.sin(2 * np.pi * 21.0 * t) * np.exp(-t * 2.5)
    p = 2 * np.pi * np.cumsum(f) / RATE
    sig = np.sin(p) + 0.5 * np.sin(2 * p) + 0.3 * np.sin(3 * p) + 0.15 * np.sin(4 * p)
    return sig * np.minimum(t / 0.004, 1.0) * np.exp(-t * 4.5)


def sandbag():
    """A whistle falling for 1.2 s (the time the bag falls), then a sandy thud."""
    dur, fall = 1.6, 1.2
    t = tt(dur)
    p = glide(t, [0, fall, dur], [2600, 800, 800]) + 4.0 * np.sin(2 * np.pi * 7.0 * t)
    whistle = (np.sin(p) + 0.2 * np.sin(2 * p)) * (0.3 + 0.6 * t / fall)
    whistle *= np.minimum(t / 0.03, 1.0) * np.clip((fall - t) / 0.02, 0.0, 1.0)
    buf = 0.75 * whistle
    lt = tt(dur - fall)
    thud = np.sin(glide(lt, [0, 0.1, 0.4], [125, 50, 45])) * np.exp(-lt * 13.0) * np.minimum(lt / 0.002, 1.0)
    put(buf, fall, thud + 0.7 * burst(30, dur - fall, 250, 2000, 22.0) + 0.25 * burst(31, dur - fall, 2000, 6000, 40.0))
    return buf


def fair():
    """Distant crowd, the odd cheer, flags flapping in gusts."""
    dur = 20.0
    n = int(round(dur * RATE))
    t = np.arange(n) / RATE
    crowd = babble(dur, 40, 34, 100.0, 260.0)
    crowd = lowpass_loop(reverb_loop(crowd, 41, 1.2, 1.3), 1900.0)
    crowd /= np.max(np.abs(crowd))
    buf = 0.85 * crowd * (0.8 + 0.2 * slow(n, 42, 0.4))
    buf += 0.13 * band_noise(n, 43, 350, 1500) * (0.7 + 0.3 * slow(n, 44, 0.5))          # the far-off blur of the fair
    buf += 0.16 * band_noise(n, 45, 700, 2400) * np.clip(slow(n, 46, 0.25), 0.0, 1.0) ** 2  # a cheer now and then
    rng = np.random.default_rng(47)
    flags = np.zeros(n)
    pos = 0.6
    while pos < dur - 0.5:                               # a gust: a run of flaps at 7 to 11 a second
        gap = 1.0 / rng.uniform(7.0, 11.0)
        for i in range(rng.integers(3, 9)):
            flap = burst(int(rng.integers(100, 100000)), 0.09, 180, 1300, 38.0, 0.004)
            add(flags, pos + i * gap * rng.uniform(0.85, 1.15), rng.uniform(0.35, 1.0) * flap)
        pos += rng.uniform(1.4, 3.2)
    return buf + 0.32 * flags


# ---------------------------------------------------------------- music

BEAT = 0.4                      # 150 bpm, three beats a bar: a brisk fairground waltz
BARS = 32
BAR = BEAT * 3
LOOP = BAR * BARS               # 38.4 s
N = int(round(RATE * LOOP))

# the tune, one string a bar, lengths in beats: A, A with a closing ending, B, then A again
A1 = ['E5:1 G5:1 C6:1', 'C6:2 G5:1', 'F5:1 G5:1 B5:1', 'D6:2 B5:1',
      'A5:1 G5:1 F5:1', 'D5:2 F5:1', 'E5:1 G5:1 C6:1', 'G5:3']
A2 = A1[:5] + ['D5:1 F5:1 B5:1', 'C6:1 E6:1 D6:1', 'C6:2 -:1']
B1 = ['A5:1 C6:1 F6:1', 'F6:2 C6:1', 'G5:1 C6:1 E6:1', 'E6:2 C6:1',
      'D6:1 B5:1 G5:1', 'F5:1 G5:1 B5:1', 'C6:2 E5:1', 'G5:1 A5:1 B5:1']
TUNE = A1 + A2 + B1 + A2
CHORDS = list('CCGGGGCC' * 2 + 'FFCCGGCG' + 'CCGGGGCC')
STAB = {'C': [('E', 4), ('G', 4), ('C', 5)], 'G': [('F', 4), ('G', 4), ('B', 4)], 'F': [('F', 4), ('A', 4), ('C', 5)]}
BASS = {'C': [('C', 3), ('G', 2)], 'G': [('G', 2), ('D', 3)], 'F': [('F', 2), ('C', 3)]}


def organ(f, length):
    """Fairground organ pipe: bright stacked harmonics, a little vibrato, quick on and off."""
    t = tt(length)
    p = 2 * np.pi * f * t + 0.004 * f / 5.5 * np.sin(2 * np.pi * 5.5 * t)
    sig = sum(a * np.sin(k * p) for k, a in ((1, 1.0), (2, 0.6), (3, 0.35), (4, 0.25), (6, 0.1), (8, 0.07)))
    return sig * np.minimum(t / 0.012, 1.0) * np.clip((length - t) / 0.04, 0.0, 1.0)


def glock(f, length=0.8):
    t = tt(length)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * np.exp(-t * 7.0) * np.minimum(t / 0.002, 1.0)


def kick(length=0.25):
    t = tt(length)
    return np.sin(2 * np.pi * np.cumsum(52.0 + 100.0 * np.exp(-t * 30.0)) / RATE) * np.exp(-t * 13.0) * np.minimum(t / 0.002, 1.0)


def track(intense):
    buf = np.zeros(N)
    hats = [burst(60 + i, 0.07, 5000, 11000, 60.0, 0.001) for i in range(4)]
    snares = [burst(70 + i, 0.12, 900, 5500, 38.0, 0.001) + 0.5 * np.sin(2 * np.pi * 190 * tt(0.12)) * np.exp(-tt(0.12) * 32) for i in range(4)]
    for bar in range(BARS):
        bar_t = bar * BAR
        chord = CHORDS[bar]
        # oom: the bass on the first beat (and a pick-up on the third when it gets urgent)
        add(buf, bar_t, 0.30 * organ(hz(*BASS[chord][bar % 2]), BEAT * 0.9))
        add(buf, bar_t, 0.55 * kick())
        if intense:
            add(buf, bar_t + 2 * BEAT, 0.2 * organ(hz(*BASS[chord][1 - bar % 2]), BEAT * 0.6))
        # pah pah: chord stabs on beats two and three, doubled to quavers when urgent
        offs = (1.0, 1.5, 2.0, 2.5) if intense else (1.0, 2.0)
        for off in offs:
            for name, octave in STAB[chord]:
                add(buf, bar_t + off * BEAT, 0.055 * organ(hz(name, octave), BEAT * (0.3 if intense else 0.45)))
        for s in range(6):                               # quaver grid for the percussion
            when = bar_t + s * BEAT / 2
            if intense:
                add(buf, when, (0.2 if s in (2, 4) else 0.09) * snares[(bar + s) % 4])
                add(buf, when, 0.05 * hats[s % 4])
            elif s in (2, 4):
                add(buf, when, 0.07 * hats[(bar + s) % 4])
        # the tune
        pos = 0.0
        for name, octave, beats in parse(TUNE[bar]):
            if name:
                f = hz(name, octave)
                add(buf, bar_t + pos * BEAT, 0.2 * organ(f, beats * BEAT * 0.92))
                if intense:
                    add(buf, bar_t + pos * BEAT, 0.11 * glock(f * 2))
            pos += beats
    return soften(buf)


if __name__ == '__main__':
    save('S_Balloon_Burner', burner(), 0.89, False)
    save('S_Balloon_Lift', lift(), 0.89, False)
    save('S_Balloon_Seat', seat(), 0.89, False)
    save('S_Balloon_Throw', throw(), 0.89, False)
    save('S_Balloon_Sandbag', sandbag(), 0.89, False)
    save('S_Balloon_Fair', fair(), 0.707, True)
    save('S_Music_Balloon', track(False), 0.707, True)
    save('S_Music_BalloonIntense', track(True), 0.707, True)
