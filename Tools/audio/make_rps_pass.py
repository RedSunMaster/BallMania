"""Synthesise Rock Paper Stampede's pass-through cue: a soft, airy whoosh, quieter and slower than the boost.

Run: python Tools/audio/make_rps_pass.py  ->  Imports/Audio/Final/S_RPS_Pass.wav (0.38 s one-shot)
Then import it to /Game/BallMania/Audio/S_RPS_Pass (class SCL_Effects).
"""
import os
import wave

import numpy as np

RATE = 44100
LENGTH = 0.38
rng = np.random.default_rng(21)

n = int(RATE * LENGTH)
t = np.arange(n) / RATE
noise = rng.standard_normal(n)

# Gentle band-pass sweep up and back down, like something brushing past.
centre = np.interp(t, [0.0, 0.16, LENGTH], [700.0, 1700.0, 600.0])
q = 1.6
out = np.zeros(n)
y1 = y2 = 0.0
for i in range(n):
    w = 2 * np.pi * centre[i] / RATE
    r = 1 - w / (2 * q)
    a1 = -2 * r * np.cos(w)
    a2 = r * r
    y = (1 - r) * noise[i] - a1 * y1 - a2 * y2
    out[i] = y
    y2, y1 = y1, y

# Swell in and out (no hard attack: it is a "you passed through", not a hit).
env = np.sin(np.pi * np.clip(t / LENGTH, 0, 1)) ** 1.6
sig = out / (np.max(np.abs(out)) + 1e-9) * env
sig = sig / np.max(np.abs(sig)) * 0.6

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Imports', 'Audio', 'Final', 'S_RPS_Pass.wav')
path = os.path.normpath(path)
with wave.open(path, 'wb') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(RATE)
    f.writeframes((sig * 32767).astype(np.int16).tobytes())
print(path)
