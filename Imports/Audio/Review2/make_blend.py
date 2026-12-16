"""Music between Bakery and Bounce: Bakery's electric piano and brushes with Bounce's
marimba pattern, plucked bass and kalimba tune. Run: python make_blend.py"""
from make_review2 import (CHORDS, Grid, bass, bass_note, brush, epiano, glock, hz, kalimba, kick,
                          mallet, pad, phrase, save, scale, shaker, voicing, wood)

CHORDS.update({"Gmaj9": (7, (4, 7, 11, 14)), "Em9": (4, (3, 7, 10, 14))})


def blend(bpm, swing, marimba, seed):
    """marimba: 0 to 1, how much of Bounce's pattern is played."""
    a = ["Gmaj9", "Em9", "Cmaj9", "D7sus"]
    mid = ["Cmaj9", "G/B", "Am7", "D7sus"]
    prog = a * 4 + mid * 2 + a * 2
    g = Grid(bpm, len(prog), swing=swing, seed=seed)
    L, b = g.loop, g.beat
    for bar, name in enumerate(prog):
        v = voicing(name, 55)
        calm = 16 <= bar < 24
        # Bakery: electric piano chord, with a quieter push later in the bar
        for k, n in enumerate(v):
            L.add(epiano(hz(n), (3.6 if calm else 2.4) * b, g.vel(0.6)), g.at(bar, 0) + 0.009 * k, 0.13,
                  (-0.25, 0.25)[k % 2], 0.38)
            if calm:
                L.add(pad(hz(n), 4.4 * b, 0.6, 1.0), g.at(bar, 0, 0), 0.03, (0.5, -0.5)[k % 2], 0.5)
        if not calm and g.chance(0.55):
            for k, n in enumerate(v[1:]):
                L.add(epiano(hz(n), 1.1 * b, g.vel(0.4)), g.at(bar, 5) + 0.007 * k, 0.08, (0.3, -0.3)[k % 2], 0.38)
        # Bounce: marimba pattern, thinned so it sits behind the chords
        if not calm and bar >= 2:
            top = v[0] + 12
            tones = [v[0], v[2 % len(v)], top, v[2 % len(v)], v[1], v[2 % len(v)], top, v[2 % len(v)]]
            for e, n in enumerate(tones):
                if e in (0, 4) or g.chance(0.35 + 0.5 * marimba):
                    L.add(mallet(hz(n), g.vel(0.7)), g.at(bar, e), g.vel(0.05 + 0.05 * marimba) * (1.3 if e in (0, 4) else 1),
                          -0.35, 0.3)
        root = bass_note(name)
        for e, n in ((0, root), (3, root), (4, root + 7), (6, root)):
            if e == 0 or (e == 4) or (not calm and g.chance(0.4 + 0.4 * marimba)):
                L.add(bass(hz(n), (1.2 if e == 0 else 0.55) * b, pluck=e != 0), g.at(bar, e), 0.42 if e == 0 else 0.32, 0, 0.05)
        for e in range(8):
            L.add(shaker(), g.at(bar, e), g.vel(0.03 if e % 2 == 0 else 0.055), 0.45, 0.15)
        for e in (2, 6):
            L.add(brush(), g.at(bar, e), g.vel(0.07 if calm or bar < 4 else 0.1), -0.15, 0.27)
        if bar >= 4 and not calm:
            L.add(kick(), g.at(bar, 0), 0.38, 0, 0.02)
            L.add(kick(), g.at(bar, 5 if g.chance(0.4) else 4), 0.28, 0, 0.02)
            if marimba > 0.5:
                L.add(wood(), g.at(bar, 6), g.vel(0.06), 0.2, 0.3)
    low, high = scale({7, 9, 11, 2, 4}, 67, 84), scale({7, 9, 11, 2, 4}, 74, 91)
    for start, notes, voice, gain in ((8, low, kalimba, 0.19), (12, high, glock, 0.12), (20, high, glock, 0.12),
                                      (24, low, kalimba, 0.19)):
        for bar, e, length, n in phrase(g.r, notes, prog[start:start + 4]):
            L.add(voice(hz(n)), g.at(start + bar, e), g.vel(gain), 0.2, 0.5)
    return L.render()


if __name__ == "__main__":
    save("music_main_D_stroll", blend(96, 0.07, 0.5, 4))       # the midpoint
    save("music_main_E_stroll_soft", blend(90, 0.1, 0.2, 6))    # leans to Bakery
    save("music_main_F_stroll_bright", blend(102, 0.04, 0.9, 9))  # leans to Bounce
