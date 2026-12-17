"""Draw the pictures that show what an action does, for the how to play card.

    python Tools/action_icons.py

Jump is a ball with an arrow up; boost is a ball with fading balls behind it.
Writes PNGs to `Imports/UI/Prompts/Actions/`; `Tools/prompt_icons_import.py`
imports them to `/Game/BallMania/UI/Prompts/Actions/` with the key icons.
"""
import os

from PIL import Image, ImageDraw

INK = (37, 23, 63, 255)
BLUE = (46, 123, 230, 255)
PINK = (255, 61, 127, 255)
WHITE = (255, 255, 255, 255)
S = 16     # drawing scale: the shapes below are in units of a 64 unit high icon
OUT = 4    # pixels per unit in the saved icon


def ball(size, cx, cy, r, opacity=1.0):
    """A quartered beach ball like the players', on its own layer."""
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    box = [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S]
    d.ellipse(box, fill=WHITE)
    inner = [(cx - r + 1.5) * S, (cy - r + 1.5) * S, (cx + r - 1.5) * S, (cy + r - 1.5) * S]
    d.pieslice(inner, 270, 360, fill=BLUE)
    d.pieslice(inner, 90, 180, fill=BLUE)
    d.ellipse(box, outline=INK, width=int(3.5 * S))
    if opacity < 1.0:
        layer.putalpha(layer.split()[3].point(lambda a: int(a * opacity)))
    return layer


def finish(im):
    im = im.resize((im.width * OUT // S, im.height * OUT // S), Image.LANCZOS)
    box = im.split()[3].point(lambda a: 255 if a > 8 else 0).getbbox()
    return im.crop((box[0] - 2, 0, box[2] + 2, im.height))


def jump():
    size = (64 * S, 64 * S)
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    shadow = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([11 * S, 55.5 * S, 41 * S, 62.5 * S], fill=INK[:3] + (46,))
    im.alpha_composite(shadow)
    im.alpha_composite(ball(size, 26, 34, 15))
    d = ImageDraw.Draw(im)
    w = 7 * S
    for a, b in (((52, 44), (52, 14)), ((41, 24), (52, 10)), ((52, 10), (63, 24))):
        d.line([a[0] * S, a[1] * S, b[0] * S, b[1] * S], fill=PINK, width=w)
        for x, y in (a, b):
            d.ellipse([x * S - w / 2, y * S - w / 2, x * S + w / 2, y * S + w / 2], fill=PINK)
    return finish(im)


def boost():
    size = (84 * S, 64 * S)
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    for cx, r, opacity in ((14, 10, 0.18), (27, 12, 0.34), (42, 14, 0.58), (62, 17, 1.0)):
        im.alpha_composite(ball(size, cx, 34, r, opacity))
    return finish(im)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    dest = os.path.join(here, "..", "Imports", "UI", "Prompts", "Actions")
    os.makedirs(dest, exist_ok=True)
    for name, icon in (("T_Act_Jump", jump()), ("T_Act_Boost", boost())):
        icon.save(os.path.join(dest, name + ".png"))
        print(name, icon.size)
