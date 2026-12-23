"""One picture of a game's captures: python sheet.py ButtonIt out.png [names...]"""
import glob, os, sys
from PIL import Image
f = [x for x in sorted(glob.glob("Saved/HUD/games/%s/*.png" % sys.argv[1])) if len(sys.argv) < 4 or any(n in x for n in sys.argv[3:])]
im = Image.new("RGB", (1500, 430 * ((len(f) + 1) // 2)))
for i, p in enumerate(f):
    im.paste(Image.open(p).convert("RGB").resize((748, 421)), (i % 2 * 752, i // 2 * 430))
im.save(sys.argv[2]); print([os.path.basename(x) for x in f])
