"""Cookie Crumble's finale splash (synthesised): a heavy plop, a wash of spray and a few droplets."""
import math, os, random, struct, wave

RATE = 44100
rnd = random.Random(8)
out = os.path.join(os.path.dirname(__file__), "..", "Final", "S_Milk_Splash.wav")
drops = [(0.35 + rnd.random() * 0.7, 500 + rnd.random() * 900) for _ in range(9)]
data, low, phase = [], 0.0, 0.0
for i in range(int(RATE * 1.3)):
    t = i / RATE
    noise = rnd.uniform(-1, 1)
    low += 0.22 * (noise - low)
    phase += 2 * math.pi * (60 + 160 * math.exp(-t * 14)) / RATE
    v = 1.0 * math.sin(phase) * math.exp(-t * 9) + 1.7 * low * math.exp(-t * 6) * min(1.0, t * 60)
    for at, f in drops:
        d = t - at
        if 0 <= d < 0.09:
            v += 0.22 * math.sin(2 * math.pi * (f + 2600 * d) * d) * math.exp(-d * 45)
    data.append(math.tanh(1.2 * v) * min(1.0, (1.3 - t) * 5))
peak = max(abs(v) for v in data)
with wave.open(out, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(v / peak * 0.95 * 32767)) for v in data))
