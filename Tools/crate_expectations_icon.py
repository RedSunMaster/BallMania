"""Draw the Crate Expectations menu icon: python Tools/crate_expectations_icon.py  ->  Imports/UI/T_MG_CrateExpectations.png (256 px): three crates, a gold lid on the top one, the tide at their feet.
Saved/new_games/2026-12-25/crate/game/install.py brings it in."""
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
K = 8
INK, WOOD, DARK, TEAL, DEEP, GOLD, WHITE, SEA = (36, 22, 56, 255), (226, 150, 78, 255), (150, 84, 44, 255), (54, 158, 158, 255), (26, 96, 104, 255), (255, 200, 40, 255), (255, 255, 255, 255), (40, 150, 235, 255)


def icon():
    im = Image.new("RGBA", (256 * K, 256 * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = lambda *v: [x * K for x in v]

    def crate(x, y, s, body, rim):
        d.rounded_rectangle(k(x - 7, y - 7, x + s + 7, y + s + 7), 12 * K, fill=INK)
        d.rounded_rectangle(k(x, y, x + s, y + s), 6 * K, fill=rim)
        d.rectangle(k(x + 14, y + 14, x + s - 14, y + s - 14), fill=body)
        d.line(k(x + 14, y + s - 14, x + s - 14, y + 14), fill=rim, width=13 * K)
    crate(32, 142, 88, WOOD, DARK)
    crate(136, 142, 88, TEAL, DEEP)
    crate(84, 46, 88, WOOD, DARK)
    d.rounded_rectangle(k(70, 22, 186, 54), 12 * K, fill=INK)
    d.rounded_rectangle(k(77, 29, 179, 47), 6 * K, fill=GOLD)
    top = [(x, 206 + 8 * sin(x / 256 * 6 * pi)) for x in range(9, 248)]                  # the water, over the lower crates' feet
    for grow, c in ((7, INK), (0, SEA)):
        d.polygon([(x * K, (y - grow) * K) for x, y in top] + k(240 + grow, 240 + grow) + k(16 - grow, 240 + grow), fill=c)
    d.line([(x * K, (y + 9) * K) for x, y in top[8:-8]], fill=WHITE, width=6 * K, joint="curve")
    return im.resize((256, 256), Image.LANCZOS)


if __name__ == "__main__":
    im = icon()
    im.save(ROOT / "Imports/UI/T_MG_CrateExpectations.png")
    v = Image.new("RGB", (600, 280), (236, 226, 240))
    v.paste((60, 40, 90), (300, 0, 600, 280))
    for x in (12, 312):
        v.paste(im, (x, 12), im)
        t = im.resize((48, 48), Image.LANCZOS)
        v.paste(t, (x + 230, 225), t)
    v.save(ROOT / "Saved/new_games/2026-12-25/crate/game/icon_check.png")
