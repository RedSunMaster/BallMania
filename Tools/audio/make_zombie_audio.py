"""Synthesise the Zombie Tag sounds: a gloomy looping track, a tenser version of it, and the bite.

Run: python Tools/audio/make_zombie_audio.py
  ->  Imports/Audio/Final/S_Music_Graveyard.wav, S_Music_GraveyardIntense.wav, S_Zombie_Bite.wav
Then import them to /Game/BallMania/Audio in the editor (music: looping, sound class SCL_Music).

Both tracks loop without a click: every steady tone is rounded to a whole number of cycles per loop, every
note fades to nothing, tails that run past the end are folded back onto the start, and the wind is filtered
in the frequency domain, which is periodic by nature.
"""
import os
import wave

import numpy as np

RATE = 44100
BEAT = 0.6                      # 100 bpm
BARS = 16
LOOP = BEAT * 4 * BARS          # 38.4 s
N = int(round(RATE * LOOP))
T = np.arange(N) / RATE
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'Imports', 'Audio', 'Final')

NOTE = {'C': -9, 'C#': -8, 'D': -7, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'Ab': -1, 'A': 0, 'Bb': 1, 'B': 2}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + (octave - 4) * 12) / 12.0)


def whole(f):
    """The nearest frequency that fits the loop a whole number of times."""
    return round(f * LOOP) / LOOP


def add(buf, start, sig):
    """Mix a note in at start seconds; what runs past the end wraps round to the beginning."""
    i = int(round(start * RATE)) % N
    idx = (i + np.arange(len(sig))) % N
    np.add.at(buf, idx, sig)


def pad_note(f, length, tremolo=0.0):
    n = int(length * RATE)
    t = np.arange(n) / RATE
    sig = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.6 for k in (1, 2, 3, 4))
    sig += 0.5 * np.sin(2 * np.pi * f * 1.004 * t)          # a second, slightly sharp voice: slow beating
    env = np.sin(np.pi * t / length) ** 1.5                 # swells in and dies away
    if tremolo:
        env *= 1.0 - tremolo * (0.5 + 0.5 * np.sin(2 * np.pi * 8.0 * t))
    return sig * env


def pluck(f, length=1.6):
    n = int(length * RATE)
    t = np.arange(n) / RATE
    sig = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 6)
    return sig * np.exp(-t * 3.2) * np.minimum(t / 0.004, 1.0)


def thump(f0=62.0, length=0.45):
    n = int(length * RATE)
    t = np.arange(n) / RATE
    phase = 2 * np.pi * np.cumsum(f0 * (0.55 + 0.45 * np.exp(-t * 18))) / RATE
    return np.sin(phase) * np.exp(-t * 11) * np.minimum(t / 0.003, 1.0)


def wind(seed, low, high, lfo_cycles):
    rng = np.random.default_rng(seed)
    spec = np.fft.rfft(rng.standard_normal(N))
    f = np.fft.rfftfreq(N, 1.0 / RATE)
    spec *= np.exp(-0.5 * ((np.log(np.maximum(f, 1.0)) - np.log(np.sqrt(low * high))) / 0.45) ** 2)
    sig = np.fft.irfft(spec, N)
    sig /= np.max(np.abs(sig)) + 1e-9
    return sig * (0.55 + 0.45 * np.sin(2 * np.pi * lfo_cycles * T / LOOP))


# four bars a chord: D minor, B flat, G minor, A. The C sharp in the last one is what makes it uneasy.
CHORDS = [
    [('D', 3), ('F', 3), ('A', 3)],
    [('D', 3), ('F', 3), ('Bb', 3)],
    [('D', 3), ('G', 3), ('Bb', 3)],
    [('C#', 3), ('E', 3), ('A', 3)],
]
# which eighth notes of a bar the music box plays, and which chord tone (an octave or two up)
BOX = [(0, 0), (2, 1), (3, 2), (5, 1), (8, 2), (10, 0), (11, 1), (14, 2)]


def track(intense):
    buf = np.zeros(N)
    # drone: a low D that never lets go
    for f, level in ((hz('D', 1), 0.5), (hz('D', 2), 0.35), (hz('A', 2), 0.12)):
        f = whole(f)
        buf += level * sum(np.sin(2 * np.pi * f * k * T) / k ** 1.3 for k in (1, 2, 3, 4, 5)) * \
            (0.7 + 0.3 * np.sin(2 * np.pi * 4 * T / LOOP))
    for c, chord in enumerate(CHORDS):
        start = c * BEAT * 16
        for name, octave in chord:
            add(buf, start, 0.16 * pad_note(hz(name, octave), BEAT * 16 + 1.5, 0.55 if intense else 0.0))
            if intense:
                add(buf, start, 0.07 * pad_note(hz(name, octave + 1), BEAT * 16 + 1.5, 0.7))
        for bar in range(4):
            bar_start = start + bar * BEAT * 4
            for step, tone in BOX:
                if not intense and bar % 2 == 1 and step >= 8:
                    continue                               # leave gaps: silence is the eerie part
                name, octave = chord[tone]
                add(buf, bar_start + step * BEAT / 4, 0.2 * pluck(hz(name, octave + 2)))
            # heartbeat: lub-dub once a bar, or on every beat when it gets tense
            beats = (0, 1, 2, 3) if intense else (0,)
            for b in beats:
                add(buf, bar_start + b * BEAT, 0.9 * thump())
                add(buf, bar_start + b * BEAT + 0.22, 0.6 * thump(54.0))
            if intense:
                for s in range(16):
                    add(buf, bar_start + s * BEAT / 4, 0.05 * pluck(hz('D', 6), 0.12))   # a ticking clock
    buf += (0.22 if intense else 0.3) * wind(3, 250.0, 900.0, 3)
    buf += 0.08 * wind(5, 1800.0, 5000.0, 5)
    return buf


def bite():
    length = 0.55
    n = int(length * RATE)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(11)
    phase = 2 * np.pi * np.cumsum(np.interp(t, [0, 0.12, length], [70.0, 115.0, 55.0])) / RATE
    growl = sum(np.sin(phase * k) / k for k in range(1, 9)) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))
    growl *= np.minimum(t / 0.02, 1.0) * np.exp(-np.maximum(t - 0.12, 0) * 7)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    spec *= (f > 900) * (f < 5000)
    crunch = np.fft.irfft(spec, n)
    crunch = crunch / (np.max(np.abs(crunch)) + 1e-9) * np.exp(-np.maximum(t - 0.06, 0) * 38) * (t > 0.06)
    sig = growl * 0.8 + crunch * 0.7
    return sig * np.clip((length - t) / 0.03, 0, 1)


def save(name, sig, peak=0.7):
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * peak
    path = os.path.abspath(os.path.join(OUT, name + '.wav'))
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((sig * 32767).astype(np.int16).tobytes())
    print(path, '%.1f s' % (len(sig) / RATE))


if __name__ == '__main__':
    save('S_Music_Graveyard', track(False))
    save('S_Music_GraveyardIntense', track(True))
    save('S_Zombie_Bite', bite(), 0.85)
