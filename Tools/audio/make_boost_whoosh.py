"""Synthesise the boost whoosh: a short burst of band-passed noise whose pitch sweeps up then falls away.

Run: python Tools/audio/make_boost_whoosh.py  ->  Imports/Audio/Final/S_Boost.wav
Then import it to /Game/BallMania/Audio/S_Boost in the editor.
"""
import os
import wave

import numpy as np

RATE = 44100
LENGTH = 0.55
rng = np.random.default_rng(7)

n = int(RATE * LENGTH)
t = np.arange(n) / RATE
noise = rng.standard_normal(n)

# Time-varying band-pass: a resonant two-pole filter whose centre sweeps 500 Hz -> 2600 Hz -> 900 Hz.
centre = np.interp(t, [0.0, 0.12, LENGTH], [500.0, 2600.0, 900.0])
q = 2.2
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

# A soft low "thump" under the air so it feels like a push, not just wind.
thump = np.sin(2 * np.pi * np.interp(t, [0, 0.15], [140, 60]) * t) * np.exp(-t * 22)

# Envelope: fast attack, long tail.
env = np.minimum(t / 0.025, 1.0) * np.exp(-np.maximum(t - 0.05, 0) * 7.5)
sig = out / (np.max(np.abs(out)) + 1e-9) * env * 0.8 + thump * 0.35
# Fade the last 30 ms so it never clicks.
sig *= np.clip((LENGTH - t) / 0.03, 0, 1)
sig = sig / np.max(np.abs(sig)) * 0.85

root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
path = os.path.join(root, "Imports", "Audio", "Final", "S_Boost.wav")
with wave.open(path, "wb") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(RATE)
    f.writeframes((sig * 32767).astype(np.int16).tobytes())
print(path)
