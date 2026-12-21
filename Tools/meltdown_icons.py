"""Draw the Meltdown sticker and reversible, single-channel pull indicator."""
from math import pi, sin, cos
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "Imports/UI"
INK = "#281b41"


def draw(glyph):
    image = Image.new("RGBA", (1024, 1024))
    pen = ImageDraw.Draw(image)

    def point(r, a):
        return (4 * (128 + r * cos(a)), 4 * (128 + r * sin(a)))

    def dot(r, colour):
        pen.ellipse((4*(128-r),)*2 + (4*(128+r),)*2, colour)

    if glyph:
        # One tapered stroke and a wide arrowhead at the end of a clockwise turn.
        path = [(i/180, -3.4 + 1.63*pi*i/180) for i in range(181)]
        ribbon = [point(47+62*t, a) for t, a in path]
        ribbon += [point(39+34*t, a) for t, a in reversed(path)]
        pen.polygon(ribbon, "white")
        a = path[-1][1]
        pen.polygon([point(124,a-.1),point(101,a+.54),point(48,a-.12)], "white")
        dot(20,"white")
    else:
        dot(107, INK)
        dot(97, "#d33a27")
        for i in range(3):
            angle = 2*pi*i/3
            for offset, width, colour in [(0,1,INK),(6,.84,"#ff8224"),(15,.47,"#ffda48"),(22,.19,"#fff1ac")]:
                ts = [n/180 for n in range(offset,181-offset)]
                def edge(t, side):
                    a = angle + 2.96*t
                    return point(114-76*t + side*width*32*sin(pi*t)**.79, a)
                pen.polygon([edge(t,1) for t in ts] + [edge(t,-1) for t in reversed(ts)],colour)
        dot(32, INK)
        pen.arc((420,420,604,604), 196, 330, "#694567", width=17)
    name = "T_UI_SwirlGlyph" if glyph else "T_Icon_Meltdown"
    image.resize((256,256), Image.Resampling.LANCZOS).save(OUT/(name+".png"))


if __name__ == "__main__":
    draw(False)
    draw(True)

