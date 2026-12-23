"""Contact sheet: python sheet_any.py out.jpg columns width file=label ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); items = [a.rsplit('=', 1) for a in sys.argv[4:]]
h, font = w * 9 // 16, ImageFont.truetype('arialbd.ttf', 17)
im = Image.new('RGB', (cols * (w + 6), ((len(items) + cols - 1) // cols) * (h + 30)), 'white'); d = ImageDraw.Draw(im)
for i, (f, label) in enumerate(items):
    x, y = i % cols * (w + 6), i // cols * (h + 30)
    d.text((x + 4, y + 4), label, fill='black', font=font); im.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (x, y + 26))
im.save(out, quality=88)
