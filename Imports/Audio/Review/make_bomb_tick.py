"""One clockwork tick for Hot Bomb (synthesised). The game pitches it up and down for tick / tock."""
import math, os, random, struct, wave

RATE = 44100
rnd = random.Random(1)
out = os.path.join(os.path.dirname(__file__), "..", "Final", "S_Bomb_Tick.wav")
data = []
for i in range(int(RATE * 0.09)):
    t = i / RATE
    click = rnd.uniform(-1, 1) * math.exp(-t * 900)
    ring = math.sin(2 * math.pi * 2100 * t) * math.exp(-t * 110)
    wood = math.sin(2 * math.pi * 760 * t) * math.exp(-t * 55)
    data.append(0.5 * click + 0.45 * ring + 0.6 * wood)
peak = max(abs(v) for v in data)
with wave.open(out, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(v / peak * 0.9 * 32767)) for v in data))
