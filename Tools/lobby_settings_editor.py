"""The editor half of Tools/lobby_settings.py, which see. MODE, FORCE and ONLY are put in front of it. Not run by itself.

Units are 1920 x 1080 design pixels. Sizes come from content and padding: a mode button is its icon plus padding, and the
settings beside the five of them share their height. WBP_Pill draws its shape 2 inside its own edge, so the paddings between
pills are 4 smaller than the gaps seen.
"""
_mine = MODE, FORCE, ONLY
exec(open("G:/Documents/Projects/BallMania/Tools/lobby_card_editor.py", encoding="utf-8").read().split("\nNAMES = (")[0])
MODE, FORCE, ONLY = _mine

DEF = B + "Minigames/Core/BP_MinigameDefinition"
SHORT.update({"CHOICE": R + "WBP_SettingsChoice", "TILE": R + "WBP_GameTile", "BPC": B + "Core/Engine/BP_PlayerController_Base"})
COL = "LinearColor Structure"
VARS.update({
    "WBP_SettingsChoice": [("Kind", I), ("Words", S), ("Px", F), ("Corner", F), ("Grow", F), ("Picture", ICONS)] + [(n, BO) for n in "bOn bView bFocused".split()]
                          + [(n, COL) for n in "Face Edge Ink".split()],
    "WBP_GameTile": [("Px", F), ("Corner", F), ("Round", F), ("Tex", ICONS)],
})
KNOBS.update({
    "WBP_SettingsChoice": {"Kind": (1, "0 a mode (icon, tick at the right), 1 a value, 2 PICK GAMES."), "Words": ("12", "What it says."),
                           "Px": (38.0, "Letter size in 1080p pixels."), "Corner": (0.0, "Corner radius. 0: fully round ends."),
                           "Grow": (1.04, "How much bigger while the focus is on it."), "Picture": (None, "A mode's icon.")},
    "WBP_GameTile": {"Px": (48.0, "Letter size of +10 or ?."), "Corner": (14.0, "Corner radius of the light blue tile, in 1080p pixels."),
                     "Round": (0.14, "The picture's corner radius as a share of its height.")},
})
MENU = LB + "WBP_HostMenu"
MENU_VARS = ([(n, I) for n in "Mode Length Cookies ReadyCheck PoolOn PoolAll Num LengthAt JarAt WaitAt V Shown Pics Want Row Turn".split()]
             + [(n, BO) for n in "bHost bView bLow bPad bDevHost bDevNoGame".split()]
             + [(n, S) for n in "HostName DevName GameWords PoolNames StateSig ShownSig NewSig ToldSig N1 N2 Rule Note".split()]
             + [(n, F) for n in "Wait Age PageWide Small NoteRoom FitWide".split()]
             + [("Game", DEF + " Object Reference"), ("Pool", "[]" + DEF + " Object Reference")])
CHOICES = ["Mode%d" % i for i in range(5)] + ["Length%d" % i for i in range(4)] + ["Jar%d" % i for i in range(5)] + ["Wait%d" % i for i in range(4)]
CLICKS = [(n, i) for i, n in enumerate(CHOICES)] + [("PickTall", 18), ("PickLow", 18), ("PickOne", 18)]
GONE = ["self.EditGames.OnClicked", "self.SetupDone.OnClicked"]             # the old menu's buttons


async def build_choice(bp):
    over = await _add(bp, unreal.Overlay, "Root", None, False)
    rim = await _add(bp, unreal.Image, "FocusRim", over)
    _slot(rim, padding=M(-8, -8, -8, -8), **HF, **VF)
    rim.set_visibility(unreal.SlateVisibility.COLLAPSED)
    body = await _pill(bp, "Body", over, WHITEC, M(18, 17.5, 18, 17.5))
    look(body)
    body.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_FILL)
    _slot(body, **HF, **VF)
    line = await _into_pill(bp, unreal.HorizontalBox, "Line", body)
    filler = await _add(bp, unreal.Spacer, "FillerLeft", line)
    _slot(filler, size=FILL)
    box = await _add(bp, unreal.Overlay, "IconBox", line)
    _slot(box, padding=M(2, 3.5, 20, 3.5), **VC)
    await circle(bp, "IconDisc", box, 84, WHITEC, **HC, **VC)
    sized(await picture(bp, "Icon", box, 62, B + "UI/Modes/T_Mode_Showdown", **HC, **VC), 62, 62)
    sized(await picture(bp, "TickLeft", line, 34, B + "UI/Style/T_UI_CheckGlyph", padding=M(0, 0, 12, 0), **VC), 34, 34)
    await words(bp, "Label", line, "12", 38, INKC, **VC)
    filler = await _add(bp, unreal.Spacer, "Filler", line)
    _slot(filler, size=FILL)
    sized(await picture(bp, "TickRight", line, 44, B + "UI/Style/T_UI_CheckGlyph", padding=M(20, 0, 8, 0), **VC), 44, 44)
    await hit(bp, "Btn", over)


async def hit(bp, name, over):
    """An unseen button over its overlay: takes the focus, the mouse and the press."""
    b = await _add(bp, unreal.Button, name, over)
    style = b.get_editor_property("widget_style")
    none = unreal.SlateBrush()
    none.set_editor_property("draw_as", unreal.SlateBrushDrawType.NO_DRAW_TYPE)
    for n in ("normal", "hovered", "pressed", "disabled"):
        style.set_editor_property(n, none)
    b.set_editor_property("widget_style", style)
    _slot(b, **HF, **VF)
    return b


async def build_tile(bp):
    over = await _add(bp, unreal.Overlay, "Root", None, False)
    plain = await _pill(bp, "Plain", over, SLATEBOX, M(4, 0, 4, 0))
    look(plain, 14.0)
    plain.set_editor_property("ContentVAlign", unreal.VerticalAlignment.V_ALIGN_CENTER)
    _slot(plain, padding=M(-2, -2, -2, -2), **HF, **VF)
    await _into_pill(bp, unreal.TextBlock, "Label", plain)
    _text((await widgets(bp))["Label"], "+10", 36, BLUEC, justify="Center")
    shot = await _add(bp, unreal.Image, "Shot", over)
    shot.set_brush_from_material(unreal.load_asset(R + "M_UI_PictureTile"))
    sized(shot, 16, 9)
    _slot(shot, **HF, **VF)


async def choice(bp, name, parent, text, kind=1, px=38.0, corner=0.0, grow=1.04, pad=None, icon=None, **slot):
    c = await _add(bp, cls(R + "WBP_SettingsChoice"), name, parent)
    for k, v in dict(Kind=kind, Words=text, Px=px, Corner=corner, Grow=grow).items():
        c.set_editor_property(k, v)
    if icon:
        c.set_editor_property("Picture", unreal.load_asset(B + "UI/Modes/T_Mode_" + icon))
    _slot(c, **slot)
    return c


def share(n):
    return unreal.SlateChildSize(n, unreal.SlateSizeRule.FILL)


async def panel(bp, name, parent, padding, last=False):
    """One grey row of the settings, with a horizontal box in it."""
    p = await _pill(bp, name, parent, col("F0F0F8"), padding)
    look(p, 22.0)
    p.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_FILL)
    p.set_editor_property("ContentVAlign", unreal.VerticalAlignment.V_ALIGN_FILL if last else unreal.VerticalAlignment.V_ALIGN_CENTER)
    _slot(p, padding=M(0, 10, 0, 0), size=FILL if last else unreal.SlateChildSize(1.0, unreal.SlateSizeRule.AUTOMATIC), **HF)
    return p, await _into_pill(bp, unreal.HorizontalBox, name + "Line", p, False)


async def label(bp, name, line, text, two=None):
    """A row's name. The ruler keeps the values of all rows in line."""
    box = await _add(bp, unreal.VerticalBox, name + "Box", line, False)
    _slot(box, padding=M(0, 0, 20, 0), **VC)
    ruler = await _add(bp, unreal.Spacer, name + "Ruler", box, False)
    ruler.set_size(unreal.Vector2D(290, 0))
    await words(bp, name, box, text, 40, INKC)
    if two:
        await words(bp, name + "2", box, two, 40, INKC, padding=M(0, -6, 0, 0))
    return box


async def build_menu(bp, root):
    dim = await _add(bp, unreal.Image, "Dim", root)
    dim.set_color_and_opacity(col("1E1446", .2))
    dim.set_visibility(unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    s = dim.get_editor_property("slot")
    s.set_editor_property("layout_data", unreal.AnchorData(offsets=M(0, 0, 0, 0), anchors=unreal.Anchors(unreal.Vector2D(0, 0), unreal.Vector2D(1, 1)), alignment=unreal.Vector2D(0, 0)))
    page = await _add(bp, unreal.CanvasPanel, "Setup", root)
    c = unreal.Vector2D(.5, .5)
    page.get_editor_property("slot").set_editor_property("layout_data", unreal.AnchorData(offsets=M(-960, -540, 1920, 1080), anchors=unreal.Anchors(c, c), alignment=unreal.Vector2D(0, 0)))
    t = await words(bp, "SetupTitle", page, "GAME SETTINGS", 112, PINKC)
    sticker(t, 112)
    _anchor(t, 0, 0, 0, 0)
    t.get_editor_property("slot").set_position(unreal.Vector2D(39, 6))
    _angle(t, -2)
    # what the host should know, and how many are here
    top = await _add(bp, unreal.HorizontalBox, "TopLine", page, False)
    _anchor(top, 1, 0, 1, 0)
    top.get_editor_property("slot").set_position(unreal.Vector2D(-38, 78))
    for pill, text, words_, px, pad, left in (("NotePill", "NoteText", "A change asks everyone to ready up again", 32, M(32, 15, 32, 15), 0), ("CountPill", "CountText", "4 PLAYERS", 38, M(34, 15, 34, 15), 12)):
        p = await _pill(bp, pill, top, CARDC, pad)
        look(p, drop=5.0, shadow=col("2B1A4D", .2))
        p.set_editor_property("ContentVAlign", unreal.VerticalAlignment.V_ALIGN_CENTER)
        _slot(p, padding=M(left, 0, 0, 0), **VF)
        w = await _into_pill(bp, unreal.TextBlock, text, p)
        _text(w, words_, px * .75, INKC, justify="Center")
    # the card
    stack = await _add(bp, unreal.Overlay, "SetupCard", page, False)
    stack.get_editor_property("slot").set_editor_property("layout_data", unreal.AnchorData(offsets=M(38, 176, 38, 0), anchors=unreal.Anchors(unreal.Vector2D(0, 0), unreal.Vector2D(1, 0)), alignment=unreal.Vector2D(0, 0)))
    stack.get_editor_property("slot").set_editor_property("auto_size", True)
    await shadows(bp, stack, 34)
    card = await _pill(bp, "SetupPaper", stack, CARDC, M(24, 24, 24, 24))
    look(card, 34.0, drop=10.0, shadow=col("2B1A4D", .18))
    card.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_FILL)
    _slot(card, **HF, **VF)
    halves = await _into_pill(bp, unreal.HorizontalBox, "SetupHalves", card, False)
    modes = await _add(bp, unreal.VerticalBox, "ModeList", halves, False)
    _slot(modes, size=share(596))
    for i, (n, icon) in enumerate((("ONE GAME", "Single"), ("SHOWDOWN", "Showdown"), ("FIRST TO COOKIES", "Cookies"), ("BOARD RACE", "Race"), ("COOKIE GRAB", "Jars"))):
        await choice(bp, "Mode%d" % i, modes, n, 0, 44.0, 22.0, 1.02, icon=icon, padding=M(0, 10 if i else 0, 0, 0), **HF)
    side = await _add(bp, unreal.VerticalBox, "Settings", halves, False)
    _slot(side, size=share(1200), padding=M(24, 0, 0, 0), **VF)
    about = await _add(bp, unreal.HorizontalBox, "About", side, False)
    _slot(about, padding=M(10, 10.5, 10, 10.5), **HF)
    rule = await _add(bp, unreal.VerticalBox, "RuleBox", about, False)
    _slot(rule, size=FILL, **VC)
    await words(bp, "RuleTitle", rule, "SHOWDOWN", 52, PINKC)
    await words(bp, "RuleSummary", rule, "Most cookies after 5 games wins", 36, SLATEC, padding=M(0, 4, 0, 0))
    board = await _add(bp, unreal.VerticalBox, "BoardBox", about)
    _slot(board, padding=M(20, 0, 0, 0), **VC)
    await words(bp, "BoardWord", board, "BOARD", 26, SLATEC, "Right", **HR)
    await words(bp, "BoardName", board, "The Crater", 36, INKC, "Right", padding=M(0, 3, 0, 0), **HR)
    for row, title, one, two, first, labels in (("LengthRow", "LengthTitle", "COOKIES", "TO WIN", "Length", ("5", "10", "25", "NO LIMIT")), ("JarRow", "JarTitle", "COOKIES", "TO WIN", "Jar", ("2", "3", "4", "5", "NO LIMIT")),
                                                ("WaitRow", "WaitTitle", "READY CHECK", None, "Wait", ("OFF", "10 SEC", "15 SEC", "30 SEC"))):
        p, line = await panel(bp, row, side, M(30, 20, 22, 20))
        await label(bp, title, line, one, two)
        for i, n in enumerate(labels):
            await choice(bp, first + str(i), line, n, size=share({"Length": 1.75, "Jar": 2.2}[first] if n == "NO LIMIT" else 1.0), padding=M((16 if first == "Jar" else 18) if i else 0, 3, 0, 3), **VC)
    # the minigames
    p, line = await panel(bp, "PoolRow", side, M(30, 12, 24, 12), True)
    left = await _add(bp, unreal.VerticalBox, "PoolLeft", line, False)
    _slot(left, padding=M(0, 0, 20, 0), **VF)
    ruler = await _add(bp, unreal.Spacer, "PoolRuler", left, False)
    ruler.set_size(unreal.Vector2D(290, 0))
    await words(bp, "PoolTitle", left, "MINIGAMES", 40, INKC)
    await words(bp, "PoolValue", left, "19 OF 19", 44, BLUEC, padding=M(0, 0, 0, 0))
    gap = await _add(bp, unreal.Spacer, "PoolGap", left, False)
    _slot(gap, size=FILL)
    await choice(bp, "PickTall", left, "PICK GAMES", 2, padding=M(0, 0, 0, 6), **HL)
    await choice(bp, "PickLow", line, "PICK GAMES", 2, padding=M(0, 0, 20, 0), **VC)
    pics = await _add(bp, unreal.VerticalBox, "PoolPics", line, False)
    _slot(pics, size=FILL, padding=M(2, 7, 0, 7), **VF)
    for n in (1, 2):
        tiles = await _add(bp, unreal.HorizontalBox, "PoolLine%d" % n, pics)
        _slot(tiles, size=FILL, padding=M(0, 0 if n == 1 else 12, 0, 0), **HF, **VF)
        for i in range(5):
            t = await _add(bp, cls(R + "WBP_GameTile"), "Tile_%d%d" % (n, i), tiles, False)
            _slot(t, size=FILL, padding=M(12 if i else 0, 0, 0, 0), **HF, **VF)
    # ONE GAME
    p, line = await panel(bp, "OneRow", side, M(30, 24, 24, 24), True)
    left = await _add(bp, unreal.VerticalBox, "OneLeft", line, False)
    _slot(left, size=FILL, padding=M(0, 0, 22, 0), **VF)
    await words(bp, "OneWord", left, "GAME", 32, SLATEC)
    for n, text, px, ink, up in (("OneName", "ZOMBIE TAG", 56, INKC, 2), ("OneTag", "Don't get infected", 36, SLATEC, 4)):
        (await words(bp, n, left, text, px, ink, padding=M(0, up, 0, 0), **HF)).set_auto_wrap_text(True)
    gap = await _add(bp, unreal.Spacer, "OneGap", left, False)
    _slot(gap, size=FILL)
    await choice(bp, "PickOne", left, "PICK A GAME", 2, **HL)
    shape = await _add(bp, unreal.Overlay, "OneShape", line, False)
    _slot(shape, **VF)
    ruler = await _add(bp, unreal.Spacer, "OneRuler", shape, False)
    ruler.set_size(unreal.Vector2D(622, 0))
    t = await _add(bp, cls(R + "WBP_GameTile"), "OneTile", shape)
    for k, v in dict(Px=200.0, Corner=18.0, Round=18 / 350).items():
        t.set_editor_property(k, v)
    _slot(t, **HF, **VF)
    # the strip, as the lobby's (WBP_LobbyStrip)
    foot = await _add(bp, unreal.Overlay, "Foot", page, False)
    _anchor(foot, .5, 1, .5, 1)
    foot.get_editor_property("slot").set_position(unreal.Vector2D(0, -38))
    await shadows(bp, foot, 52, "FootSoft")
    pill = await _pill(bp, "FootPaper", foot, CARDC, M(15, 15, 15, 22))
    look(pill, drop=6.0, shadow=col("2B1A4D", .2))
    _slot(pill, **HF, **VF)
    line = await _into_pill(bp, unreal.HorizontalBox, "FootLine", pill, False)
    for n, text, left in (("MoveLine", "{move} MOVE", 27), ("SelectLine", "{select} SELECT", 0)):
        k = await _add(bp, cls(B + "UI/WBP_PromptLine"), n, line)
        prompt(k, text, 36, INKC, 47)
        _slot(k, padding=M(left, 6, 38, 0), **VC)
    done = await _add(bp, unreal.Overlay, "DoneBox", line, False)
    rim = await _add(bp, unreal.Image, "DoneRim", done)
    rim.set_brush(await pill_layer(col("FFC800"), 0.0))
    b = rim.get_editor_property("brush")
    o = b.get_editor_property("outline_settings")
    o.set_editor_property("rounding_type", unreal.SlateBrushRoundingType.HALF_HEIGHT_RADIUS)
    b.set_editor_property("outline_settings", o)
    rim.set_brush(b)
    rim.set_visibility(unreal.SlateVisibility.COLLAPSED)
    _slot(rim, padding=M(-8, -8, -8, -8), **HF, **VF)
    body = await _add(bp, cls(R + "WBP_StripButton"), "DoneBody", done)
    body.set_visibility(unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    await hit(bp, "DoneBtn", done)


def make_tile_material():
    """M_UI_PictureTile: a 16:9 picture that fills a box of any shape, cut at its sides or its top and bottom, all corners round.
    The box's shape is read from the screen, so no size has to be told."""
    path = R + "M_UI_PictureTile"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return "M_UI_PictureTile is there"
    lib = unreal.MaterialEditingLibrary
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_UI_PictureTile", R[:-1], unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_UI)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    uv = lib.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    par = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, 150)
    par.set_editor_property("parameter_name", "Round")
    par.set_editor_property("default_value", .14)
    size = "float2 one = float2(length(float2(ddx(UV.x), ddy(UV.x))), length(float2(ddx(UV.y), ddy(UV.y)))); one = max(one, 1e-5); float shape = one.y / one.x; "

    def custom(code, kind, y):
        node = lib.create_material_expression(mat, unreal.MaterialExpressionCustom, -600, y)
        pins = []
        for n in ("UV", "Round"):
            p = unreal.CustomInput()
            p.set_editor_property("input_name", n)
            pins.append(p)
        node.set_editor_property("inputs", pins)
        node.set_editor_property("code", size + code)
        node.set_editor_property("output_type", kind)
        assert lib.connect_material_expressions(uv, "", node, "UV")
        assert lib.connect_material_expressions(par, "", node, "Round")
        return node
    fit = custom("float k = shape * 9 / 16; return (UV - .5) * float2(min(1, k), min(1, 1 / k)) + .5;", unreal.CustomMaterialOutputType.CMOT_FLOAT2, 0)
    # in units of the box's height, smoothed over one screen pixel
    cut = custom("float2 q = abs(UV - .5) * float2(shape, 1) - float2(shape, 1) * .5 + Round; float d = length(max(q, 0)) + min(max(q.x, q.y), 0) - Round;"
                 " return saturate(-d / one.y);", unreal.CustomMaterialOutputType.CMOT_FLOAT1, 300)
    tex = lib.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -300, 0)
    tex.set_editor_property("parameter_name", "Tex")
    tex.set_editor_property("texture", unreal.load_asset(B + "UI/Modes/T_Mode_Single"))
    assert lib.connect_material_expressions(fit, "", tex, "UVs")
    assert lib.connect_material_property(tex, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    assert lib.connect_material_property(cut, "", unreal.MaterialProperty.MP_OPACITY)
    lib.recompile_material(mat)
    return "M_UI_PictureTile", unreal.EditorAssetLibrary.save_asset(path, False)


async def add_vars(path, variables, replicate=False):
    ref = {"refPath": path + "." + path.split("/")[-1]}
    have = {v["name"] for v in await call_tool(BT + ".ListVariables", blueprint=ref)}
    for var, typ, *tip in variables:
        typ = short(typ + " ").strip() if "@" in typ else typ
        if var not in have:
            opts = {"containerType": "Array"} if typ.startswith("[]") else {}
            await call_tool(BT + ".AddVariable", blueprint=ref, variableName=var, typeName=typ.replace("[]", ""), options=opts)
        if replicate:
            await call_tool(BT + ".SetVariableReplication", blueprint=ref, variableName=var, replication="Replicated")
        if tip:
            await call_tool(BT + ".SetVariableTooltip", blueprint=ref, variableName=var, tooltip=tip[0])
    return [v[0] for v in variables if v[0] not in have]


async def state():
    path = R + "BP_Lobby_GS"
    new = await add_vars(path, [("ReadyCheck", I, "Seconds of the ready check before each minigame, 0 for off"), ("PoolOn", I, "How many minigames are switched on"),
                                ("PoolAll", I, "How many there are"), ("Pool", "[]" + DEF + " Object Reference", "The first ten that are on, for their pictures")], True)
    await comp(unreal.load_asset(path))
    return "BP_Lobby_GS", "new: %s" % new, "saved" if unreal.EditorAssetLibrary.save_asset(path, False) else "NOT SAVED"


HEAD = r"\((event|fn) `([^`]+)`"


def entries(text):
    """{name: entry} of a graph's text, in order."""
    out = {}
    for e in re.split(r"\n(?=\((?:event|fn) `)", text.strip()):
        m = re.match(HEAD, e)
        if m:
            out[m.group(2)] = e.rstrip()
    return out


async def read(path):
    return (await call_tool(DSL + ".Read", assetPath=path + "." + path.split("/")[-1]))["dsl"]


notes = lambda t: len(re.findall(r"(?m)^\s*;", t))


async def write_whole(path, text, old):
    """Writes the whole graph, so that no comment of another event is lost, and saves."""
    r = await call_tool(DSL + ".Write", assetPath=path, dsl=text)
    c = await comp(unreal.load_asset(path))
    new = await read(path)
    lost = [n for n in entries(old) if n not in entries(new)]
    ok = unreal.EditorAssetLibrary.save_asset(path, False)
    return [w for w in r["warnings"] if "is not in the written text" not in w], str(c)[:900], "comments %d -> %d" % (notes(old), notes(new)), "gone: %s" % lost, "saved" if ok else "NOT SAVED"


async def edits():
    g = {}
    exec(open(SRC + "settings_edits.py", encoding="utf-8").read(), g)
    out = []
    for name in ("BP_Lobby_GM", "BP_Lobby_PC"):
        path, e = LB + name, g[name]
        old = text = await read(path)
        for a, b in e["pairs"]:
            a, b = short(a), short(b)
            if text.count(a) == 1:
                text = text.replace(a, b)
            elif not (b in text and a not in text):
                raise RuntimeError("%s: %d times: %s" % (name, text.count(a), a[:300]))
        have, mine = entries(text), entries(short(e["extra"]))
        have.update(mine)
        await add_vars(path, e["variables"])
        out.append((name,) + await write_whole(path, "\n\n".join(have.values()) + "\n", old))
    path = R + "WBP_PartyCard"
    cdo = unreal.get_default_object(unreal.load_asset(path).generated_class())
    if not cdo.get_editor_property("bGuestSettings"):
        cdo.set_editor_property("bGuestSettings", True)
        out.append(("WBP_PartyCard: bGuestSettings on", "saved" if unreal.EditorAssetLibrary.save_asset(path, False) else "NOT SAVED"))
    return out


def menu_text():
    clicks = "\n\n".join("(event `self.%s.OnClicked`\n  (`self.Press` %d))" % c for c in CLICKS)
    text = open(SRC + "WBP_HostMenu.bp", encoding="utf-8").read()
    assert "@CLICKS" in text
    text = text.replace("@CLICKS", clicks)
    text = text.replace("@COMMON", open("G:/Documents/Projects/BallMania/Tools/results/common.bp", encoding="utf-8").read())
    text = re.sub(r"C#([0-9A-F]{6})", lambda m: "(make `LinearColor` %s)" % " ".join("%g" % x if "." in "%g" % x else "%.1f" % x for x in hexcol(m.group(1))), text)
    return entries(short(text))


async def step_menu():
    bp = unreal.load_asset(MENU)
    ref = {"refPath": MENU + ".WBP_HostMenu"}
    old = await read(MENU)
    have, mine = entries(old), menu_text()
    last = stamp("WBP_HostMenu")
    if last and not FORCE:
        was = entries(last)
        hand = [n for n in mine if n in have and n in was and have[n] != was[n]]
        if hand:
            raise RuntimeError("WBP_HostMenu: changed in the editor since this script last wrote it: %s. Put the change into Tools/lobby/WBP_HostMenu.bp, then run again with --force." % hand)
    await add_vars(MENU, MENU_VARS)
    if "Announce" not in have["PickGame"]:       # a pick in the catalogue is told at once, also when the whole menu is closed from there
        a = "  (`self.DrawShelf`)\n  (`self.NavFocus` SlotIndex)"
        assert have["PickGame"].count(a) == 1, have["PickGame"][-600:]
        have["PickGame"] = have["PickGame"].replace(a, "  (`self.Announce`)\n" + a)
    parts = await widgets(bp)
    if MODE == "rebuild" or "SetupPaper" not in parts:
        # clicks are bound to a widget's class: they go first and are written anew
        bound = [n for n in have if n in GONE or n in [c + ".OnClicked" for c in ["self." + x[0] for x in CLICKS] + ["self.DoneBtn"]]]
        if bound:
            await call_tool(DSL + ".Write", assetPath=MENU, dsl="\n\n".join("(event `%s` :!delete)" % n for n in bound) + "\n")
        for top in ("Setup", "Dim"):
            if top in parts:
                await strip_out(bp, top)
        unreal.SystemLibrary.collect_garbage()
        await build_menu(bp, (await widgets(bp))["Root"])
        try:
            await comp(bp)
        except Exception:                       # nodes that have lost their widgets; written anew below
            pass
    for n in GONE:
        have.pop(n, None)
    have.update(mine)
    for n, e in mine.items():
        if e.startswith("(fn ") and not unreal.find_object(None, ref["refPath"] + ":" + n):
            await call_tool(BT + ".AddFunctionGraph", blueprint=ref, graphName=n)
    out = await write_whole(MENU, "\n\n".join(have.values()) + "\n", old)
    cdo = unreal.get_default_object(bp.generated_class())
    if cdo.get_editor_property("PageWide") < 1:
        cdo.set_editor_property("PageWide", 1920.0)
        out += (unreal.EditorAssetLibrary.save_asset(MENU, False),)
    spare = [v["name"] for v in await call_tool(BT + ".ListVariables", blueprint=ref) if v["name"] in ("PageMax", "WantWide")]      # an earlier version's
    for v in spare:
        await call_tool(BT + ".RemoveVariable", blueprint=ref, variableName=v)
    if spare:
        out += (str(await comp(bp))[:300], unreal.EditorAssetLibrary.save_asset(MENU, False))
    stamp("WBP_HostMenu", await read(MENU))
    return ("WBP_HostMenu",) + out


async def strip_out(bp, top):
    """Removes a widget and everything in it, children first."""
    info = (await call_tool(WSUB + "GetWidgets", widgetBlueprint=bp))["widgets"]
    names, inside = [w["widgetName"] for w in info], {top}
    for w in info:
        p = w["parent"]
        while p:
            n = p["refPath"].split(".")[-1].split(":")[-1]
            if n == top:
                inside.add(w["widgetName"])
                break
            p = next((x["parent"] for x in info if x["widgetName"] == n), None)
    for w in reversed(info):
        if w["widgetName"] in inside and unreal.find_object(None, w["widget"]["refPath"]):
            await call_tool(WSUB + "RemoveWidget", widgetBlueprint=bp, widget=w["widget"])


async def step(n):
    if n == "menu":
        return await step_menu()
    name = {"choice": "WBP_SettingsChoice", "tile": "WBP_GameTile"}[n]
    fresh = not unreal.EditorAssetLibrary.does_asset_exist(R + name)
    bp = await make(name)
    if n == "choice":
        ref = {"refPath": R + name + "." + name}
        if "OnClicked" not in str(await call_tool(BT + ".ListEventDispatchers", blueprint=ref)):
            await call_tool(BT + ".AddEventDispatcher", blueprint=ref, name="OnClicked")
    if fresh or not await widgets(bp) or MODE == "rebuild":
        await empty_out(bp)
        await {"choice": build_choice, "tile": build_tile}[n](bp)
        try:
            await comp(bp)
        except Exception:
            pass
    out = await finish(bp, name)
    if n == "choice":
        cdo = unreal.get_default_object(bp.generated_class())
        if not cdo.get_editor_property("is_focusable"):
            cdo.set_editor_property("is_focusable", True)
            out += (unreal.EditorAssetLibrary.save_asset(R + name, False),)
    return out


if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Stop Play In Editor first")
OUT = []
try:
    if MODE == "state":
        OUT.append(await state())
        OUT.append(make_tile_material())
    elif MODE == "edits":
        OUT = await edits()
    else:
        for n in ONLY or ("choice", "tile", "menu"):
            OUT.append(await step(n))
except Exception as e:
    OUT.append(("FAILED", str(e)[:1800], traceback.format_exc()[-900:]))
OUT
