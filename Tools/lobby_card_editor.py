"""The editor half of Tools/lobby_card.py, which see. MODE, FORCE and ONLY are put in front of it. Not run by itself.

Units are 1920 x 1080 design pixels. Sizes come from content and padding: a row is as high as its portrait, the card as its rows.
"""
_mine = MODE, FORCE, ONLY
# the results card's helpers (make, finish, words, picture, look, shadows, sticker, widgets ...), without its run at the end
exec(open("G:/Documents/Projects/BallMania/Tools/results_card_editor.py", encoding="utf-8").read().split("\nNAMES = (")[0])
MODE, FORCE, ONLY = _mine

LB = B + "Lobby/"
RES = R                      # the results card's folder
R = LB + "UI/"               # make() and finish() work in this one
SRC = "G:/Documents/Projects/BallMania/Tools/lobby/"
KEYS = B + "UI/Prompts/"
SHORT.update({"TAG": RES + "WBP_SideTag", "LGS": R + "BP_Lobby_GS", "LGM": LB + "BP_Lobby_GM", "LPC": LB + "BP_Lobby_PC", "STATION": LB + "BP_LobbyStation",
              "MARK": R + "WBP_ReadyMark", "LTAG": R + "WBP_LobbyTag", "PROW": R + "WBP_PartyRow", "PCARD": R + "WBP_PartyCard", "SBTN": R + "WBP_StripButton",
              "STRIP": R + "WBP_LobbyStrip", "LOBBY": LB + "WBP_Lobby", "READY": LB + "WBP_Ready", "GI": B + "Minigames/Core/BP_BallMania_GI"})
ICONS = "Texture2D Object Reference"
VARS = {
    "WBP_ReadyMark": [("Sig", S), ("NewSig", S)],
    "WBP_LobbyTag": [("bFar", BO)],
    "WBP_PartyRow": PORTRAIT + [(n, S) for n in "Who Sig NewSig".split()] + [(n, I) for n in "Ball Num".split()] + [(n, BO) for n in "bYou bHost bReady".split()]
                    + [(n, F) for n in "EaseSpeed Room High WantHigh Ring NamePx NameWide NameRoom TagsWide".split()],
    "WBP_PartyCard": [("Seats", I), ("bGuestSettings", BO), ("EaseSpeed", F), ("CodeHiddenPad", F), ("CodeShownPad", F), ("Inner", F), ("Icons", "[]" + ICONS)]
                     + [(n, I) for n in "Mode Length Cookies HostSeat MinPlayers Num NumReady Missing Others Free I".split()]
                     + [(n, BO) for n in "bDev bSteam bShowCode bHasCode bCodeOpen bMeReady bMeHost bDone bPicture".split()]
                     + [(n, S) for n in "GameName Line1 Line2 Map Num1 Name Code CodeA CodeB Headline WaitA WaitYou WaitB NewSig GameSig CodeSig StorySig".split()]
                     + [(n, F) for n in "Wait KeysWide TextRoom FitWide FitPx Gap CodePx CodeText CodeHigh CodePad WantCode".split()]
                     + [("Game", B + "Minigames/Core/BP_MinigameDefinition Object Reference"), ("Picture", ICONS)]
                     + [(n, "[]" + S) for n in "Names Late Words".split()] + [("Balls", "[]" + I)] + [(n, "[]" + BO) for n in "Ready Mine Hosts".split()],
    "WBP_StripButton": [("Sig", S), ("NewSig", S)],
    "WBP_LobbyStrip": [],
    "WBP_Lobby": [("Pad", I)],
}
KNOBS = {
    "WBP_PartyRow": {"EaseSpeed": (14.0, "How fast a row goes over to its new height when somebody joins or leaves.")},
    "WBP_PartyCard": {"Seats": (12, "How many players fit into the lobby."),
                      "bGuestSettings": (True, "On: guests get the GAME SETTINGS key hint and pad button too, for their read-only view."),
                      "EaseSpeed": (14.0, "How fast the code box opens and closes."),
                      "CodeHiddenPad": (12.5, "Space above and below HIDDEN."),
                      "CodeShownPad": (5.0, "Space above and below the four words."),
                      "Inner": (504.0, "The card's width inside its padding, in 1080p pixels.")},
}
SLATEBOX, HIDBOX, QUIET = col("DFE8FB"), col("E6EAF6"), col("D9DBEA")


def source(name):
    """Tools/lobby/<name>.bp with its shorthands written out, as in the results card; @SIZE[9 numbers] is the value for 4, 5 .. 12 players."""
    text = open(SRC + name + ".bp", encoding="utf-8").read()
    shared = "G:/Documents/Projects/BallMania/Tools/results/"
    for part in ("COMMON", "PORTRAIT"):
        text = text.replace("@" + part, open(shared + part.lower() + ".bp", encoding="utf-8").read())
    fl = lambda n: n if "." in n else n + ".0"
    text = re.sub(r"@SIZE\[([^\]]+)\]", lambda m: "(`|GetArrayItem` (`|MakeArray` %s) (- (`self.Num`) 4))" % " ".join(fl(n) for n in m.group(1).split()), text)
    text = re.sub(r"C#([0-9A-F]{6})", lambda m: "(make `LinearColor` %s)" % " ".join("%g" % x if "." in "%g" % x else "%.1f" % x for x in hexcol(m.group(1))), text)
    for k in sorted(SHORT, key=len, reverse=True):
        text = re.sub("@" + k + r"(?=[.` ])", SHORT[k], text)
    return text


async def disc(img, colour, inset=0.5):
    img.set_brush(await pill_layer(WHITEC, 0.0))
    b = img.get_editor_property("brush")
    o = b.get_editor_property("outline_settings")
    o.set_editor_property("rounding_type", unreal.SlateBrushRoundingType.HALF_HEIGHT_RADIUS)
    o.set_editor_property("width", inset)
    o.set_editor_property("color", unreal.SlateColor(unreal.LinearColor(1, 1, 1, 0)))
    b.set_editor_property("outline_settings", o)
    img.set_brush(b)
    img.set_color_and_opacity(colour)


def sized(img, wide, high):
    """An image's own size. In the brush: the editor does not keep SetDesiredSizeOverride."""
    b = img.get_editor_property("brush")
    b.set_editor_property("image_size", unreal.DeprecateSlateVector2D(wide, high))
    img.set_brush(b)


async def circle(bp, name, parent, size, colour, **slot):
    img = await picture(bp, name, parent, size, **slot)
    await disc(img, colour)
    sized(img, size, size)
    return img


async def build_mark(bp):
    over = await _add(bp, unreal.Overlay, "Root", None, False)
    await circle(bp, "Rim", over, 52, WHITEC, **HC, **VC)
    await circle(bp, "Disc", over, 46, GREENC, **HC, **VC)
    sized(await picture(bp, "Check", over, 28.5, B + "UI/Style/T_UI_CheckGlyph", **HC, **VC), 28.5, 28.5)
    dots = await _add(bp, unreal.HorizontalBox, "Dots", over)
    _slot(dots, **HC, **VC)
    for i in range(3):
        await circle(bp, "Dot%d" % i, dots, 8, SLATEC, **VC)


async def build_tag(bp):
    line = await _add(bp, unreal.HorizontalBox, "Line", None, False)
    m = await _add(bp, cls(R + "WBP_ReadyMark"), "Mark", line)
    _slot(m, **VC)
    # the name as WBP_NameTag draws it
    t = await words(bp, "NameText", line, "MIA", 27, WHITEC, padding=M(8, 0, 0, 0), **VC)
    t.set_editor_property("font", _font(20, 3, INKC))


async def build_row(bp):
    card = await _pill(bp, "Card", None, col("F0F0F8"), M(9, 0, 13, 0))
    look(card, 22.0, rim_width=5.0)
    card.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_FILL)
    line = await _into_pill(bp, unreal.HorizontalBox, "Line", card)
    # Fill, not Center: the graph moves it with uneven padding, and a centred slot counts that twice
    await picture(bp, "Portrait", line, 72, **VF)
    await words(bp, "NameText", line, "SAM", 38, INKC, padding=M(7, 0, 0, 0), **VC)
    tags = await _add(bp, unreal.HorizontalBox, "Tags", line)
    _slot(tags, size=FILL, **VC)
    for n in ("YouTag", "HostTag"):
        t = await _add(bp, cls(RES + "WBP_SideTag"), n, tags)
        _slot(t, padding=M(12, 0, 0, 0), **VC)
    m = await _add(bp, cls(R + "WBP_ReadyMark"), "Mark", line)
    _slot(m, padding=M(7, 0, 0, 0), **VC)
    return dict(SeenBall=-1, Num=4, Room=504.0)


def prompt(line, text, px, ink, icon):
    """A WBP_PromptLine with letters of px pixels and key icons of icon pixels."""
    size = max(1, round(px * .75))
    for k, v in dict(Line=text, FontSize=size, Ink=ink, IconScale=icon / size, OutlineSize=0, ShadowY=0.0).items():
        line.set_editor_property(k, v)


async def build_card(bp):
    over = await _add(bp, unreal.Overlay, "Root", None, False)
    await shadows(bp, over, 34)
    card = await _pill(bp, "Paper", over, CARDC, M(20, 20, 20, 20))
    look(card, 34.0, drop=10.0, shadow=col("2B1A4D", .18))
    card.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_FILL)
    _slot(card, **HF, **VF)
    column = await _into_pill(bp, unreal.VerticalBox, "Column", card, False)
    ruler = await _add(bp, unreal.Spacer, "Ruler", column)
    ruler.set_size(unreal.Vector2D(504, 0))
    # the game: picture or icon, name, one or two facts, GAME SETTINGS
    head = await _pill(bp, "GameBlock", column, BLUEC, M(0, 0, 14, 0))
    look(head, 22.0)
    head.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_FILL)
    line = await _into_pill(bp, unreal.HorizontalBox, "GameRow", head, False)
    # 6 inside the pill, which draws its own body 2 inside its box: 4 of blue all round, the corners on the same centre as the pill's (20 - 4)
    pic = await picture(bp, "GamePic", line, 108, padding=M(6, 6, 14, 6), **VC)
    pic.set_brush_from_material(unreal.load_asset(R + "M_UI_CoverPicture"))
    sized(pic, 132, 108)
    box = await _add(bp, unreal.Overlay, "IconBox", line)
    _slot(box, padding=M(12, 20, 14, 20), **VC)
    await circle(bp, "IconDisc", box, 80, WHITEC, **HC, **VC)
    sized(await picture(bp, "ModeIcon", box, 59, B + "UI/Modes/T_Mode_Showdown", **HC, **VC), 59, 59)
    text = await _add(bp, unreal.VerticalBox, "GameText", line, False)
    _slot(text, size=FILL, **VC)
    await words(bp, "GameTitle", text, "SHOWDOWN", 41, WHITEC, **HL)
    await words(bp, "FactA", text, "5 GAMES", 26, WHITEC, padding=M(0, 0, 0, 0), **HL)
    await words(bp, "FactB", text, "", 26, WHITEC, padding=M(0, 1, 0, 0), **HL)
    keys = await _add(bp, unreal.VerticalBox, "KeyStack", line)
    _slot(keys, padding=M(14, 0, 0, 0), **VC)
    k = await _add(bp, cls(B + "UI/WBP_PromptLine"), "SetupKey", keys)
    prompt(k, "{setup}", 23, WHITEC, 42)
    _slot(k, padding=M(0, 0, 0, 3), **HC)
    await words(bp, "KeyWord1", keys, "GAME", 23, WHITEC, "Center", **HC)
    await words(bp, "KeyWord2", keys, "SETTINGS", 23, WHITEC, "Center", padding=M(0, -4, 0, 0), **HC)
    # the join code
    head = await _add(bp, unreal.HorizontalBox, "CodeHead", column)
    _slot(head, padding=M(6, 12, 6, 8), **HF)
    await words(bp, "CodeWord", head, "JOIN CODE", 26, SLATEC, size=FILL, **VC)
    for n, t in (("ShowLine", "{code} SHOW"), ("InviteLine", "{invite} INVITE")):
        k = await _add(bp, cls(B + "UI/WBP_PromptLine"), n, head)
        prompt(k, t, 27, INKC, 40)
        _slot(k, padding=M(18, 0, 0, 0), **VC)
    box = await _pill(bp, "CodeBox", column, HIDBOX, M(8, 12, 8, 12))
    look(box, 18.0)
    lines = await _into_pill(bp, unreal.VerticalBox, "CodeLines", box, False)
    await words(bp, "CodeTextA", lines, "HIDDEN", 36, SLATEC, "Center", **HC)
    await words(bp, "CodeTextB", lines, "", 34, INKC, "Center", **HC)
    # who is ready
    story = await _add(bp, unreal.HorizontalBox, "StoryLine", column, False)
    _slot(story, padding=M(6, 11, 6, 0), **HF)
    await words(bp, "Story", story, "2 OF 4 READY", 44, PINKC, size=FILL, **VB)
    await words(bp, "FullText", story, "LOBBY FULL", 26, SLATEC, "Right", padding=M(0, 0, 0, 5), **VB)
    fit = await scaler(bp, "WhoFit", column, padding=M(6, -1, 6, 8), **HL)
    who = await _add(bp, unreal.HorizontalBox, "WhoLine", fit, False)
    await words(bp, "WhoA", who, "Waiting for ", 30, INKC, **VC)
    await words(bp, "WhoYou", who, "YOU", 30, PINKC, **VC)
    await words(bp, "WhoB", who, " and PRIYA", 30, INKC, **VC)
    rows = await _add(bp, unreal.VerticalBox, "Rows", column)
    for i in range(12):
        r = await _add(bp, cls(R + "WBP_PartyRow"), "Row%d" % i, rows, False)
        _slot(r, padding=M(0, 0, 0, 8), **HF)
    free = await _pill(bp, "FreeRow", column, CARDC, M(14, 8, 14, 8))
    look(free, 17.0, rim=QUIET, rim_width=4.0)
    free.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_LEFT)
    line = await _into_pill(bp, unreal.HorizontalBox, "FreeLine", free, False)
    plus = await _add(bp, unreal.Overlay, "Plus", line, False)
    _slot(plus, padding=M(0, 0, 12, 0), **VC)
    await circle(bp, "PlusDisc", plus, 32, QUIET, **HC, **VC)
    await words(bp, "PlusText", plus, "+", 28, SLATEC, "Center", **HC, **VC)
    await words(bp, "FreeText", line, "8 FREE SEATS", 28, SLATEC, **VC)
    icons = [unreal.load_asset(B + "UI/Modes/T_Mode_" + n) for n in ("Single", "Showdown", "Cookies", "Race", "Jars")]
    return dict(HostSeat=-1, Mode=1, MinPlayers=1, Icons=icons)


async def build_button(bp):
    over = await _add(bp, unreal.Overlay, "Root", None, False)
    body = await _pill(bp, "Body", over, GREENC, M(0, 0, 0, 0))
    look(body, drop=6.0, shadow=col("1E7337"))
    _slot(body, **HF, **VF)
    bar = await _add(bp, unreal.ProgressBar, "Hold", over)
    _slot(bar, padding=M(2, 2, 2, 2), **HF, **VF)
    style = bar.get_editor_property("widget_style")
    none = unreal.SlateBrush()
    none.set_editor_property("draw_as", unreal.SlateBrushDrawType.NO_DRAW_TYPE)
    fill = await pill_layer(WHITEC, 0.0)
    o = fill.get_editor_property("outline_settings")
    o.set_editor_property("rounding_type", unreal.SlateBrushRoundingType.HALF_HEIGHT_RADIUS)
    fill.set_editor_property("outline_settings", o)
    for n, b in (("background_image", none), ("fill_image", fill), ("marquee_image", none)):
        style.set_editor_property(n, b)
    style.set_editor_property("enable_fill_animation", False)
    bar.set_editor_property("widget_style", style)
    bar.set_editor_property("bar_fill_style", unreal.ProgressBarFillStyle.MASK)
    bar.set_editor_property("border_padding", unreal.Vector2D(0, 0))
    bar.set_fill_color_and_opacity(col("86DB9C"))
    line = await _add(bp, unreal.HorizontalBox, "Line", over, False)
    _slot(line, padding=M(14, 9, 25, 9), **HC, **VC)
    k = await _add(bp, cls(B + "UI/WBP_PromptLine"), "KeyLine", line)
    prompt(k, "{ready}", 27, WHITEC, 54)
    _slot(k, padding=M(0, 0, 9, 0), **VC)
    column = await _add(bp, unreal.VerticalBox, "WordsBox", line, False)
    _slot(column, **VC)
    await words(bp, "SmallText", column, "", 25, SLATEC, padding=M(0, -2, 0, -7), **HL)
    await words(bp, "BigText", column, "READY UP", 43, WHITEC, **HL)


async def build_strip(bp):
    over = await _add(bp, unreal.Overlay, "Root", None, False)
    await shadows(bp, over, 52)
    pill = await _pill(bp, "Paper", over, CARDC, M(13, 13, 13, 19))
    look(pill, drop=6.0, shadow=col("2B1A4D", .2))
    _slot(pill, **HF, **VF)
    line = await _into_pill(bp, unreal.HorizontalBox, "Line", pill, False)
    await _add(bp, cls(R + "WBP_StripButton"), "Main", line)
    s = await _add(bp, cls(R + "WBP_StripButton"), "Second", line)
    _slot(s, padding=M(12, 0, 0, 0))


async def build_lobby(bp):
    have = await widgets(bp)
    root = have["Root"]
    for w in ("CodeCard", "SummaryCard", "HintCard"):       # the old pieces stay in the tree, unseen
        have[w].set_visibility(unreal.SlateVisibility.COLLAPSED)
    t = await words(bp, "Title", root, "STARTING IN 3", 112, PINKC)
    sticker(t, 112)
    _anchor(t, 0, 0, 0, 0)
    t.get_editor_property("slot").set_position(unreal.Vector2D(52, 34))
    _angle(t, -2)
    card = await _add(bp, cls(R + "WBP_PartyCard"), "Party", root)
    _anchor(card, 1, 0, 1, 0)
    card.get_editor_property("slot").set_position(unreal.Vector2D(-40, 40))
    _angle(card, 1)
    strip = await _add(bp, cls(R + "WBP_LobbyStrip"), "Strip", root)
    _anchor(strip, .5, 1, .5, 1)
    strip.get_editor_property("slot").set_position(unreal.Vector2D(0, -40))


def make_material():
    """M_UI_CoverPicture: a 16:9 picture that fills a box of another shape, cut at its sides, with round corners at the left.
    An existing one is emptied and built again, so that the asset is always what stands here."""
    path = R + "M_UI_CoverPicture"
    lib = unreal.MaterialEditingLibrary
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        mat = unreal.load_asset(path)
        lib.delete_all_material_expressions(mat)
    else:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_UI_CoverPicture", R[:-1], unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_UI)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    uv = lib.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    par = {}
    for i, (n, v) in enumerate((("Shape", 132 / 108.0), ("Round", 16 / 108.0))):
        par[n] = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, 150 + 100 * i)
        par[n].set_editor_property("parameter_name", n)
        par[n].set_editor_property("default_value", v)

    def custom(code, kind, y):
        node = lib.create_material_expression(mat, unreal.MaterialExpressionCustom, -600, y)
        pins = []
        for n in ("UV", "Shape", "Round"):
            p = unreal.CustomInput()
            p.set_editor_property("input_name", n)
            pins.append(p)
        node.set_editor_property("inputs", pins)
        node.set_editor_property("code", code)
        node.set_editor_property("output_type", kind)
        assert lib.connect_material_expressions(uv, "", node, "UV")
        for n in ("Shape", "Round"):
            assert lib.connect_material_expressions(par[n], "", node, n)
        return node
    fit = custom("return float2((UV.x - .5) * min(1, Shape * 9 / 16) + .5, UV.y);", unreal.CustomMaterialOutputType.CMOT_FLOAT2, 0)
    # units of the box's height. All four edges fade over the last screen pixel INSIDE the box: a tilted widget's own edge is cut hard, in steps.
    # The round box reaches Round further to the right than the picture, so only the left corners are round
    cut = custom("float2 h = float2(Shape + Round, 1) * .5; float2 q = abs(UV * float2(Shape, 1) - h) - h + Round;"
                 " float d = max(length(max(q, 0)) + min(max(q.x, q.y), 0) - Round, (UV.x - 1) * Shape);"
                 " return saturate(-d / max(length(float2(ddx(UV.y), ddy(UV.y))), 1e-5));", unreal.CustomMaterialOutputType.CMOT_FLOAT1, 300)
    tex = lib.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -300, 0)
    tex.set_editor_property("parameter_name", "Tex")
    tex.set_editor_property("texture", unreal.load_asset(B + "UI/Modes/T_Mode_Single"))
    assert lib.connect_material_expressions(fit, "", tex, "UVs")
    assert lib.connect_material_property(tex, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    assert lib.connect_material_property(cut, "", unreal.MaterialProperty.MP_OPACITY)
    lib.recompile_material(mat)
    return "M_UI_CoverPicture", unreal.EditorAssetLibrary.save_asset(path, False)


async def cover():
    """The picture material anew, and the slots of the game picture and of the rows' portraits, without laying the card out again."""
    out = [make_material()]
    bp = unreal.load_asset(R + "WBP_PartyCard")
    pic = (await widgets(bp))["GamePic"]
    bp.modify()
    pic.modify()
    _slot(pic, padding=M(6, 6, 14, 6), **VC)
    sized(pic, 132, 108)
    out += [str(await comp(bp))[:300], "WBP_PartyCard", unreal.EditorAssetLibrary.save_asset(R + "WBP_PartyCard", False)]
    bp = unreal.load_asset(R + "WBP_PartyRow")
    pic = (await widgets(bp))["Portrait"]
    bp.modify()
    pic.modify()
    _slot(pic, **VF)
    return out + [str(await comp(bp))[:300], "WBP_PartyRow", unreal.EditorAssetLibrary.save_asset(R + "WBP_PartyRow", False)]


def icons():
    src = "G:/Documents/Projects/BallMania/Imports/UI/"
    out = []
    for file, folder, name in ((src + "PromptsKenney/Keyboard/T_Key_H.png", KEYS + "Keyboard", "T_Key_H"), (src + "PromptsKenney/Xbox/T_Xbox_Dpad_Down.png", KEYS + "Xbox", "T_Xbox_Dpad_Down"),
                               (src + "PromptsKenney/PlayStation/T_PS_Dpad_Down.png", KEYS + "PlayStation", "T_PS_Dpad_Down"), (src + "T_UI_CheckGlyph.png", B + "UI/Style", "T_UI_CheckGlyph")):
        task = unreal.AssetImportTask()
        for k, v in dict(filename=file, destination_path=folder, destination_name=name, automated=True, replace_existing=True, save=False).items():
            task.set_editor_property(k, v)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        tex = unreal.load_asset(folder + "/" + name)
        like = unreal.load_asset(KEYS + "Keyboard/T_Key_E")
        for k in ("compression_settings", "lod_group", "mip_gen_settings", "never_stream", "srgb", "filter"):
            tex.set_editor_property(k, like.get_editor_property(k))
        out.append((name, tex.blueprint_get_size_x(), unreal.EditorAssetLibrary.save_asset(folder + "/" + name, False)))
    return out + [make_material()]


async def state():
    """BP_Lobby_GS: the lobby's own game state, a child of BP_Minigame_GS, so that no shared Blueprint changes."""
    path = R + "BP_Lobby_GS"
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_class(None, B + "Minigames/Core/BP_Minigame_GS.BP_Minigame_GS_C"))
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_Lobby_GS", R[:-1], unreal.Blueprint, f)
    bp = unreal.load_asset(path)
    ref = {"refPath": path + ".BP_Lobby_GS"}
    have = {v["name"] for v in await call_tool(BT + ".ListVariables", blueprint=ref)}
    for var, typ, tip in (("Mode", I, "0 one game, 1 showdown, 2 first to cookies, 3 board race, 4 Cookie Grab"), ("Length", I, "Games, cookies to win or rounds; 0 for no round limit"),
                          ("Cookies", I, "Cookie Grab: cookies to win, 0 for no limit"), ("Chosen", B + "Minigames/Core/BP_MinigameDefinition Object Reference", "The game of ONE GAME"),
                          ("HostSeat", I, "The host's ball number, -1 until it is known")):
        if var not in have:
            await call_tool(BT + ".AddVariable", blueprint=ref, variableName=var, typeName=typ, options={})
        await call_tool(BT + ".SetVariableReplication", blueprint=ref, variableName=var, replication="Replicated")
        await call_tool(BT + ".SetVariableTooltip", blueprint=ref, variableName=var, tooltip=tip)
    await comp(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("HostSeat", -1)
    out = ["BP_Lobby_GS", unreal.EditorAssetLibrary.save_asset(path, False)]
    gm = unreal.get_default_object(unreal.load_class(None, LB + "BP_Lobby_GM.BP_Lobby_GM_C"))
    if gm.get_editor_property("game_state_class") != bp.generated_class():
        gm.set_editor_property("game_state_class", bp.generated_class())
        out += ["BP_Lobby_GM", unreal.EditorAssetLibrary.save_asset(LB + "BP_Lobby_GM", False)]
    return out


async def whole(path, mark, pairs, extra="", variables=(), functions=()):
    """Changes a Blueprint this script doesn't own: the whole graph is read, changed and written back, so that no comment is lost."""
    name = path.split("/")[-1]
    ref = {"refPath": path + "." + name}
    old = (await call_tool(DSL + ".Read", assetPath=path + "." + name))["dsl"]
    text = old
    for a, b in () if mark in old else pairs:
        a, b = short(a), short(b)
        if text.count(a) != 1:
            raise RuntimeError("%s: %d times: %s" % (name, text.count(a), a[:200]))
        text = text.replace(a, b)
    extra = short(extra)
    for entry in re.split(r"\n(?=\((?:event|fn) )", extra.strip()) if extra.strip() else []:
        head = re.match(r"\((?:event|fn) `([^`]+)`", entry).group(0)
        i = text.find(head)
        if i >= 0:                              # an older version of the same entry
            j = min([k for k in (text.find("\n(event ", i), text.find("\n(fn ", i)) if k > 0] or [len(text)])
            text = text[:i] + entry.rstrip() + "\n" + text[j:]
        else:
            text = text.rstrip() + "\n\n" + entry.rstrip() + "\n"
    if text == old:
        return name, "nothing to do"
    have = {v["name"] for v in await call_tool(BT + ".ListVariables", blueprint=ref)}
    for var, typ in variables:
        if var not in have:
            await call_tool(BT + ".AddVariable", blueprint=ref, variableName=var, typeName=typ, options={})
    for fn in functions:
        if not unreal.find_object(None, ref["refPath"] + ":" + fn):
            await call_tool(BT + ".AddFunctionGraph", blueprint=ref, graphName=fn)
    r = await call_tool(DSL + ".Write", assetPath=path, dsl=text)
    c = await comp(unreal.load_asset(path))
    new = (await call_tool(DSL + ".Read", assetPath=path + "." + name))["dsl"]
    notes = lambda t: len(re.findall(r"(?m)^\s*;", t))
    return (name, [w for w in r["warnings"] if "is not in the written text" not in w], str(c)[:600], "comments %d -> %d" % (notes(old), notes(new)),
            "saved" if unreal.EditorAssetLibrary.save_asset(path, False) else "NOT SAVED")


def short(text):
    for k in sorted(SHORT, key=len, reverse=True):
        text = re.sub("@" + k + r"(?=[.` ])", SHORT[k], text)
    return text


async def edits():
    g = {}
    exec(open(SRC + "edits.py", encoding="utf-8").read(), g)
    out = []
    for name in ("BP_Lobby_GM", "BP_Lobby_PC", "WBP_StationPrompt"):
        if not ONLY or name in ONLY:
            out.append(await whole(LB + name, **g[name]))
    return out


NAMES = ("mark", "tag", "row", "card", "button", "strip", "lobby")
ASSET = dict(zip(NAMES, ("WBP_ReadyMark", "WBP_LobbyTag", "WBP_PartyRow", "WBP_PartyCard", "WBP_StripButton", "WBP_LobbyStrip", "WBP_Lobby")))
BUILD = {n: globals()["build_" + n] for n in NAMES}


async def step(n):
    global R
    name, mine = ASSET[n], R
    if n == "lobby":
        R = LB                                  # WBP_Lobby stands one folder up, and only our three pieces in it are ours
    try:
        fresh = not unreal.EditorAssetLibrary.does_asset_exist(R + name)
        bp = await make(name)
        defaults = {}
        have = await widgets(bp)
        if n == "lobby":
            build = "Party" not in have or MODE == "rebuild"
            if build:
                for w in ("Party", "Strip", "Title"):
                    if w in have:
                        await call_tool(WSUB + "RemoveWidget", widgetBlueprint=bp, widget=have[w])
                unreal.SystemLibrary.collect_garbage()
        else:
            build = fresh or not have or MODE == "rebuild"
            if build:
                await empty_out(bp)
        if build:
            folder, R = R, mine
            defaults = await BUILD[n](bp) or {}
            R = folder
            try:
                await comp(bp)
            except Exception:                   # the old graph's nodes have lost their widgets; finish() writes them anew
                pass
        out = await finish(bp, name)
        if defaults:
            cdo = unreal.get_default_object(bp.generated_class())
            for k, v in defaults.items():
                cdo.set_editor_property(k, v)
            out += (unreal.EditorAssetLibrary.save_asset(R + name, False),)
        return out
    finally:
        R = mine


if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Stop Play In Editor first")
OUT = []
try:
    if MODE == "icons":
        OUT = icons()
    elif MODE == "cover":
        OUT = await cover()
    elif MODE == "state":
        OUT.append(await state())
    elif MODE == "edits":
        OUT = await edits()
    else:
        for n in ONLY or NAMES:
            OUT.append(await step(n))
except Exception as e:
    OUT.append(("FAILED", str(e)[:1800], traceback.format_exc()[-900:]))
OUT
