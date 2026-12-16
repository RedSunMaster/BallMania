"""Hot Bomb's explosion (synthesised): a sharp crack, a falling thump and a rumbling tail."""
import math, os, random, struct, wave

RATE = 44100
rnd = random.Random(5)
out = os.path.join(os.path.dirname(__file__), "..", "Final", "S_Bomb_Boom.wav")
data, low, phase = [], 0.0, 0.0
for i in range(int(RATE * 1.4)):
    t = i / RATE
    noise = rnd.uniform(-1, 1)
    low += 0.08 * (noise - low)
    phase += 2 * math.pi * (38 + 90 * math.exp(-t * 9)) / RATE
    v = 0.6 * noise * math.exp(-t * 28) + 1.1 * math.sin(phase) * math.exp(-t * 4.5) + 2.6 * low * math.exp(-t * 3.2)
    data.append(math.tanh(1.4 * v) * min(1.0, (1.4 - t) * 5))
peak = max(abs(v) for v in data)
with wave.open(out, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(v / peak * 0.95 * 32767)) for v in data))
