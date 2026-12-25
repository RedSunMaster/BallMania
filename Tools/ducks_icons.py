"""Draw the Ducks in a Row pictures: python Tools/ducks_icons.py  ->  Imports/UI/T_UI_DuckGlyph.png (white, tinted by the HUD) and T_MG_DucksInARow.png (menu icon).
Saved/new_games/2026-12-25/ducks/game/install.py brings both in."""
from pathlib import Path

from PIL import Image, ImageDraw

from rps_icons import CLEAR, canvas, circle, polygon, save

ROOT = Path(__file__).resolve().parents[1]
K = 8
INK, GOLD, BEAK, BLUE, WHITE, PINK = (36, 22, 56, 255), (255, 200, 40, 255), (255, 122, 40, 255), (40, 120, 255, 255), (255, 255, 255, 255), (240, 64, 112, 255)


def glyph(d):
    """A bath duck from the side"""
    d.ellipse([v * 4 for v in (30, 112, 206, 226)], "white")
    polygon(d, [(34, 160), (18, 98), (86, 126)])
    circle(d, 156, 82, 52)
    polygon(d, [(200, 70), (246, 88), (200, 106)])
    circle(d, 168, 70, 10, CLEAR)
    d.arc([v * 4 for v in (72, 128, 150, 196)], 10, 170, CLEAR, 11 * 4)


def icon():
    n = 256 * K
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = lambda *v: [x * K for x in v]

    def disc(x, y, r, c, rim=7):
        d.ellipse(k(x - r - rim, y - r - rim, x + r + rim, y + r + rim), fill=INK)
        d.ellipse(k(x - r, y - r, x + r, y + r), fill=c)

    def duck(x, y, s):
        for grow, body, bill in ((7, INK, INK), (0, GOLD, BEAK)):
            d.polygon(k(x + 30 * s, y - 34 * s - grow, x + 56 * s + grow, y - 24 * s, x + 30 * s, y - 14 * s + grow), fill=bill)
            d.ellipse(k(x - 36 * s - grow, y - 16 * s - grow, x + 34 * s + grow, y + 30 * s + grow), fill=body)
            d.polygon(k(x - 34 * s - grow, y + 6 * s, x - 44 * s - grow, y - 24 * s - grow, x - 10 * s, y - 8 * s), fill=body)
            d.ellipse(k(x - 4 * s - grow, y - 50 * s - grow, x + 38 * s + grow, y - 8 * s + grow), fill=body)
        d.ellipse(k(x + 20 * s, y - 37 * s, x + 28 * s, y - 29 * s), fill=INK)
    # the line climbs to the ball; the scissors are over the last duck
    duck(42, 210, .66)
    duck(98, 188, .66)
    duck(152, 158, .66)
    disc(204, 100, 41, BLUE)
    d.ellipse(k(181, 72, 203, 94), fill=WHITE)
    s = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    e = ImageDraw.Draw(s)
    for wide, blade, grip in ((19, INK, INK), (9, WHITE, PINK)):
        for m in (-1, 1):
            e.line(k(76 - 22 * m, 24, 76 + 17 * m, 112), fill=blade, width=wide * K)
            x = 76 + 24 * m
            r = 19 + (wide - 9) / 2
            e.ellipse(k(x - r, 128 - r, x + r, 128 + r), outline=grip, width=wide * K)
    e.ellipse(k(70, 68, 82, 80), fill=INK)
    im.alpha_composite(s.rotate(196, center=(76 * K, 76 * K), translate=(-6 * K, 24 * K), resample=Image.BICUBIC))
    return im.resize((256, 256), Image.LANCZOS)


if __name__ == "__main__":
    im = canvas()
    glyph(ImageDraw.Draw(im))
    save(im, "T_UI_DuckGlyph")
    icon().save(ROOT / "Imports/UI/T_MG_DucksInARow.png")
    v = Image.new("RGB", (840, 280), (236, 226, 240))
    v.paste((60, 40, 90), (280, 0, 840, 280))
    g = Image.open(ROOT / "Imports/UI/T_UI_DuckGlyph.png").convert("RGBA").resize((256, 256))
    for z, x in ((icon(), 12), (icon(), 292), (g, 572)):
        v.paste(z, (x, 12), z)
        t = z.resize((48, 48), Image.LANCZOS)
        v.paste(t, (x + 215, 225), t)
    v.save(ROOT / "Saved/new_games/2026-12-25/ducks/game/drafts/icons.png")
