"""Writes the chosen sounds, with their variations, to ../Final. Run: python make_final.py"""
import numpy as np

import make_test_sounds as s1
from make_round2 import bonk, go_1, jump_d, splash_a, unit
from make_round4 import SNAPS

FINAL = s1.OUT.parent / "Final"
s1.OUT = FINAL  # save() writes here from now on
rng = np.random.default_rng(11)
mix, save = s1.mix, s1.save

for i in range(1, 5):
    # Cracks still speed up toward the break, with a different snap order and timing per take.
    order = rng.permutation(len(SNAPS))
    times = np.array((0.0, 0.34, 0.62, 0.9, 1.08, 1.22, 1.34)) + rng.uniform(-0.035, 0.035, 7)
    gains = (0.8, 0.4, 0.6, 0.65, 0.5, 0.9, 1.0)
    save(f"S_CookieCrack_{i:02d}", mix(1.6, *[(SNAPS[k], max(t, 0), g) for k, t, g in zip(order, times, gains)]))

    a, b, c, d = rng.permutation(len(SNAPS))[:4]
    save(f"S_CookieBreak_{i:02d}", mix(0.9, (SNAPS[a], 0.0, 1.0), (SNAPS[b], rng.uniform(0.04, 0.08), 0.8),
                                       (SNAPS[c], rng.uniform(0.14, 0.22), 0.35), (SNAPS[d], rng.uniform(0.3, 0.45), 0.15)))

save("S_Roll_Loop", s1.roll_a())
save("S_Jump", jump_d())
save("S_Hit_Soft", bonk("punch", 0))
save("S_Hit_Hard", bonk("punch", 1))
save("S_Countdown_Tick", s1.tone(523.25, 0.5, s1.BELL, 0.18))
save("S_Countdown_Go", unit(go_1()))
save("S_Splash", splash_a())
save("S_Win", s1.win_b())
# The music is now written by ../Review2/make_final_music.py (Stroll and Crunch).
