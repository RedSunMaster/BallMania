"""Turn Kenney's Input Prompts (1.5, CC0) into Ball Mania's key and button icons.

Run outside the editor, with the pack unzipped somewhere of its own:

    python -I Tools/prompt_icons_kenney.py Imports/UI/KenneyInputPrompts

Needs Pillow, numpy and PyMuPDF (which draws the pack's SVGs). Writes PNGs to
`Imports/UI/PromptsKenney/<Device>/` under the same names as the icons they
replace, a `manifest.json` beside them (source file, size, aspect ratio and the
actions each icon serves) and a review sheet, old icon beside new, to
`Saved/PromptReview/kenney_contact_sheet.png`. `Tools/prompt_icons_kenney_import.py`
imports them in the editor.

The look, chosen to match the sticker UI:
- The pack's filled ("solid") icons, drawn from the vector SVGs, not the outline
  ones: a hairline outline vanishes at the 34 to 60 px a prompt is drawn at.
- Keys, shoulders, sticks and the d-pad are the UI's ink (37, 23, 63) with
  their lettering and details in white, like the dark keys in the approved
  mockups. The pack's red highlight becomes the UI pink.
- Face buttons keep the pack's colour discs (Xbox and PlayStation), with the
  symbol in ink.
- Every icon gets the same white sticker rim, so a dark key still reads over a
  dark level, and the same canvas height and margin, so they line up in a row.
  A wide key (Space, Shift, Tab, Enter) stays wide: the canvas grows sideways,
  and `WBP_PromptSeg` sizes its box from the texture's aspect ratio.
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

INK = (37, 23, 63)          # Tools/action_icons.py's ink
PINK = (255, 61, 127)
WHITE = (255, 255, 255)
KENNEY_RED = (0xE7, 0x32, 0x46)

H = 256        # every canvas is this tall
MARGIN = 10    # clear space round the rim, all four sides, in output pixels
RIM = 10       # white sticker rim, in output pixels
KEY_OPTICAL = 0.96   # a square key looks bigger than a disc of the same height
WORK = 8       # SVG units to working pixels (the pack's icons are 64 units)
SS = 4         # supersampling for a smooth rim edge

KB, PS, XB = "Keyboard & Mouse/Vector", "PlayStation Series/Vector", "Xbox Series/Vector"

# (device folder, texture name, recipe, shape, actions it shows, note)
# recipe: a file name, or ("enter",), ("cluster", [files]), ("arrows4", [file])
# shape: "key" for rounded-rect keys (optically shrunk a little), else "round"
ICONS = [
    ("Keyboard", "T_Key_A", KB + "/keyboard_a", "key", ["prev"], ""),
    ("Keyboard", "T_Key_D", KB + "/keyboard_d", "key", ["next"], ""),
    ("Keyboard", "T_Key_E", KB + "/keyboard_e", "key", ["interact", "secondary"], ""),
    ("Keyboard", "T_Key_H", KB + "/keyboard_h", "key", ["code"], "the lobby's show and hide the join code"),
    ("Keyboard", "T_Key_I", KB + "/keyboard_i", "key", ["invite"], ""),
    ("Keyboard", "T_Key_Q", KB + "/keyboard_q", "key", ["primary"], ""),
    ("Keyboard", "T_Key_R", KB + "/keyboard_r", "key", ["ready"], ""),
    ("Keyboard", "T_Key_W", KB + "/keyboard_w", "key", ["(move, until KeyIcon uses T_Key_WASD)"], ""),
    ("Keyboard", "T_Key_Esc", KB + "/keyboard_escape", "key", ["pause", "back"], ""),
    ("Keyboard", "T_Key_Shift", KB + "/keyboard_shift", "key", ["boost"], ""),
    ("Keyboard", "T_Key_Space", KB + "/keyboard_space", "key", ["jump", "overview"], ""),
    ("Keyboard", "T_Key_Tab", KB + "/keyboard_tab", "key", ["setup", "tabnext"], ""),
    ("Keyboard", "T_Key_Enter_Wide", ("enter",), "key", ["start", "select"],
     "made: keyboard_shift's wide key with keyboard_numpad_enter's ENTER lettering"),
    ("Keyboard", "T_Key_Enter", ("enter",), "key", ["main menu SELECT hint"],
     "same wide Enter; the main menu's 42x42 AcceptKey image must be widened"),
    ("Keyboard", "T_Key_Up", KB + "/keyboard_arrow_up", "key", ["main menu MOVE hint"], ""),
    ("Keyboard", "T_Key_Down", KB + "/keyboard_arrow_down", "key", ["main menu MOVE hint"], ""),
    ("Keyboard", "T_Key_Mouse_Left", KB + "/mouse_left", "round", ["spin"], ""),
    ("Keyboard", "T_Key_Mouse_Look", KB + "/mouse_horizontal", "round", ["look"],
     "pack icon replaces the hand-made one; mouse_move's four hairline arrows vanished at hint size"),
    ("Keyboard", "T_Key_WASD", ("cluster", [KB + "/keyboard_w", KB + "/keyboard_a", KB + "/keyboard_s", KB + "/keyboard_d"]),
     "key", ["move (new)"], "made: W, A, S, D keys in an inverted T"),
    ("Keyboard", "T_Key_Arrows", ("cluster", [KB + "/keyboard_arrow_up", KB + "/keyboard_arrow_left",
                                              KB + "/keyboard_arrow_down", KB + "/keyboard_arrow_right"]),
     "key", ["move alternative (new)"], "made: arrow keys in an inverted T"),

    ("PlayStation", "T_PS_Cross", PS + "/playstation_button_color_cross", "round", ["jump", "select"], ""),
    ("PlayStation", "T_PS_Circle", PS + "/playstation_button_color_circle", "round", ["boost", "back"], ""),
    ("PlayStation", "T_PS_Square", PS + "/playstation_button_color_square", "round", ["start"], ""),
    ("PlayStation", "T_PS_Triangle", PS + "/playstation_button_color_triangle", "round", ["ready", "overview"], ""),
    ("PlayStation", "T_PS_L1", PS + "/playstation_trigger_l1", "round", ["prev", "tabprev"], ""),
    ("PlayStation", "T_PS_R1", PS + "/playstation_trigger_r1", "round", ["next", "interact", "tabnext"], ""),
    ("PlayStation", "T_PS_L2", PS + "/playstation_trigger_l2", "round", ["primary"], ""),
    ("PlayStation", "T_PS_R2", PS + "/playstation_trigger_r2", "round", ["secondary"], ""),
    ("PlayStation", "T_PS_Options", ("disc_glyph", [PS + "/playstation5_button_options"]), "round", ["pause"],
     "made: the Options button's three lines, white on an ink disc (the pack's tall thin pill was a sliver at hint size)"),
    ("PlayStation", "T_PS_Share", ("disc_glyph", [PS + "/playstation5_button_create"]), "round", ["setup"],
     "made: the Create button's rays, white on an ink disc (the pack's pill was a sliver at hint size)"),
    ("PlayStation", "T_PS_Dpad_UP", PS + "/playstation_dpad_up", "round", ["invite"], ""),
    ("PlayStation", "T_PS_Dpad_Down", PS + "/playstation_dpad_down", "round", ["code"], ""),
    ("PlayStation", "T_PS_Dpad", PS + "/playstation_dpad_vertical", "round", ["menu up/down hint (new)"], ""),
    ("PlayStation", "T_PS_L", PS + "/playstation_stick_l", "round", ["(move, until KeyIcon uses T_PS_L_Move)"], ""),
    ("PlayStation", "T_PS_R", PS + "/playstation_stick_r", "round", ["spin"], ""),
    ("PlayStation", "T_PS_L_Move", ("arrows4", [PS + "/playstation_stick_top_l"]),
     "round", ["move (new)"], "made: the stick from above (stick_top) with an arrow each side"),
    ("PlayStation", "T_PS_R_Move", ("arrows4", [PS + "/playstation_stick_top_r"]),
     "round", ["look (new)"], "made: as T_PS_L_Move for the right stick"),

    ("Xbox", "T_Xbox_A_Color", XB + "/xbox_button_color_a", "round", ["jump", "select", "main menu SELECT hint"], ""),
    ("Xbox", "T_Xbox_B_Color", XB + "/xbox_button_color_b", "round", ["boost", "back"], ""),
    ("Xbox", "T_Xbox_X_Color", XB + "/xbox_button_color_x", "round", ["start"], ""),
    ("Xbox", "T_Xbox_Y_Color", XB + "/xbox_button_color_y", "round", ["ready", "overview"], ""),
    ("Xbox", "T_Xbox_LB", XB + "/xbox_lb", "round", ["prev", "tabprev"], ""),
    ("Xbox", "T_Xbox_RB", XB + "/xbox_rb", "round", ["next", "interact", "tabnext"], ""),
    ("Xbox", "T_Xbox_LT", XB + "/xbox_lt", "round", ["primary"], ""),
    ("Xbox", "T_Xbox_RT", XB + "/xbox_rt", "round", ["secondary"], ""),
    ("Xbox", "T_Xbox_View", XB + "/xbox_button_view", "round", ["setup"], ""),
    ("Xbox", "T_Xbox_Menu", XB + "/xbox_button_menu", "round", ["pause (new: Xbox had no pause icon)"], ""),
    ("Xbox", "T_Xbox_Dpad_Up", XB + "/xbox_dpad_up", "round", ["invite"], ""),
    ("Xbox", "T_Xbox_Dpad_Down", XB + "/xbox_dpad_down", "round", ["code"], ""),
    ("Xbox", "T_Xbox_Dpad", XB + "/xbox_dpad_vertical", "round", ["main menu MOVE hint"], ""),
    ("Xbox", "T_Xbox_L", XB + "/xbox_stick_l", "round", ["(move, until KeyIcon uses T_Xbox_L_Move)"], ""),
    ("Xbox", "T_Xbox_R", XB + "/xbox_stick_r", "round", ["spin"], ""),
    ("Xbox", "T_Xbox_L_Move", ("arrows4", [XB + "/xbox_stick_top_l"]),
     "round", ["move (new)"], "made: the stick from above (stick_top) with an arrow each side"),
    ("Xbox", "T_Xbox_R_Move", ("arrows4", [XB + "/xbox_stick_top_r"]),
     "round", ["look (new)"], "made: as T_Xbox_L_Move for the right stick"),
]


# ---------------------------------------------------------------- drawing

def render(pack, name):
    """The SVG as straight-alpha RGBA floats (0..1), WORK pixels per unit."""
    page = pymupdf.open(os.path.join(pack, name + ".svg"))[0]
    pix = page.get_pixmap(matrix=pymupdf.Matrix(WORK, WORK), alpha=True)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 4).astype(np.float32) / 255
    rgb = a[..., :3] / np.maximum(a[..., 3:], 1e-6)       # MuPDF gives premultiplied colour
    return np.dstack([np.clip(rgb, 0, 1), a[..., 3]])


def holes(alpha):
    """Pixels enclosed by the drawing but not drawn: lettering and details cut out of a key."""
    solid = Image.fromarray(((alpha > 0.5) * 255).astype(np.uint8))
    pad = Image.new("L", (solid.width + 4, solid.height + 4), 0)
    pad.paste(solid, (2, 2))
    ImageDraw.floodfill(pad, (0, 0), 128)
    inside = np.array(pad)[2:-2, 2:-2] == 0
    # reach under the drawing's soft inner edge so no background shows through
    grown = Image.fromarray((inside * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    return (np.array(grown) > 0) & ~(np.array(pad)[2:-2, 2:-2] == 128)


def recolour(img):
    """Pack white -> ink, pack red -> pink, other colours kept; holes filled in white
    on an ink icon or ink on a coloured one. Returns straight-alpha RGBA floats."""
    rgb, alpha = img[..., :3], img[..., 3]
    seen = alpha > 0.5
    white = (rgb.min(axis=2) > 0.9) & seen
    red = (np.abs(rgb - np.array(KENNEY_RED) / 255).sum(axis=2) < 0.25) & seen
    coloured = seen & ~white & ~red
    mono = coloured.sum() < 0.2 * seen.sum()       # mostly white: a key, shoulder, stick or d-pad
    out = rgb.copy()
    out[np.abs(rgb - 1).sum(axis=2) < 0.3] = np.array(INK) / 255 if mono else rgb[np.abs(rgb - 1).sum(axis=2) < 0.3]
    if mono:   # only the highlight on an ink icon: Xbox B's own orange-red stays
        redish = np.abs(rgb - np.array(KENNEY_RED) / 255).sum(axis=2) < 0.4
        out[redish] = np.array(PINK) / 255
    fill = np.array(WHITE if mono else INK, np.float32) / 255
    hole = holes(alpha).astype(np.float32)
    # composite the drawing over a hole-coloured underlay
    a = alpha + hole * (1 - alpha)
    col = (out * alpha[..., None] + fill * (hole * (1 - alpha))[..., None]) / np.maximum(a[..., None], 1e-6)
    return np.dstack([col, a])


def make_enter(pack):
    """A wide, low Enter key: keyboard_shift's key with keyboard_numpad_enter's lettering."""
    key = render(pack, KB + "/keyboard_shift")
    body = np.maximum(key[..., 3], holes(key[..., 3]).astype(np.float32))      # the key without SHIFT
    word = render(pack, KB + "/keyboard_numpad_enter")
    letters = holes(word[..., 3])
    # keep only the letters: the numpad key's body has no other holes
    ys, xs = np.nonzero(letters)
    by, bx = np.nonzero(body > 0.5)
    dy = int(round((by.min() + by.max()) / 2 - (ys.min() + ys.max()) / 2))
    dx = int(round((bx.min() + bx.max()) / 2 - (xs.min() + xs.max()) / 2))
    cut = np.roll(np.roll(1 - word[..., 3], dy, axis=0), dx, axis=1)       # letters are where the numpad key is clear
    mask = np.zeros_like(body)
    mask[ys.min() + dy - 8:ys.max() + dy + 9, xs.min() + dx - 8:xs.max() + dx + 9] = 1
    alpha = body * (1 - cut * mask)
    out = np.ones(key.shape, np.float32)
    out[..., 3] = alpha
    return out


def cluster(pack, names):
    """Four keys in an inverted T (up, left, down, right order), each already recoloured."""
    keys = [crop(recolour(big_letters(render(pack, n)))) for n in names]
    k = keys[0].shape[0]
    gap = int(k * 0.08)
    w = 3 * k + 2 * gap
    out = np.zeros((2 * k + gap, w, 4), np.float32)
    for img, (x, y) in zip(keys, [(k + gap, 0), (0, k + gap), (k + gap, k + gap), (2 * (k + gap), k + gap)]):
        out[y:y + img.shape[0], x:x + img.shape[1]] = img
    return out


def arrows4(pack, name):
    """A stick seen from above with a solid arrow on each side: push it any way.
    Drawn like the pack's mouse_move arrows. (The pack's own stick icons only
    have left/right or up/down arrows, and laying the two over each other
    merged the top arrow into the stick's rim.)"""
    base = crop(render(pack, name))
    s = base.shape[0]
    tri, gap = int(s * 0.2), int(s * 0.07)
    pad = tri + gap
    size = s + 2 * pad
    alpha = Image.new("L", (size * SS, size * SS), 0)
    d = ImageDraw.Draw(alpha)
    c, half, far = size * SS / 2, tri * SS * 0.95, (size - 1) * SS
    near = tri * SS
    d.polygon([(c - half, near), (c + half, near), (c, 0)], fill=255)               # up
    d.polygon([(c - half, far - near), (c + half, far - near), (c, far)], fill=255)  # down
    d.polygon([(near, c - half), (near, c + half), (0, c)], fill=255)               # left
    d.polygon([(far - near, c - half), (far - near, c + half), (far, c)], fill=255)  # right
    alpha = np.array(alpha.resize((size, size), Image.LANCZOS)).astype(np.float32) / 255
    out = np.ones((size, size, 4), np.float32)
    out[..., 3] = alpha
    out[pad:pad + s, pad:pad + base.shape[1], 3] = np.maximum(out[pad:pad + s, pad:pad + base.shape[1], 3], base[..., 3])
    return out


def disc_glyph(pack, name, fill=0.58):
    """The glyph drawn above a PlayStation 5 Options or Create button (three lines, or rays), white
    on an ink disc. The pack draws those buttons as a tall thin pill under the glyph, which is a
    sliver at hint size; the disc matches the face buttons' size and shape."""
    img = crop(render(pack, name))
    rows = img[..., 3].max(axis=1) > 0.5
    # the glyph is everything above the widest fully clear band of rows (the gap over the pill;
    # the Options lines have narrower gaps between them)
    bands, start = [], None
    for y, drawn in enumerate(rows):
        if not drawn and start is None:
            start = y
        elif drawn and start is not None:
            bands.append((y - start, start))
            start = None
    gap = max(bands)[1]
    glyph = Image.fromarray((crop(img[:gap])[..., 3] * 255).astype(np.uint8))
    size = 512 * SS
    scale = min(size * fill / glyph.width, size * fill / glyph.height)
    glyph = glyph.resize((max(1, int(glyph.width * scale)), max(1, int(glyph.height * scale))), Image.LANCZOS)
    disc = Image.new("L", (size, size), 0)
    ImageDraw.Draw(disc).ellipse((0, 0, size - 1, size - 1), fill=255)
    white = Image.new("L", (size, size), 0)
    white.paste(glyph, ((size - glyph.width) // 2, (size - glyph.height) // 2))
    disc, white = disc.resize((512, 512), Image.LANCZOS), white.resize((512, 512), Image.LANCZOS)
    w = np.array(white).astype(np.float32)[..., None] / 255
    out = np.zeros((512, 512, 4), np.float32)
    out[..., :3] = np.array(INK, np.float32) / 255 * (1 - w) + w
    out[..., 3] = np.array(disc).astype(np.float32) / 255
    return out


def big_letters(img, grow=1.3):
    """A key with its lettering scaled up about its centre: in a four-key cluster
    the pack's letters are too small to read at hint size."""
    alpha = img[..., 3]
    body = np.maximum(alpha, holes(alpha).astype(np.float32))
    letters = Image.fromarray(((1 - alpha) * (body > 0.5) * 255).astype(np.uint8))
    box = letters.getbbox()
    glyph = letters.crop(box)
    w, h = int(glyph.width * grow), int(glyph.height * grow)
    glyph = glyph.resize((w, h), Image.LANCZOS)
    layer = Image.new("L", letters.size, 0)
    layer.paste(glyph, ((box[0] + box[2] - w) // 2, (box[1] + box[3] - h) // 2))
    out = img.copy()
    out[..., :3] = 1
    out[..., 3] = body * (1 - np.array(layer).astype(np.float32) / 255)
    return out


def crop(img, threshold=0.03):
    ys, xs = np.nonzero(img[..., 3] > threshold)
    return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def to_image(img):
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def sticker(icon):
    """Add the white rim round an icon already at its final size."""
    pad = RIM + 2
    canvas = Image.new("RGBA", (icon.width + pad * 2, icon.height + pad * 2), (0, 0, 0, 0))
    canvas.alpha_composite(icon, (pad, pad))
    alpha = canvas.split()[3]
    big = alpha.resize((canvas.width * SS, canvas.height * SS), Image.LANCZOS)
    big = big.point(lambda a: 255 if a > 96 else 0)
    big = big.filter(ImageFilter.GaussianBlur(RIM * SS * 0.55))
    big = big.point(lambda a: 255 if a > 26 else 0)
    grown = big.resize(canvas.size, Image.LANCZOS)
    rim = Image.new("RGBA", canvas.size, WHITE + (0,))
    rim.putalpha(Image.fromarray(np.maximum(np.array(grown), np.array(alpha))))
    rim.alpha_composite(canvas)
    return rim


def normalise(img, shape):
    """Scale to the shared height, rim it, centre it on a canvas H tall with MARGIN all round.
    Returns the canvas and the drawing's box on it."""
    img = crop(img)
    inner = (H - 2 * MARGIN - 2 * RIM) * (KEY_OPTICAL if shape == "key" else 1.0)
    scale = inner / img.shape[0]
    w = max(1, int(round(img.shape[1] * scale)))
    icon = to_image(img).resize((w, int(round(inner))), Image.LANCZOS)
    stuck = sticker(icon)
    bbox = stuck.split()[3].point(lambda a: 255 if a > 8 else 0).getbbox()
    stuck = stuck.crop(bbox)
    width = int(math.ceil((stuck.width + 2 * MARGIN) / 4.0) * 4)
    canvas = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    x, y = (width - stuck.width) // 2, (H - stuck.height) // 2
    canvas.alpha_composite(stuck, (x, y))
    return canvas, (x, y, x + stuck.width, y + stuck.height)


def build(pack, recipe):
    if isinstance(recipe, str):
        return recolour(render(pack, recipe))
    if recipe[0] == "enter":
        return recolour(make_enter(pack))
    if recipe[0] == "cluster":
        return cluster(pack, recipe[1])
    if recipe[0] == "arrows4":
        return recolour(arrows4(pack, recipe[1][0]))
    if recipe[0] == "disc_glyph":
        return disc_glyph(pack, recipe[1][0])
    raise ValueError(recipe)


# ---------------------------------------------------------------- review sheet

def contact_sheet(rows, old_root, path, font_path):
    font = ImageFont.truetype(font_path, 22) if os.path.exists(font_path) else ImageFont.load_default()
    small = ImageFont.truetype(font_path, 15) if os.path.exists(font_path) else ImageFont.load_default()
    row_h, col_w, cols = 96, 1180, 2
    per = int(math.ceil(len(rows) / float(cols)))
    sheet = Image.new("RGBA", (col_w * cols + 20, per * row_h + 90), (232, 234, 245, 255))
    d = ImageDraw.Draw(sheet)
    d.text((20, 14), "Prompt icons: old (left pair) vs Kenney (right pair). Each pair: on a white pill at 48 px, and over a dark level at 48 px.",
           font=font, fill=INK)
    d.text((20, 48), "Kenney Input Prompts 1.5, CC0. Aspect = width / height of the new canvas.", font=small, fill=INK)

    def chip(img, x, y, dark):
        hgt = 48
        w = max(1, int(round(img.width * hgt / img.height)))
        im = img.resize((w, hgt), Image.LANCZOS)
        bg = (60, 52, 90, 255) if dark else (250, 250, 255, 255)
        d.rounded_rectangle((x, y, x + w + 28, y + hgt + 16), radius=(hgt + 16) // 2, fill=bg)
        sheet.alpha_composite(im, (x + 14, y + 8))
        return x + w + 40

    for i, r in enumerate(rows):
        cx, cy = 20 + (i // per) * col_w, 80 + (i % per) * row_h
        d.rounded_rectangle((cx, cy, cx + col_w - 30, cy + row_h - 8), radius=14, fill=(255, 255, 255, 255))
        d.text((cx + 12, cy + 8), r["name"], font=font, fill=INK)
        d.text((cx + 12, cy + 38), ", ".join(r["actions"])[:48], font=small, fill=(90, 80, 130))
        d.text((cx + 12, cy + 58), "%s  %dx%d  aspect %.2f" % (os.path.basename(r["source"])[-30:], r["size"][0], r["size"][1], r["aspect"]),
               font=small, fill=(46, 123, 230))
        x = cx + 420
        old = os.path.join(old_root, r["device"], r["name"] + ".png")
        if os.path.exists(old):
            o = Image.open(old).convert("RGBA")
            x = chip(o, x, cy + 12, False)
            x = chip(o, x, cy + 12, True)
        else:
            d.text((x + 10, cy + 30), "(new)", font=font, fill=(200, 60, 110))
            x += 260
        d.text((x, cy + 28), ">", font=font, fill=INK)
        x += 30
        new = Image.open(r["file"]).convert("RGBA")
        x = chip(new, x, cy + 12, False)
        chip(new, x, cy + 12, True)
    sheet.convert("RGB").save(path)


def main(pack, project):
    dest = os.path.join(project, "Imports", "UI", "PromptsKenney")
    rows = []
    for device, name, recipe, shape, actions, note in ICONS:
        canvas, box = normalise(build(pack, recipe), shape)
        folder = os.path.join(dest, device)
        os.makedirs(folder, exist_ok=True)
        out = os.path.join(folder, name + ".png")
        canvas.save(out)
        source = recipe if isinstance(recipe, str) else "%s: %s" % (recipe[0], ", ".join(
            os.path.basename(n) for n in recipe[1]) if len(recipe) > 1 else "keyboard_shift + keyboard_numpad_enter")
        rows.append({
            "device": device, "name": name, "file": out, "source": source, "shape": shape,
            "actions": actions, "note": note, "size": list(canvas.size),
            "aspect": round(canvas.width / float(canvas.height), 3),
            "drawing_box": list(box),
            "margins_lrtb": [box[0], canvas.width - box[2], box[1], H - box[3]],
        })
    manifest = [{k: v for k, v in r.items() if k != "file"} for r in rows]
    with open(os.path.join(dest, "manifest.json"), "w") as f:
        json.dump({"pack": "Kenney Input Prompts 1.5 (CC0)", "canvas_height": H, "margin": MARGIN, "rim": RIM,
                   "icons": manifest}, f, indent=1)
    review = os.path.join(project, "Saved", "PromptReview")
    os.makedirs(review, exist_ok=True)
    contact_sheet(rows, os.path.join(project, "Imports", "UI", "Prompts"),
                  os.path.join(review, "kenney_contact_sheet.png"),
                  os.path.join(project, "Imports", "UI", "LilitaOne-Regular.ttf"))
    for r in rows:
        print("%-12s %-18s %4dx%-4d aspect %.2f  margins %s" % (r["device"], r["name"], r["size"][0], r["size"][1],
                                                                r["aspect"], r["margins_lrtb"]))
    print(len(rows), "icons written to", dest)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    main(os.path.abspath(sys.argv[1]), os.path.abspath(os.path.join(here, "..")))
