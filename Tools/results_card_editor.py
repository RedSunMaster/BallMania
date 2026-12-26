"""The editor half of Tools/results_card.py, which see. MODE, FORCE and ONLY are put in front of it. Not run by itself.

Units are 1920 x 1080 design pixels. Every size comes from content and padding: a row is its portrait plus padding, the card
its rows. Text sizes are written in screen pixels (px); a font's own size is three quarters of that.
"""
import os, re, traceback
import unreal

exec(open("G:/Documents/Projects/BallMania/Tools/board_hud.py", encoding="utf-8").read())   # _add, _pill, _text, ...

B = "/Game/BallMania/"
R = B + "UI/Results/"
W = B + "UI/Widgets/"
SRC = "G:/Documents/Projects/BallMania/Tools/results/"
BT = "BlueprintToolsets.BlueprintToolset"
DSL = "BlueprintToolsets.BlueprintDslToolset"
SHORT = {"PC": B + "Minigames/Core/BP_Minigame_PC", "GS": B + "Minigames/Core/BP_Minigame_GS", "PS": B + "Minigames/Core/BP_Minigame_PS",
         "DEF": B + "Minigames/Core/BP_MinigameDefinition", "PILL": W + "WBP_Pill", "DIE": W + "WBP_RollDie", "UI": W + "BFL_UI",
         "PROMPT": B + "UI/WBP_PromptLine", "STUDIO": B + "Lobby/BP_BallStudio", "CHAR": B + "Core/Characters/BP_Character",
         "TAG": R + "WBP_SideTag", "RDIE": R + "WBP_ResultDie", "ROW": R + "WBP_SideRow", "TILE": R + "WBP_TieTile", "CARD": R + "WBP_SideCard",
         "SHIFT": R + "BP_ResultsShift", "KM": "KismetMathLibrary", "KS": "KismetStringLibrary", "KA": "KismetArrayLibrary",
         "SYS": "KismetSystemLibrary", "TXT": "KismetTextLibrary"}
S, I, F, BO = "String", "Integer", "Float (double-precision)", "Boolean"
PORTRAIT = [("SeenBall", I), ("Shots", I)]
# name: (type, default) for what may be changed in Class Defaults; the rest is the graphs' own
VARS = {
    "WBP_SideTag": [],
    "WBP_ResultDie": [("Size", F)],
    "WBP_SideRow": PORTRAIT + [(n, S) for n in "Who Words Gain Total Extra GainWide TotalWide ExtraWide Sig NewSig".split()]
                   + [(n, I) for n in "Kind ShownKind Place Ball Move Rolls Icon".split()] + [(n, BO) for n in "bYou bLead bLate bTwoLines bLow".split()]
                   + [(n, F) for n in "Room ValueMax Px Wide Free NameWide YouWide NameRoom".split()],
    "WBP_TieTile": PORTRAIT + [(n, S) for n in "Sig NewSig FootWords FootShown".split()] + [("Inner", F), ("Wide", F)],
    "WBP_SideCard": [(n, F) for n in "CardWidth FinalWidth SlideAt Width Slide LineWide WordsWide Ease".split()]
                    + [(n, I) for n in ("Mode Stage Shown Num Ranked LateNum Target MatchKind Kind Me MyRank CountUp Diff BestBefore LeadersBefore GainSum "
                                        "TopPts TopCount A B MyPts MyOld OtherPts OtherOld I Was Is BestSeat").split()]
                    + [(n, BO) for n in "bNoPay bDev bNumbers bRepeat bMatch bRow bLevelTop".split()]
                    + [(n, S) for n in "GameName Unit S1 S2 Headline Key GainWide TotalWide ExtraWide VGain VTotal VExtra Best Why".split()]
                    + [(n, "[]" + S) for n in "Names Texts".split()] + [("Mine", "[]" + BO)]
                    + [(n, "[]" + I) for n in "Seats Places Gains Pts After Before Order Nums".split()],
    "BP_ResultsShift": [("bOn", BO), ("Ball", "Actor Object Reference"), ("Dir", "Vector Structure"), ("ToBall", "Vector Structure"), ("Turned", "Rotator Structure")]
                       + [(n, F) for n in "Mix FromRight BallY BallPx BallRadius MaxZoom Dist Size Shape TanV Zoomed Wide OffX OffY Pitch Yaw".split()],
    "WBP_ResultsScreen": [("Shift", R + "BP_ResultsShift Object Reference"), ("Tiles", "[]" + R + "WBP_TieTile Object Reference"),
                          ("Tied", "[]" + B + "Minigames/Core/BP_Minigame_PS Object Reference")]
                         + [(n, F) for n in ("FaceYaw CardDelay Now Dt At NextPaint T Wide In CardLeft MiddleX Pop TitleX TitleBottom BaseScale FreeWide Wide1 Wide2 WideAll HighAll Alpha").split()]
                         + [("FaceAt", "Rotator Structure")] + [(n, I) for n in "BallSeat Groups TiePlace InGroup Count MineAt PerRow".split()]
                         + [(n, BO) for n in "bOpen bRolled bRolling bIn bWinner bHero bLongEnd bMineTied bDevShow bDevTie bMixed".split()]
                         + [(n, S) for n in "Line1 Line2 NewKey TitleKey W".split()],
}
KNOBS = {   # what Richard may want to change without opening a graph: (default, what it does)
    "WBP_ResultDie": {"Size": (54.0, "The die's side in 1080p pixels.")},
    "WBP_TieTile": {"Inner": (420.0, "How wide a tile is inside, in 1080p pixels. A longer name shrinks to it.")},
    "WBP_SideCard": {"CardWidth": (840.0, "Width of the card in 1080p pixels."),
                     "FinalWidth": (640.0, "Width at the end of a match with one-line rows."),
                     "SlideAt": (3.4, "When the rows slide from this game's order to the showdown's, in seconds after the results began. A tie-break's last die counts as 1.0.")},
    "BP_ResultsShift": {"FromRight": (1250.0, "Where the winner's ball stands: 1080p pixels from the right edge. WBP_ResultsScreen.DrawTitle sets it in play, from its own 1250 and the card's width; changing it here moves nothing."),
                        "BallY": (785.0, "And from the top."),
                        "BallPx": (215.0, "Half the ball's height on screen, if the camera may zoom in that far."),
                        "BallRadius": (25.0, "A ball's radius at scale 1."),
                        "Wide": (1920.0, "The screen's width when it is 1080 high; WBP_ResultsScreen sets it."),
                        "MaxZoom": (0.55, "The closest it may zoom: this share of the game's own view.")},
    "WBP_ResultsScreen": {"CardDelay": (1.0, "When the card comes in, in seconds after the results began. The title comes first.")},
}


def hexcol(h, a=1.0):
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [round(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4, 4) for x in c] + [a]


def col(h, a=1.0):
    return unreal.LinearColor(*hexcol(h, a))


INKC, PINKC, SLATEC, BLUEC, GREENC, GAINC = (col(x) for x in ("2B1A4D", "FF3D86", "454A5C", "2F6FE4", "2FA84F", "1F8A3E"))
CARDC, WHITEC, NONE = col("FAFAFF"), col("FFFFFF"), unreal.LinearColor(0, 0, 0, 0)


def source(name):
    """Tools/results/<name>.bp with its shorthands written out: @KM. libraries and Blueprints, C#RRGGBB colours, @PICK[a b ..] the
    value for the row's Kind, @COMMON and @PORTRAIT the shared events."""
    text = open(SRC + name + ".bp", encoding="utf-8").read()
    for part in ("COMMON", "PORTRAIT"):
        text = text.replace("@" + part, open(SRC + part.lower() + ".bp", encoding="utf-8").read())
    fl = lambda n: n if "." in n else n + ".0"
    text = re.sub(r"@PICK\[([^\]]+)\]", lambda m: "(`|GetArrayItem` (`|MakeArray` %s) (`self.Kind`))" % " ".join(fl(n) for n in m.group(1).split()), text)
    text = re.sub(r"C#([0-9A-F]{6})", lambda m: "(make `LinearColor` %s)" % " ".join("%g" % x if "." in "%g" % x else "%.1f" % x for x in hexcol(m.group(1))), text)
    for k in sorted(SHORT, key=len, reverse=True):
        text = re.sub("@" + k + r"(?=[.` ])", SHORT[k], text)
    return text


async def make(name):
    path = R + name
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        if name.startswith("WBP"):
            factory = unreal.WidgetBlueprintFactory()
            factory.set_editor_property("parent_class", unreal.UserWidget)
            tools.create_asset(name, R[:-1], unreal.WidgetBlueprint, factory)
        else:
            factory = unreal.BlueprintFactory()
            factory.set_editor_property("parent_class", unreal.CameraModifier)
            tools.create_asset(name, R[:-1], unreal.Blueprint, factory)
    bp = unreal.load_asset(path)
    ref = {"refPath": path + "." + name}
    have = await call_tool(BT + ".ListVariables", blueprint=ref)
    have = {v["name"] for v in (have if not isinstance(have, dict) else have["variables"])}
    new = []
    for var, typ in VARS[name]:
        if var not in have:
            opts = {"containerType": "Array"} if typ.startswith("[]") else {}
            await call_tool(BT + ".AddVariable", blueprint=ref, variableName=var, typeName=typ.replace("[]", ""), options=opts)
            new.append(var)
        knob = KNOBS.get(name, {}).get(var)
        await call_tool(BT + ".SetVariableCategory", blueprint=ref, variableName=var, category="Results" if knob else "Workings (set by the graph)")
        if knob:
            await call_tool(BT + ".SetVariableInstanceEditable", blueprint=ref, variableName=var, bInstanceEditable=True)
            await call_tool(BT + ".SetVariableTooltip", blueprint=ref, variableName=var, tooltip=knob[1])
    if new:
        await comp(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    for var in new:                     # a value that exists may be Richard's: only a new variable gets one here
        if var in KNOBS.get(name, {}):
            cdo.set_editor_property(var, KNOBS[name][var][0])
    return bp


async def comp(bp):
    if isinstance(bp, unreal.WidgetBlueprint):
        return await call_tool(WSUB + "CompileWidgetBlueprint", widgetBlueprint=bp)
    return await call_tool(BT + ".CompileBlueprint", blueprint={"refPath": bp.get_path_name()})


async def graph_text(name):
    return (await call_tool(DSL + ".Read", assetPath=R + name + "." + name))["dsl"]


def stamp(name, text=None):
    """The graph as this script last left it, so that a later run sees a change made by hand in the editor."""
    path = SRC + "written/" + name + ".txt"
    if text is None:
        return open(path, encoding="utf-8").read() if os.path.exists(path) else None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write(text)


async def finish(bp, name):
    text = source(name)
    last = stamp(name)
    if last and not FORCE and last != await graph_text(name):
        raise RuntimeError(name + "'s graph was changed in the editor since this script last wrote it. Put the change into Tools/results/"
                           + name + ".bp, then run again with --force.")
    ref = {"refPath": R + name + "." + name}
    for fn in re.findall(r"\(fn `(\w+)`", text):
        if not unreal.find_object(None, ref["refPath"] + ":" + fn):
            await call_tool(BT + ".AddFunctionGraph", blueprint=ref, graphName=fn)
    r = await call_tool(DSL + ".Write", assetPath=R + name, dsl=text)
    c = await comp(bp)
    saved = unreal.EditorAssetLibrary.save_asset(R + name, False)
    stamp(name, await graph_text(name))
    return name, [w for w in r["warnings"] if "is not in the written text" not in w], str(c)[:900], "saved" if saved else "NOT SAVED: is it open in another editor?"


def _slot(w, **kw):
    s = w.get_editor_property("slot")
    for k, v in kw.items():
        s.set_editor_property(k, v)


VC = dict(vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
VB = dict(vertical_alignment=unreal.VerticalAlignment.V_ALIGN_BOTTOM)
HC = dict(horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_CENTER)
HL = dict(horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_LEFT)
HR = dict(horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_RIGHT)
HF = dict(horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_FILL)
VF = dict(vertical_alignment=unreal.VerticalAlignment.V_ALIGN_FILL)
M = unreal.Margin
FILL = unreal.SlateChildSize(1.0, unreal.SlateSizeRule.FILL)


def cls(path):
    return unreal.load_class(None, path + "." + path.split("/")[-1] + "_C")


async def words(bp, name, parent, text, px, colour, justify="Left", **slot):
    t = await _add(bp, unreal.TextBlock, name, parent)
    _text(t, text, px * 0.75, colour, justify=justify)
    if slot:
        _slot(t, **slot)
    return t


async def picture(bp, name, parent, size, tex=None, colour=None, **slot):
    img = await _add(bp, unreal.Image, name, parent)
    if tex:
        img.set_brush_from_texture(unreal.load_asset(tex), False)
    img.set_desired_size_override(unreal.Vector2D(size, size))
    if colour:
        img.set_color_and_opacity(colour)
    if slot:
        _slot(img, **slot)
    return img


async def scaler(bp, name, parent, **slot):
    box = await _add(bp, unreal.ScaleBox, name, parent)
    box.set_stretch(unreal.Stretch.USER_SPECIFIED)
    box.set_user_specified_scale(1.0)
    if slot:
        _slot(box, **slot)
    return box


def look(pill, radius=0.0, rim=None, rim_width=0.0, drop=0.0, shadow=None):
    pill.set_editor_property("CornerRadius", radius)
    pill.set_editor_property("RimWidth", rim_width)
    pill.set_editor_property("RimColour", rim or pill.get_editor_property("Colour"))
    pill.set_editor_property("ShadowDrop", drop)
    pill.set_editor_property("ShadowColour", shadow or NONE)


async def build_tag(bp):
    pill = await _pill(bp, "Pill", None, PINKC, M(20, 5, 20, 6))
    look(pill)
    line = await _into_pill(bp, unreal.HorizontalBox, "Parts", pill, False)
    await picture(bp, "Tri", line, 16, B + "UI/T_UI_RPSTriangle", padding=M(0, 0, 7, 0), **VC)
    await words(bp, "Label", line, "YOU", 26, WHITEC, "Center", **VC)


async def build_die(bp):
    fit = await scaler(bp, "Fit", None)
    fit.set_user_specified_scale(54 / 34.0)
    over = await _add(bp, unreal.Overlay, "Faces", fit, False)
    await _add(bp, cls(W + "WBP_RollDie"), "RollDie", over)
    # the question mark at the die's own size, 34
    await words(bp, "Question", over, "?", 27, INKC, "Center", **HC, **VC)


async def build_row(bp):
    card = await _pill(bp, "Card", None, col("F0F0F8"), M(18, 7, 24, 7))
    look(card, 22.0, rim_width=5.0)
    card.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_FILL)
    line = await _into_pill(bp, unreal.HorizontalBox, "Line", card)
    circle = await _add(bp, unreal.Overlay, "CircleBox", line, False)
    _slot(circle, **VC)
    await picture(bp, "Circle", circle, 68, **HC, **VC)
    await words(bp, "PlaceText", circle, "1", 44, INKC, "Center", **HC, **VC)
    await picture(bp, "Portrait", line, 106, padding=M(8, 0, 12, 0), **VC)
    mid = await _add(bp, unreal.VerticalBox, "Middle", line, False)
    _slot(mid, size=FILL, **VC)
    names = await _add(bp, unreal.HorizontalBox, "NameLine", mid, False)
    _slot(names, **HL)
    await words(bp, "NameText", names, "MIA", 52, INKC, **VC)
    await _add(bp, cls(R + "WBP_SideTag"), "YouTag", names)
    _slot((await widgets(bp))["YouTag"], padding=M(12, 0, 0, 0), **VC)
    await _add(bp, cls(R + "WBP_SideTag"), "LateTag", names)
    _slot((await widgets(bp))["LateTag"], padding=M(12, 0, 0, 0), **VC)
    two = await scaler(bp, "TwoFit", mid, padding=M(0, 2, 0, 0), **HL)
    second = await _add(bp, unreal.HorizontalBox, "TwoLine", two, False)
    t = await _add(bp, cls(R + "WBP_SideTag"), "YouLow", second)
    _slot(t, padding=M(0, 0, 10, 0), **VC)
    await words(bp, "TwoText", second, "3 KNOCKOUTS", 30, SLATEC, padding=M(0, 0, 12, 0), **VC)
    t = await _add(bp, cls(R + "WBP_SideTag"), "MarkTag", second)
    _slot(t, **VC)
    t = await _add(bp, cls(R + "WBP_SideTag"), "StepTag", line)
    _slot(t, padding=M(12, 0, 0, 0), **VC)
    await words(bp, "RollsText", line, "ROLLS 2ND", 26, SLATEC, padding=M(12, 0, 0, 0), **VC)
    d = await _add(bp, cls(R + "WBP_ResultDie"), "Die", line)
    _slot(d, padding=M(10, 0, 0, 0), **VC)
    fit = await scaler(bp, "ValueFit", line, padding=M(18, 0, 0, 0), **VC)
    vals = await _add(bp, unreal.VerticalBox, "Values", fit, False)
    top = await _add(bp, unreal.HorizontalBox, "ValueLine", vals, False)
    _slot(top, **HR)
    cell = await _add(bp, unreal.Overlay, "GainCell", top)
    _slot(cell, padding=M(0, 0, 12, 0), **VC)
    (await words(bp, "GainHold", cell, "+10", 36, GAINC, "Right", **HR, **VC)).set_visibility(unreal.SlateVisibility.HIDDEN)
    await words(bp, "GainSide", cell, "+10", 36, GAINC, "Right", **HR, **VC)
    await picture(bp, "CookieIcon", top, 50, B + "UI/Style/T_Cookie", padding=M(0, 0, 10, 0), **VC)
    cell = await _add(bp, unreal.Overlay, "TotalCell", top, False)
    _slot(cell, **VC)
    (await words(bp, "TotalHold", cell, "24", 62, INKC, "Right", **HR, **VC)).set_visibility(unreal.SlateVisibility.HIDDEN)
    await words(bp, "TotalText", cell, "24", 62, INKC, "Right", **HR, **VC)
    await picture(bp, "CrumbIcon", top, 40, B + "UI/Style/T_BoardCrumbs", padding=M(8, 0, 0, 0), **VC)
    await picture(bp, "ExtraIcon", top, 34, B + "UI/Style/T_BoardCrumbs", padding=M(26, 0, 8, 0), **VC)
    cell = await _add(bp, unreal.Overlay, "ExtraCell", top)
    _slot(cell, **VC)
    (await words(bp, "ExtraHold", cell, "13", 32, SLATEC, "Right", **HR, **VC)).set_visibility(unreal.SlateVisibility.HIDDEN)
    await words(bp, "ExtraText", cell, "13", 32, SLATEC, "Right", **HR, **VC)
    await words(bp, "GainUnder", vals, "+10", 36, GAINC, "Right", padding=M(0, -12, 0, 0), **HR)
    return dict(ShownKind=-1, SeenBall=-1, Room=792.0, ValueMax=350.0)


async def shadows(bp, over, radius, name="Soft"):
    """A soft shadow: the card's own shape, a little bigger each time and nearly invisible, nine times."""
    for i, (grow, down, a) in enumerate((36 - 4 * n, 12, .022 + .002 * n) for n in range(9)):
        img = await _add(bp, unreal.Image, name + str(i), over, False)
        img.set_brush(await pill_layer(col("140A28", a), radius + grow))
        img.set_desired_size_override(unreal.Vector2D(8, 8))
        _slot(img, padding=M(-grow, -grow + down, -grow, -grow - down), **HF, **VF)


async def pill_layer(colour, radius):
    """What BFL_UI.MakePillLayer makes: a rounded box drawn by the engine, no texture."""
    b = unreal.SlateBrush()
    b.set_editor_property("draw_as", unreal.SlateBrushDrawType.ROUNDED_BOX)
    b.set_editor_property("tint_color", unreal.SlateColor(colour))
    o = unreal.SlateBrushOutlineSettings()
    o.set_editor_property("rounding_type", unreal.SlateBrushRoundingType.FIXED_RADIUS)
    o.set_editor_property("corner_radii", unreal.Vector4(radius, radius, radius, radius))
    o.set_editor_property("width", 0.0)
    b.set_editor_property("outline_settings", o)
    return b


async def build_tile(bp):
    over = await _add(bp, unreal.Overlay, "Root", None, False)
    await shadows(bp, over, 34)
    card = await _pill(bp, "Card", over, CARDC, M(32, 44, 32, 34))
    look(card, 34.0, rim_width=10.0, drop=10.0, shadow=col("2B1A4D", .22))
    _slot(card, **HF, **VF)
    column = await _into_pill(bp, unreal.VerticalBox, "Column", card, False)
    ruler = await _add(bp, unreal.Spacer, "Ruler", column, False)
    ruler.set_size(unreal.Vector2D(420, 0))
    await words(bp, "NameText", column, "MIA", 68, INKC, "Center", **HC)
    t = await _add(bp, cls(R + "WBP_SideTag"), "ForTag", column)
    _slot(t, **HC)
    await picture(bp, "Portrait", column, 300, padding=M(0, 0, 0, 14), **HC)
    d = await _add(bp, cls(R + "WBP_ResultDie"), "Die", column)
    d.set_editor_property("Size", 166.0)
    _slot(d, padding=M(0, 0, 0, 34), **HC)
    foot = await _add(bp, unreal.Overlay, "Foot", column)
    _slot(foot, **HC)
    t = await _add(bp, cls(R + "WBP_SideTag"), "DoneTag", foot)
    _slot(t, **HC, **VC)
    go = await _pill(bp, "ThrowPill", foot, GREENC, M(20, 5, 34, 7))
    look(go, drop=6.0, shadow=col("1E7337"))
    _slot(go, **HC, **VC)
    line = await _into_pill(bp, cls(B + "UI/WBP_PromptLine"), "ThrowLine", go)
    for k, v in dict(Line="{jump} THROW!", FontSize=45, Ink=WHITEC, IconScale=1.75, OutlineSize=0, ShadowY=0.0).items():
        line.set_editor_property(k, v)
    # YOU sits half over the top edge, in a white ring
    ring = await _pill(bp, "YouRing", over, WHITEC, M(6, 6, 6, 6))
    look(ring)
    _slot(ring, padding=M(0, -36, 0, 0), horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_CENTER, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_TOP)
    await _into_pill(bp, cls(R + "WBP_SideTag"), "YouTag", ring)
    return dict(SeenBall=-1)


async def build_card(bp):
    over = await _add(bp, unreal.Overlay, "Root", None, False)
    await shadows(bp, over, 34)
    card = await _pill(bp, "Paper", over, CARDC, M(24, 24, 24, 24))
    look(card, 34.0, drop=10.0, shadow=col("2B1A4D", .18))
    card.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_FILL)
    _slot(card, **HF, **VF)
    column = await _into_pill(bp, unreal.VerticalBox, "Column", card, False)
    ruler = await _add(bp, unreal.Spacer, "Ruler", column)
    ruler.set_size(unreal.Vector2D(792, 0))
    head = await _pill(bp, "HeadBlock", column, BLUEC, M(23, 11, 23, 13))
    look(head, 22.0)
    head.set_editor_property("ContentHAlign", unreal.HorizontalAlignment.H_ALIGN_FILL)
    line = await _into_pill(bp, unreal.HorizontalBox, "HeadRow", head)
    await words(bp, "HeadName", line, "SUMO SMASH", 42, WHITEC, size=FILL, **VC)
    await words(bp, "HeadFact", line, "ONE GAME", 30, WHITEC, "Right", padding=M(20, 0, 0, 0), **VC)
    story = await _add(bp, unreal.HorizontalBox, "StoryLine", column)
    _slot(story, padding=M(6, 10, 6, 4), **HL)
    await words(bp, "Story", story, "MIA TAKES THE LEAD!", 52, PINKC, **VC)
    await words(bp, "StoryGain", story, "+1", 40, GAINC, padding=M(16, 0, 0, 0), **VC)
    await picture(bp, "StoryCookie", story, 38, B + "UI/Style/T_Cookie", padding=M(14, 0, 8, 0), **VC)
    await picture(bp, "StoryCrumb", story, 42, B + "UI/Style/T_BoardCrumbs", padding=M(8, 0, 0, 0), **VC)
    await words(bp, "StoryTotal", story, "4", 44, INKC, **VC)
    cols = await _add(bp, unreal.HorizontalBox, "Columns", column)
    _slot(cols, padding=M(8, 0, 18, 5), **HF)
    await words(bp, "ColLeft", cols, "PLACE IN SHOWDOWN", 26, SLATEC, size=FILL, **VC)
    await words(bp, "ColRight", cols, "COOKIES", 26, SLATEC, "Right", padding=M(20, 0, 0, 0), **VC)
    rows = await _add(bp, unreal.VerticalBox, "Rows", column)
    for i in range(12):
        await _add(bp, cls(R + "WBP_SideRow"), "Row%d" % i, rows, False)


async def build_shift(bp):
    pass


async def build_screen(bp):
    root = await _add(bp, unreal.CanvasPanel, "Root", None, False)
    tie = await _add(bp, unreal.Overlay, "TieLayer", root)
    s = tie.get_editor_property("slot")
    s.set_editor_property("layout_data", unreal.AnchorData(offsets=M(0, 0, 0, 0), anchors=unreal.Anchors(unreal.Vector2D(0, 0), unreal.Vector2D(1, 1)), alignment=unreal.Vector2D(0, 0)))
    blur = await _add(bp, unreal.BackgroundBlur, "Blur", tie, False)
    blur.set_blur_strength(9.0)
    _slot(blur, **HF, **VF)
    tint = await _add(bp, unreal.Image, "Tint", tie, False)
    tint.set_color_and_opacity(col("1E1446", .28))
    _slot(tint, **HF, **VF)
    column = await _add(bp, unreal.VerticalBox, "TieColumn", tie, False)
    _slot(column, padding=M(0, 10, 0, 0), **HC, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_TOP)
    t = await words(bp, "TieTitle", column, "TIE-BREAKER!", 132, PINKC, "Center", **HC)
    sticker(t, 132)
    _angle(t, -2)
    rule = await _pill(bp, "RulePill", column, CARDC, M(34, 9, 34, 11))
    look(rule)
    _slot(rule, padding=M(0, 2, 0, 50), **HC)
    r = await _into_pill(bp, unreal.TextBlock, "TieRule", rule)
    _text(r, "HIGHEST DIE WINS SUMO SMASH", 38 * .75, BLUEC, justify="Center")
    fit = await scaler(bp, "TileFit", column, **HC)
    both = await _add(bp, unreal.VerticalBox, "BothRows", fit, False)
    for n in (1, 2):
        line = await _add(bp, unreal.HorizontalBox, "Tiles%d" % n, both)
        _slot(line, padding=M(0, 0 if n == 1 else 60, 0, 0), **HC)
        for i in range(6):
            tile = await _add(bp, cls(R + "WBP_TieTile"), "Tile%d" % ((n - 1) * 6 + i), line, False)
            _slot(tile, padding=M(18, 0, 18, 0), **VC)
    hero = await _add(bp, cls(R + "WBP_TieTile"), "Hero", root)
    _anchor(hero, 0, 0, .5, 0)
    title = await _add(bp, unreal.VerticalBox, "TitleBox", root)
    _anchor(title, 0, 0, .5, 1)
    _angle(title, -2)
    for n, w in ((1, "MIA"), (2, "WINS!")):
        f = await scaler(bp, "Fit%d" % n, title, padding=M(0, 0 if n == 1 else -62, 0, 0), **HC)
        t = await words(bp, "Title%d" % n, f, w, 146, PINKC, "Center")
        sticker(t, 146)
    card = await _add(bp, cls(R + "WBP_SideCard"), "Card", root)
    _anchor(card, 1, 0, 1, 0)
    card.get_editor_property("slot").set_position(unreal.Vector2D(-40, 40))
    _angle(card, 1)


def sticker(t, px):
    """Pink letters with a thick white edge and a soft drop shadow of both."""
    f = _font(px * .75, 14, WHITEC)
    o = f.get_editor_property("outline_settings")
    o.set_editor_property("apply_outline_to_drop_shadows", True)
    f.set_editor_property("outline_settings", o)
    t.set_editor_property("font", f)
    t.set_editor_property("shadow_offset", unreal.Vector2D(0, 8))
    t.set_editor_property("shadow_color_and_opacity", col("2B1A4D", .35))


async def widgets(bp):
    r = await call_tool(WSUB + "GetWidgets", widgetBlueprint=bp)
    return {w["widgetName"]: unreal.find_object(None, w["widget"]["refPath"]) for w in r["widgets"]}


async def empty_out(bp):
    # children first: what sits in a pill's slot survives its pill, and a new widget of that name then can't be found
    for w in reversed((await call_tool(WSUB + "GetWidgets", widgetBlueprint=bp))["widgets"]):
        if unreal.find_object(None, w["widget"]["refPath"]):
            await call_tool(WSUB + "RemoveWidget", widgetBlueprint=bp, widget=w["widget"])
    unreal.SystemLibrary.collect_garbage()


async def hook():
    """One WBP_ResultsScreen over everything else in WBP_MinigameHUD, and one line in its Tick."""
    path = B + "UI/WBP_MinigameHUD"
    bp = unreal.load_asset(path)
    have = await widgets(bp)
    if "Results" not in have:
        w = await _add(bp, cls(R + "WBP_ResultsScreen"), "Results", have["Root"])
        w.get_editor_property("slot").set_editor_property("layout_data", unreal.AnchorData(
            offsets=M(0, 0, 0, 0), anchors=unreal.Anchors(unreal.Vector2D(0, 0), unreal.Vector2D(1, 1)), alignment=unreal.Vector2D(0, 0)))
        w.set_visibility(unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        await comp(bp)
    r = await call_tool(DSL + ".Read", assetPath=path + ".WBP_MinigameHUD", scope="EventGraph/self.Tick")
    if "Results`" in r["dsl"]:
        return "hook", "already there"
    old = "(`self.DrawChampion` _asbp_minigame_gs)"
    assert r["dsl"].count(old) == 1, r["dsl"]
    e = await call_tool(DSL + ".Edit", assetPath=path + ".WBP_MinigameHUD", scope="EventGraph/self.Tick", revision=r.get("revision", ""),
                        edits=[dict(oldString=old, newString=old + "\n    (`" + R + "WBP_ResultsScreen.Feed` (`self.Results`) _asbp_minigame_pc _asbp_minigame_gs (`self.ResultPanel`) (`self.ModeTag`))")])
    c = await comp(bp)
    return "hook", str(e)[:900], str(c)[:600], "saved" if unreal.EditorAssetLibrary.save_asset(path, False) else "NOT SAVED"


NAMES = ("tag", "die", "row", "tile", "card", "shift", "screen")
ASSET = dict(zip(NAMES, ("WBP_SideTag", "WBP_ResultDie", "WBP_SideRow", "WBP_TieTile", "WBP_SideCard", "BP_ResultsShift", "WBP_ResultsScreen")))


async def step(n):
    name = ASSET[n]
    fresh = not unreal.EditorAssetLibrary.does_asset_exist(R + name)
    bp = await make(name)
    if fresh or MODE == "rebuild":
        if name.startswith("WBP"):
            await empty_out(bp)
        defaults = await globals()["build_" + n](bp) or {}
        try:
            await comp(bp)
        except Exception:               # the old graph's nodes have lost their widgets; finish() writes them anew
            pass
    else:
        defaults = {}
    out = await finish(bp, name)
    if defaults:
        cdo = unreal.get_default_object(bp.generated_class())
        for k, v in defaults.items():
            cdo.set_editor_property(k, v)
        unreal.EditorAssetLibrary.save_asset(R + name, False)
    return out


if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Stop Play In Editor first")
OUT = []
if MODE == "hook":
    OUT.append(await hook())
else:
    for n in ONLY or NAMES:
        try:
            OUT.append(await step(n))
        except Exception as e:
            OUT.append((n, "FAILED", str(e)[:1500], traceback.format_exc()[-700:]))
            break
OUT
