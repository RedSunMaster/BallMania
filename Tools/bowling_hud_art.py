"""Draw Bowling's aim dial, needle and speed tube in the sticker style (needs Pillow; run with system Python).

    python Tools/bowling_hud_art.py

Writes Imports/UI/T_Bowl_*.png at twice their on-screen size. Import into Content/BallMania/UI/Style.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Imports", "UI")
SS = 4                                             # supersample, then halve to 2x
INK, WHITE, CREAM = (38, 17, 69, 255), (255, 255, 255, 255), (232, 228, 242, 255)
GREEN, YELLOW, PINK = (58, 196, 92, 255), (255, 196, 40, 255), (255, 62, 126, 255)


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def s(*v):
    return [x * SS for x in v]


def save(img, name, shadow=True):
    w, h = img.width // SS, img.height // SS
    if shadow:
        soft = Image.new("RGBA", img.size, (20, 6, 40, 0))
        soft.putalpha(img.getchannel("A").point(lambda a: int(a * 0.35)))
        moved = Image.new("RGBA", img.size, (0, 0, 0, 0))
        moved.paste(soft, (0, 5 * SS))
        moved = moved.filter(ImageFilter.GaussianBlur(4 * SS))
        img = Image.alpha_composite(moved, img)
    img.resize((w * 2, h * 2), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


def dial():
    """440 x 260: a half-round sticker with zones over the needle's +-55 degrees. Pivot at (220, 225)."""
    img = canvas(440, 260)
    d = ImageDraw.Draw(img)
    cx, cy = 220, 225

    def half(r, drop, fill):
        d.pieslice(s(cx - r, cy - r, cx + r, cy + r), 180, 360, fill=fill)
        d.rounded_rectangle(s(cx - r, cy - 24, cx + r, cy + drop), radius=22 * SS, fill=fill)

    half(212, 24, INK)
    half(205, 17, WHITE)

    def band(a0, a1, r0, r1, fill):
        """An annular sector; angles in degrees from straight up."""
        n = 40
        pts = [(cx + r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
                cy - r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        pts += [(cx + r0 * math.sin(math.radians(a1 - (a1 - a0) * i / n)),
                 cy - r0 * math.cos(math.radians(a1 - (a1 - a0) * i / n))) for i in range(n + 1)]
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)

    band(-61, 61, 126, 188, INK)
    for a0, a1, c in ((-58, -29, PINK), (-27.5, -10.5, YELLOW), (-9, 9, GREEN), (10.5, 27.5, YELLOW), (29, 58, PINK)):
        band(a0, a1, 132, 182, c)
    save(img, "T_Bowl_Dial")


def needle():
    """48 x 196, pivot at the bottom centre."""
    img = canvas(48, 196)
    d = ImageDraw.Draw(img)
    d.polygon([tuple(s(*p)) for p in ((24, 2), (46, 44), (34, 42), (37, 194), (11, 194), (14, 42), (2, 44))], fill=INK)
    d.polygon([tuple(s(*p)) for p in ((24, 11), (38, 37), (28.5, 36), (31, 190), (17, 190), (19.5, 36), (10, 37))],
              fill=PINK)
    d.line(s(22, 40, 20, 186), fill=(255, 150, 185, 255), width=3 * SS)
    save(img, "T_Bowl_Needle", shadow=False)


def hub():
    img = canvas(68, 68)
    d = ImageDraw.Draw(img)
    for r, c in ((31, INK), (25, WHITE), (16, INK), (10, PINK)):
        d.ellipse(s(34 - r, 34 - r, 34 + r, 34 + r), fill=c)
    save(img, "T_Bowl_Hub")


def tube():
    """440 x 56: the empty pill, and a fill of the same size for the progress bar to mask."""
    img = canvas(440, 56)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(s(1, 1, 439, 55), radius=27 * SS, fill=INK)
    d.rounded_rectangle(s(8, 8, 432, 48), radius=20 * SS, fill=CREAM)
    save(img, "T_Bowl_Tube", shadow=False)

    grad = canvas(440, 56)
    g = ImageDraw.Draw(grad)
    stops = ((0.0, GREEN), (0.5, YELLOW), (1.0, PINK))
    for x in range(8 * SS, 432 * SS):
        t = (x / SS - 8) / 424
        (t0, a), (t1, b) = (stops[0], stops[1]) if t < 0.5 else (stops[1], stops[2])
        k = (t - t0) / (t1 - t0)
        g.line((x, 0, x, grad.height), fill=tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(4)))
    mask = Image.new("L", grad.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(s(8, 8, 432, 48), radius=20 * SS, fill=255)
    out = canvas(440, 56)
    out.paste(grad, (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle(s(26, 13, 414, 19), radius=3 * SS, fill=(255, 245, 225, 255))   # gloss
    save(out, "T_Bowl_TubeFill", shadow=False)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    dial()
    needle()
    hub()
    tube()
    print("written to", OUT)
