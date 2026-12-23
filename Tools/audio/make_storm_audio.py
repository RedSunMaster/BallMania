"""Synthesise Lightning Rod sounds: storm crackle, thunder strike, spark chime, wind loop, and storm music.

Run: python Tools/audio/make_storm_audio.py
  ->  Imports/Audio/Final/
        S_Storm_Crackle.wav        (2.0 s seamless loop)
        S_Storm_Thunder.wav        (2.2 s one-shot)
        S_Storm_Spark.wav          (0.35 s one-shot)
        S_Storm_Wind.wav           (20.0 s seamless loop)
        S_Music_Storm.wav          (38.4 s seamless loop)
        S_Music_StormIntense.wav   (38.4 s seamless loop)
        S_Storm_Zap.wav            (0.7 s one-shot: electric buzz and crack on the struck ball, 22 Dec 2026)
        S_Storm_Lock.wav           (0.35 s one-shot: rising zing when the bolt locks on, 0.3 s before it lands)
        S_Olympus_LiftWarn.wav     (1.2 s one-shot: stone grind and bell before a lift moves)

`python Tools/audio/make_storm_audio.py --new` writes only the three 22 December sounds.

Then import to /Game/BallMania/Audio (music: looping, SCL_Music; crackle & wind: looping, SCL_Effects;
thunder & spark: one-shot, SCL_Effects).
"""
import os
import wave

import numpy as np

RATE = 44100
BEAT = 0.48                     # 125 bpm: brisk, electric party energy
BARS = 20
LOOP = BEAT * 4 * BARS          # 38.4 s
N = int(round(RATE * LOOP))
T = np.arange(N) / RATE
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "Imports", "Audio", "Final")
os.makedirs(OUT, exist_ok=True)

NOTE = {"C": -9, "C#": -8, "D": -7, "Eb": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "Ab": -1, "A": 0, "Bb": 1, "B": 2}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + (octave - 4) * 12) / 12.0)


def whole(f, dur=LOOP):
    return round(f * dur) / dur


def add(buf, start, sig):
    n_buf = len(buf)
    i = int(round(start * RATE)) % n_buf
    idx = (i + np.arange(len(sig))) % n_buf
    np.add.at(buf, idx, sig)


def bandpass_loop(n, seed, low, high):
    rng = np.random.default_rng(seed)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    centre = np.sqrt(low * high)
    spec *= np.exp(-0.5 * ((np.log(np.maximum(f, 1.0)) - np.log(centre)) / 0.5) ** 2)
    sig = np.fft.irfft(spec, n)
    return sig / (np.max(np.abs(sig)) + 1e-9)


def crackle_loop():
    dur = 2.0
    n = int(round(RATE * dur))
    t = np.arange(n) / RATE
    rng = np.random.default_rng(41)
    # 60 Hz hum + harmonics (periodic over 2 s)
    hum = sum(np.sin(2 * np.pi * whole(60.0 * k, dur) * t) / (k ** 1.2) for k in (1, 2, 3, 5))
    buzz = bandpass_loop(n, 42, 1800.0, 6500.0) * (0.45 + 0.55 * np.sin(2 * np.pi * 6 * t))
    buf = 0.25 * hum + 0.35 * buzz
    # sharp electrical snaps wrapped around the 2 s loop
    for _ in range(34):
        pos = rng.uniform(0, dur)
        sn = int(0.018 * RATE)
        st = np.arange(sn) / RATE
        snap = rng.standard_normal(sn) * np.exp(-st * 260.0) * np.sin(2 * np.pi * rng.uniform(2200, 5200) * st)
        add(buf, pos, rng.uniform(0.5, 1.1) * snap)
    return buf


def thunder():
    dur = 2.2
    n = int(round(RATE * dur))
    t = np.arange(n) / RATE
    rng = np.random.default_rng(51)
    # initial lightning crack
    crack = rng.standard_normal(n) * np.exp(-t * 28.0) * np.minimum(t / 0.002, 1.0)
    # low rolling rumble with two secondary booms
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    spec *= np.exp(-((f / 140.0) ** 2))
    rumble = np.fft.irfft(spec, n)
    rumble /= np.max(np.abs(rumble)) + 1e-9
    env = (np.exp(-t * 1.4) + 0.55 * np.exp(-((t - 0.32) / 0.16) ** 2) + 0.35 * np.exp(-((t - 0.78) / 0.28) ** 2))
    sub = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.15, dur], [95.0, 48.0, 32.0])) / RATE) * np.exp(-t * 2.2)
    sig = 0.9 * crack + 0.85 * rumble * env + 0.45 * sub
    return sig * np.clip((dur - t) / 0.08, 0.0, 1.0)


def spark_chime():
    dur = 0.35
    n = int(round(RATE * dur))
    t = np.arange(n) / RATE
    sig = (
        0.55 * np.sin(2 * np.pi * hz("E", 6) * t) * np.exp(-t * 11.0)
        + 0.45 * np.sin(2 * np.pi * hz("B", 6) * t) * np.exp(-t * 13.0)
        + 0.30 * np.sin(2 * np.pi * hz("E", 7) * t) * np.exp(-t * 16.0)
    )
    return sig * np.minimum(t / 0.004, 1.0) * np.clip((dur - t) / 0.03, 0.0, 1.0)


def wind_loop():
    dur = 20.0
    n = int(round(RATE * dur))
    t = np.arange(n) / RATE
    low = bandpass_loop(n, 61, 180.0, 620.0) * (0.55 + 0.45 * np.sin(2 * np.pi * 2 * t / dur))
    high = bandpass_loop(n, 62, 900.0, 2600.0) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * t / dur + 1.1))
    return 0.75 * low + 0.25 * high


def bass_note(f, length):
    n = int(length * RATE)
    t = np.arange(n) / RATE
    sig = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6)
    return sig * np.exp(-t * 4.5) * np.minimum(t / 0.004, 1.0)


def synth_lead(f, length):
    n = int(length * RATE)
    t = np.arange(n) / RATE
    sig = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3, 5))
    return sig * np.exp(-t * 5.0) * np.minimum(t / 0.005, 1.0)


def kick(length=0.22):
    n = int(length * RATE)
    t = np.arange(n) / RATE
    phase = 2 * np.pi * np.cumsum(55.0 + 115.0 * np.exp(-t * 28.0)) / RATE
    return np.sin(phase) * np.exp(-t * 14.0) * np.minimum(t / 0.002, 1.0)


def hat(seed, length=0.06):
    n = int(length * RATE)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(seed)
    return rng.standard_normal(n) * np.exp(-t * 65.0)


# 4-bar storm progression repeated 5 times (20 bars): E minor, C, G, B7
PROG = [
    [("E", 2), ("E", 4), ("G", 4), ("B", 4)],
    [("C", 2), ("E", 4), ("G", 4), ("C", 5)],
    [("G", 2), ("D", 4), ("G", 4), ("B", 4)],
    [("B", 1), ("D#", 4) if False else ("Eb", 4), ("F#", 4), ("B", 4)],
]
ARP = [0, 1, 2, 1, 2, 1, 0, 2]


def music_track(intense):
    buf = np.zeros(N)
    # subtle storm wind bed
    buf += 0.14 * bandpass_loop(N, 71, 220.0, 850.0) * (0.65 + 0.35 * np.sin(2 * np.pi * 4 * T / LOOP))
    for bar in range(BARS):
        bar_t = bar * BEAT * 4
        chord = PROG[bar % 4]
        root = hz(*chord[0])
        # pulsing bass
        steps = 8 if intense else 4
        for s in range(steps):
            add(buf, bar_t + s * BEAT * 4 / steps, 0.38 * bass_note(root * (2 if s % 2 == 1 and intense else 1), BEAT * 0.85))
        # electric arpeggio
        for s in range(8):
            if not intense and s in (3, 7):
                continue
            tone = chord[1 + ARP[s] % 3]
            f = hz(tone[0], tone[1] + (1 if intense and s % 4 == 2 else 0))
            add(buf, bar_t + s * BEAT * 0.5, (0.20 if intense else 0.15) * synth_lead(f, BEAT * 0.45))
        # drums
        for b in range(4):
            add(buf, bar_t + b * BEAT, (0.65 if intense else 0.5) * kick())
            if intense or b in (1, 3):
                add(buf, bar_t + b * BEAT + BEAT * 0.5, (0.12 if intense else 0.08) * hat(bar * 10 + b))
    return buf


def zap():
    """Struck ball: a hard crack, then a buzzing 120 Hz arc that splutters out."""
    dur = 0.7
    n = int(round(RATE * dur))
    t = np.arange(n) / RATE
    rng = np.random.default_rng(81)
    crack = rng.standard_normal(n) * np.exp(-t * 45.0) * np.minimum(t / 0.001, 1.0)
    saw = 2 * ((t * 118.0) % 1.0) - 1
    gate = (rng.random(n // 441 + 1) > 0.25).repeat(441)[:n]
    buzz = (0.6 * saw + 0.4 * np.sign(np.sin(2 * np.pi * 236.0 * t))) * gate * np.exp(-t * 4.5)
    hiss = bandpass_loop(n, 82, 2500.0, 8000.0) * np.exp(-t * 7.0)
    return (0.9 * crack + 0.45 * buzz + 0.35 * hiss) * np.clip((dur - t) / 0.05, 0.0, 1.0)


def lock_zing():
    """The bolt locking on: a quick upward sweep with a fizz."""
    dur = 0.35
    n = int(round(RATE * dur))
    t = np.arange(n) / RATE
    f = np.interp(t, [0, dur], [900.0, 3600.0])
    tone = np.sin(2 * np.pi * np.cumsum(f) / RATE)
    fizz = bandpass_loop(n, 83, 3000.0, 9000.0)
    env = np.minimum(t / 0.02, 1.0) * np.clip((dur - t) / 0.06, 0.0, 1.0)
    return (0.55 * tone + 0.3 * fizz) * env


def lift_warn():
    """A stone lift about to move: low grinding rumble under a soft temple bell."""
    dur = 1.2
    n = int(round(RATE * dur))
    t = np.arange(n) / RATE
    grind = bandpass_loop(n, 84, 60.0, 260.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) * np.minimum(t / 0.25, 1.0)
    bell = sum(np.sin(2 * np.pi * hz("E", 5) * k * t) / k ** 1.5 for k in (1, 2.76, 5.4)) * np.exp(-t * 3.0)
    return (0.8 * grind + 0.35 * bell) * np.clip((dur - t) / 0.15, 0.0, 1.0)


def pay_chime():
    """Paid at a strike: three quick rising bells, soft enough to sit under the thunder."""
    dur = 0.6
    n = int(round(RATE * dur))
    t = np.arange(n) / RATE
    sig = np.zeros(n)
    for i, note in enumerate(("E", "G#", "B")):
        s = t - 0.07 * i
        f = hz("Ab" if note == "G#" else note, 6)
        on = np.clip(s / 0.004, 0.0, 1.0)
        sig += on * np.exp(-np.maximum(s, 0.0) * 9.0) * (np.sin(2 * np.pi * f * s) + 0.3 * np.sin(4 * np.pi * f * s))
    return sig * np.clip((dur - t) / 0.08, 0.0, 1.0)


def save(name, sig, peak=0.72):
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * peak
    path = os.path.abspath(os.path.join(OUT, name + ".wav"))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((sig * 32767).astype(np.int16).tobytes())
    print(path, "%.2f s" % (len(sig) / RATE))


if __name__ == "__main__":
    import sys
    if "--pay" in sys.argv:             # only the payday chime
        save("S_Storm_Pay", pay_chime(), 0.7)
        raise SystemExit
    save("S_Storm_Zap", zap(), 0.85)
    save("S_Storm_Lock", lock_zing(), 0.6)
    save("S_Olympus_LiftWarn", lift_warn(), 0.7)
    if "--new" in sys.argv:
        raise SystemExit
    save("S_Storm_Crackle", crackle_loop(), 0.7)
    save("S_Storm_Thunder", thunder(), 0.9)
    save("S_Storm_Spark", spark_chime(), 0.8)
    save("S_Storm_Pay", pay_chime(), 0.7)
    save("S_Storm_Wind", wind_loop(), 0.55)
    save("S_Music_Storm", music_track(False), 0.72)
    save("S_Music_StormIntense", music_track(True), 0.75)
