"""Draw Rock Paper Stampede's catalogue icon and tintable HUD masks.

Run python Tools/rps_icons.py. Import the PNGs from Imports/UI as UI textures.
Both edge markers point right at zero rotation.
"""
from math import cos, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "Imports" / "UI"
SIZE, AA = 256, 4
INK = "#25173f"
CLEAR = (0, 0, 0, 0)


def canvas():
    return Image.new("RGBA", (SIZE * AA, SIZE * AA))


def polygon(draw, vertices, fill="white", rim=0):
    pts = [(round(x * AA), round(y * AA)) for x, y in vertices]
    draw.polygon(pts, fill)
    if rim:
        draw.line(pts + [pts[0]], INK, round(rim * AA), joint="curve")
        for x, y in vertices:
            circle(draw, x, y, rim / 2, INK)


def circle(draw, x, y, radius, fill="white", rim=0):
    box = [(x - radius) * AA, (y - radius) * AA, (x + radius) * AA, (y + radius) * AA]
    draw.ellipse(box, fill, outline=INK if rim else None, width=round(rim * AA))


# All three shapes use the same 256-unit design for the menu and badges.
# The white badge masks use negative space in place of dark facet lines.
def rock(d, menu):
    a, b, c, e, f, g, h, j = [(54, 210), (208, 210), (246, 180), (232, 110),
                              (182, 46), (120, 46), (51, 90), (10, 179)]
    p = (139, 143)
    for face, colour in [([p, a, b, c, e, f], "#ea5c20"), ([p, f, g, h], "#ffad38"),
                         ([p, h, j, a], "#ff8328")]:
        polygon(d, face, colour if menu else "white", 16 if menu else 0)
    if not menu:
        for x, y in (a, f, h):
            d.line([(x * AA, y * AA), (p[0] * AA, p[1] * AA)], CLEAR, 16 * AA)


def paper(d, menu):
    # Match the paper hat and sticky note in 03-rock-paper-stampede-closeup.
    if menu:
        polygon(d, [(10, 121), (246, 121), (128, 183)], "#f6faff", 13)
        polygon(d, [(40, 155), (128, 42), (215, 155), (128, 173)], "#c9f0ff", 13)
        polygon(d, [(128, 42), (215, 155), (128, 173)], "#6acaff", 13)
        polygon(d, [(10, 121), (128, 159), (246, 121), (199, 207), (57, 207)], "#36acff", 15)
    else:
        polygon(d, [(53, 126), (128, 37), (203, 126), (128, 148)])
        polygon(d, [(7, 130), (128, 167), (249, 130), (205, 213), (51, 213)])


def scissors(d, menu):
    for side in (1, -1):
        blade = [(97, 237), (91, 184), (-50, 54), (-72, 82)]
        polygon(d, [(128 + side * x, y) for x, y in blade], "#e5e2fa" if menu else "white", 14 if menu else 0)
    for x in (60, 196):
        circle(d, x, 62, 52, "#ab54e9" if menu else "white", 12 if menu else 0)
        circle(d, x, 62, 25, INK if menu else CLEAR)
    if menu:
        circle(d, 128, 122, 20, "#ffcf36", 9)


TYPES = {"Rock": rock, "Paper": paper, "Scissors": scissors}


def radial(deg, radius, cy=128):
    theta = radians(deg)
    return 128 + radius * cos(theta), cy + radius * sin(theta)


def menu_icon():
    im = canvas()
    d = ImageDraw.Draw(im)
    # Follow the cycle clockwise, rock beats scissors beats paper beats rock.
    for start, end, cy in [(-54, -12, 134), (67, 115, 129), (189, 233, 134)]:
        neck = end - 12
        arrow = [radial(a, 110, cy) for a in range(start, neck + 1)]
        arrow += [radial(neck, 122, cy), radial(end, 101, cy), radial(neck, 80, cy)]
        arrow += [radial(a, 93, cy) for a in range(neck, start - 1, -1)]
        polygon(d, arrow, "#ffcf36", 6)
    for draw, x, y, width, angle in [(rock, 128, 51, 104, 0), (scissors, 198, 168, 106, -9),
                                     (paper, 60, 168, 114, 9)]:
        layer = canvas()
        draw(ImageDraw.Draw(layer), True)
        layer = layer.rotate(angle, expand=True)
        layer.thumbnail((round(layer.width * width / SIZE),) * 2, Image.Resampling.LANCZOS)
        im.alpha_composite(layer, (x * AA - layer.width // 2, y * AA - layer.height // 2))
    return im


def marker(d, name):
    if name == "Ring":
        circle(d, 128, 128, 121)
        circle(d, 128, 128, 104, CLEAR)
    elif name == "Danger":
        for a in range(-90, 270, 72):
            polygon(d, [radial(a - 20, 124), radial(a, 75), radial(a + 20, 124)])
    elif name == "Chevron":
        polygon(d, [(43, 52), (85, 8), (213, 128), (85, 248), (43, 204), (123, 128)])
    elif name == "Triangle":
        polygon(d, [(32, 12), (238, 128), (32, 244)])


def save(im, stem):
    icon = im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    icon.save(OUT / (stem + ".png"))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, shape in TYPES.items():
        image = canvas()
        shape(ImageDraw.Draw(image), False)
        save(image, f"T_UI_{name}Glyph")
    for name in ("Ring", "Danger", "Chevron", "Triangle"):
        image = canvas()
        marker(ImageDraw.Draw(image), name)
        save(image, f"T_UI_RPS{name}")
    save(menu_icon(), "T_Icon_RockPaperStampede")
