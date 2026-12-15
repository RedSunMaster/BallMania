"""Synthesises the test sounds for review. Run: python make_test_sounds.py
Every sound is generated here from scratch, so there is nothing to license."""
import wave
from pathlib import Path

import numpy as np

SR = 44100
OUT = Path(__file__).parent
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(d * SR)) / SR


def silence(d):
    return np.zeros(int(d * SR))


def sine(f, d):
    """f may be a number or a per-sample frequency curve."""
    f = np.broadcast_to(f, int(d * SR))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def sweep(f0, f1, d, curve=1.0):
    return f0 * (f1 / f0) ** (np.linspace(0, 1, int(d * SR)) ** curve)


def noise(d, lo=20, hi=20000):
    """Band-limited noise. FFT filtered, so it loops seamlessly."""
    n = int(d * SR)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    mask = 1 / (1 + (lo / np.maximum(f, 1e-3)) ** 8) / (1 + (f / hi) ** 8)
    x = np.fft.irfft(spec * mask, n)
    return x / np.abs(x).max()


def env(x, attack=0.003, decay=0.1):
    tt = np.arange(len(x)) / SR
    e = np.minimum(tt / attack, 1) * np.exp(-np.maximum(tt - attack, 0) / decay)
    fade = min(len(x), int(0.008 * SR))
    e[-fade:] *= np.linspace(1, 0, fade)
    return x * e


def place(buf, x, at, gain=1.0):
    """Mix x into buf at a time in seconds, wrapping the tail round (for loops)."""
    idx = (int(at * SR) + np.arange(len(x))) % len(buf)
    np.add.at(buf, idx, x * gain)


def mix(d, *parts):
    """parts are (sound, start seconds, gain)."""
    buf = silence(d)
    for x, at, gain in parts:
        i = int(at * SR)
        x = x[: len(buf) - i]
        buf[i : i + len(x)] += x * gain
    return buf


def save(name, x, peak=0.7):
    x = x / np.abs(x).max() * peak
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    print(f"{name:24s} {len(x) / SR:5.2f}s rms {20 * np.log10(np.sqrt(np.mean(x ** 2))):6.1f} dB")


# ---------------------------------------------------------------- rolling (loops)
def roll_a():  # soft rumble
    d = 3.0
    wob = 0.75 + 0.25 * np.sin(2 * np.pi * 6 * t(d))
    return noise(d, 40, 220) * wob + 0.15 * noise(d, 300, 900)


def roll_b():  # crunchy, over biscuit
    d = 3.0
    buf = noise(d, 60, 250) * 0.5
    for at in rng.uniform(0, d, 140):
        place(buf, env(noise(0.02, 1200, 5000), 0.001, 0.004), at, rng.uniform(0.1, 0.55))
    return buf


def roll_c():  # hollow plastic ball
    d = 3.0
    wob = 0.6 + 0.4 * np.sin(2 * np.pi * 5 * t(d)) ** 2
    hum = sine(110, d) * 0.25 + sine(165, d) * 0.12
    return (noise(d, 180, 520) + hum) * wob


# ---------------------------------------------------------------- jump
def jump_a():  # cartoon boing up
    d = 0.32
    f = sweep(220, 660, d, 0.6) * (1 + 0.04 * np.sin(2 * np.pi * 28 * t(d)))
    return env(sine(f, d), 0.005, 0.13)


def jump_b():  # bubbly pop
    d = 0.16
    return env(sine(sweep(300, 1100, d, 2.0), d), 0.004, 0.07)


def jump_c():  # airy whoosh
    d = 0.3
    x = noise(d, 500, 2500) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 2
    return x * 0.6 + env(sine(sweep(180, 420, d), d), 0.01, 0.09) * 0.5


# ---------------------------------------------------------------- ball hit (soft then hard)
def bonk(hard, kind):
    if kind == "rubber":
        d = 0.35
        x = env(sine(sweep(260 + 80 * hard, 90, d, 0.4), d), 0.002, 0.06 + 0.07 * hard)
        x += env(noise(d, 800, 4000), 0.001, 0.008) * (0.25 + 0.4 * hard)
    elif kind == "wood":
        d = 0.3
        base = 420 - 90 * hard
        x = sum(env(sine(base * m, d), 0.001, 0.07 / m) * a for m, a in ((1, 1), (2.76, 0.5), (5.4, 0.25)))
        x += env(sine(95, d), 0.002, 0.07) * hard
    else:  # spring
        d = 0.5
        wob = 1 + (0.12 + 0.2 * hard) * np.sin(2 * np.pi * 17 * t(d)) * np.exp(-t(d) / 0.18)
        x = env(sine(sweep(200, 140, d) * wob, d), 0.003, 0.12 + 0.08 * hard)
        x += env(noise(d, 100, 1500), 0.001, 0.015) * hard
    return x / np.abs(x).max()


def hit(kind):
    return mix(1.3, (bonk(0, kind), 0.0, 0.45), (bonk(1, kind), 0.7, 1.0))


# ---------------------------------------------------------------- chunk cracking (~1.6 s, as in game)
def crack_a():  # dry biscuit snaps, speeding up
    buf = silence(1.6)
    at, gap = 0.0, 0.3
    while at < 1.5:
        g = 0.4 + 0.6 * at / 1.5
        snap = env(noise(0.06, 900, 7000), 0.0005, 0.008) + env(noise(0.06, 200, 700), 0.001, 0.015) * 0.6
        buf = buf + mix(1.6, (snap, at, g))
        at += gap
        gap = max(0.05, gap * 0.78)
    return buf


def crack_b():  # low creak with splinters
    d = 1.6
    f = sweep(55, 120, d) * (1 + 0.15 * noise(d, 1, 12))
    creak = np.tanh(sine(f, d) * 6) * noise(d, 300, 1400) * np.linspace(0.2, 1, int(d * SR))
    for at in rng.uniform(0.1, 1.5, 14):
        creak += mix(d, (env(noise(0.03, 1500, 6000), 0.0005, 0.005), at, 1.2))
    return creak


def crack_c():  # sizzle plus warning ticks, matches the orange-red heat
    d = 1.6
    buf = noise(d, 3000, 9000) * np.linspace(0, 0.5, int(d * SR)) ** 1.5
    for i, at in enumerate((0.0, 0.4, 0.75, 1.02, 1.22, 1.37, 1.48)):
        buf += mix(d, (env(sine(620 + 70 * i, 0.07), 0.001, 0.018), at, 0.7))
    return buf


# ---------------------------------------------------------------- chunk falling
def fall_a():  # crunchy break then whistle down
    d = 0.9
    brk = env(noise(d, 300, 5000), 0.001, 0.05)
    whistle = env(sine(sweep(900, 180, d), d), 0.05, 0.3)
    return brk + whistle * 0.35


def fall_b():  # heavy crumble into crumbs
    d = 0.9
    buf = env(noise(d, 60, 500), 0.002, 0.14)
    for at in rng.uniform(0, 0.55, 45):
        buf += mix(d, (env(noise(0.04, 700, 4500), 0.001, 0.007), at, 0.7 * (1 - at)))
    return buf


def fall_c():  # cartoon "bloop" drop
    d = 0.45
    return env(sine(sweep(520, 80, d, 0.7), d), 0.004, 0.16) + mix(d, (env(noise(0.05, 500, 3000), 0.001, 0.012), 0, 0.5))


# ---------------------------------------------------------------- countdown: 3, 2, 1, GO
def tone(f, d, partials, decay, attack=0.004):
    return sum(env(sine(f * m, d), attack, decay / m ** 0.5) * a for m, a in partials)


BELL = ((1, 1), (2.0, 0.4), (3.0, 0.15), (4.2, 0.08))
MARIMBA = ((1, 1), (3.9, 0.3), (9.2, 0.08))
SQUARE = ((1, 1), (3, 0.33), (5, 0.2), (7, 0.14))


def count(partials, f, decay):
    go = sum(tone(f * m, 0.8, partials, decay * 2.5) for m in (2, 2.52, 3.0))
    return mix(3.9, *[(tone(f, 0.5, partials, decay), i, 0.8) for i in range(3)], (go, 3.0, 0.45))


# ---------------------------------------------------------------- melodies
def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def jingle(notes, partials, decay, step, hold=1.0):
    """notes: list of (beat, midi)."""
    d = max(b for b, _ in notes) * step + hold
    return mix(d, *[(tone(hz(n), hold, partials, decay), b * step, 1.0) for b, n in notes])


# elimination
def out_a():  # sad trombone, two falling notes
    def slide(midi, d):
        f = hz(midi) * sweep(1.0, 0.94, d) * (1 + 0.02 * np.sin(2 * np.pi * 6 * t(d)))
        x = sum(sine(f * k, d) / k for k in range(1, 7))
        return env(x, 0.03, d * 0.6)

    return mix(1.1, (slide(58, 0.35), 0.0, 1.0), (slide(52, 0.7), 0.35, 1.0))


def out_b():  # falling whistle and splash into the milk
    d = 1.1
    whistle = env(sine(sweep(1400, 300, 0.55), 0.55), 0.02, 0.5)
    splash = env(noise(0.55, 200, 2500), 0.004, 0.12) + env(sine(sweep(160, 60, 0.55), 0.55), 0.004, 0.1)
    return mix(d, (whistle, 0, 0.4), (splash, 0.55, 0.9))


def out_c():  # three falling marimba notes
    return jingle([(0, 76), (1, 72), (2, 67)], MARIMBA, 0.2, 0.12, 0.6)


# win stings
def win_a():  # bell fanfare
    return jingle([(0, 72), (1, 76), (2, 79), (4, 84), (4, 79), (4, 76)], BELL, 0.45, 0.13, 1.4)


def win_b():  # 8-bit victory
    return jingle([(0, 67), (1, 72), (2, 76), (3, 79), (5, 76), (6, 79), (6, 84)], SQUARE, 0.2, 0.1, 0.8)


def win_c():  # marimba flourish
    notes = [(i, n) for i, n in enumerate((60, 64, 67, 72, 76, 79))] + [(8, 84), (8, 79), (8, 72)]
    return jingle(notes, MARIMBA, 0.35, 0.09, 1.2)


# ---------------------------------------------------------------- music loops (4 bars)
def music(bpm, chords, melody, lead, bass_partials=((1, 1), (2, 0.25)), swing=0.0, hats=True):
    beat = 60 / bpm
    buf = silence(beat * 16)
    for bar, (root, chord) in enumerate(chords):
        start = bar * 4 * beat
        for b in range(4):
            at = start + b * beat
            place(buf, tone(hz(root + (7 if b % 2 else 0)), beat * 0.9, bass_partials, 0.25, 0.008), at, 0.5)
            off = at + beat * (0.5 + swing)
            for n in chord:
                place(buf, tone(hz(n), 0.25, MARIMBA, 0.09), off, 0.16)
            place(buf, env(sine(sweep(120, 45, 0.18), 0.18), 0.002, 0.05), at, 0.55 if b % 2 == 0 else 0.0)
            if b % 2:
                place(buf, env(noise(0.12, 900, 5000), 0.001, 0.03), at, 0.22)
            if hats:
                place(buf, env(noise(0.05, 6000, 12000), 0.001, 0.012), off, 0.09)
    for i, n in enumerate(melody):  # one entry per half beat, None = rest
        if n is not None:
            at = i * beat / 2 + (beat * swing if i % 2 else 0)
            place(buf, tone(hz(n), 0.45, lead, 0.18), at, 0.38)
    return buf


C, G, Am, F = (48, (60, 64, 67)), (43, (59, 62, 67)), (45, (60, 64, 69)), (41, (60, 65, 69))


def music_a():  # bouncy and bright
    m = [76, None, 79, 76, 72, None, 74, None, 74, None, 79, 74, 71, None, 72, None,
         72, None, 76, 72, 69, None, 72, 74, 77, None, 76, 74, 72, None, None, None]
    return music(118, (C, G, Am, F), m, MARIMBA)


def music_b():  # relaxed, swung, bakery feel
    m = [79, None, None, 76, None, 72, None, None, 81, None, None, 79, None, 76, None, None,
         77, None, None, 72, None, 69, None, None, 74, None, 76, None, 74, None, 71, None]
    return music(96, (C, Am, F, G), m, BELL, swing=0.14, hats=False)


def music_c():  # fast and tense, for the last few balls
    m = [69, 72, 76, 72, 69, 72, 76, 81, 65, 69, 72, 69, 65, 69, 72, 77,
         67, 71, 74, 71, 67, 71, 74, 79, 68, 71, 74, 71, 68, 71, 76, 80]
    E = (40, (59, 64, 68))
    return music(140, (Am, F, G, E), m, SQUARE)


if __name__ == "__main__":
    SOUNDS = {
        "01_roll_A": roll_a(), "01_roll_B": roll_b(), "01_roll_C": roll_c(),
        "02_jump_A": jump_a(), "02_jump_B": jump_b(), "02_jump_C": jump_c(),
        "03_hit_A": hit("rubber"), "03_hit_B": hit("wood"), "03_hit_C": hit("spring"),
        "04_crack_A": crack_a(), "04_crack_B": crack_b(), "04_crack_C": crack_c(),
        "05_fall_A": fall_a(), "05_fall_B": fall_b(), "05_fall_C": fall_c(),
        "06_countdown_A": count(BELL, 523.25, 0.18),
        "06_countdown_B": count(MARIMBA, 392.0, 0.16),
        "06_countdown_C": count(SQUARE, 440.0, 0.07),
        "07_out_A": out_a(), "07_out_B": out_b(), "07_out_C": out_c(),
        "08_win_A": win_a(), "08_win_B": win_b(), "08_win_C": win_c(),
        "09_music_A": music_a(), "09_music_B": music_b(), "09_music_C": music_c(),
    }

    for name, x in SOUNDS.items():
        save(name, x)
