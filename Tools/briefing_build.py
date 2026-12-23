"""Builds UI/WBP_Briefing, the full-screen pre-minigame screen (concept A, "Split":
docs/ui-concepts/pre-minigame/concept-a-split.png).

Run in the editor's execute_python, outside Play In Editor (call_tool must be the script's own global):

    exec(open("G:/Documents/Projects/BallMania/Tools/briefing_build.py").read()); await build()

build() empties the widget's tree, makes it again, adds the variables and writes the graph from
Tools/briefing.dsl. BP_Minigame_PC creates the widget beside the other HUD widgets (see hook()).
"""
import unreal

UI = "/Game/BallMania/UI"
NAME = "WBP_Briefing"
STYLE = "/Game/BallMania/UI/Style/"
DSL = "G:/Documents/Projects/BallMania/Tools/briefing.dsl"
SUB = "UMGEditor.WidgetBlueprintEditorSubsystem."

INK = unreal.LinearColor(0.023, 0.01, 0.05, 1.0)
PINK = unreal.LinearColor(1.0, 0.043, 0.216, 1.0)
WHITE = unreal.LinearColor(1, 1, 1, 1)
CARD = unreal.LinearColor(0.955, 0.955, 1.0, 1.0)
BLUE = unreal.LinearColor(0.003, 0.231, 0.672, 1.0)
NAVY = unreal.LinearColor(0.023, 0.014, 0.076, 1.0)
GREEN = unreal.LinearColor(0.009, 0.445, 0.145, 1.0)
SOFT = unreal.LinearColor(0.10, 0.09, 0.22, 1.0)        # quiet text
GOLD = unreal.LinearColor(1.0, 0.896, 0.434, 1.0)        # #FFF3B0, the winner colour on the results mockup

RULE_SIZE = 25        # a 47 character rule fits on one line
RULE_GAP = 12

PILL = "/Game/BallMania/UI/Widgets/WBP_Pill.WBP_Pill_C"
PROMPT = "/Game/BallMania/UI/WBP_PromptLine.WBP_PromptLine_C"
HF = unreal.HorizontalAlignment
VF = unreal.VerticalAlignment


def _font(size):
    f = unreal.SlateFontInfo()
    f.set_editor_property("font_object", unreal.load_asset(STYLE + "F_Sticker"))
    f.set_editor_property("typeface_font_name", "Regular")
    f.set_editor_property("size", size)
    return f


def _text(w, text, size, colour):
    w.set_editor_property("text", unreal.Text(text))
    w.set_editor_property("font", _font(size))
    sc = unreal.SlateColor()
    sc.set_editor_property("specified_color", colour)
    w.set_editor_property("color_and_opacity", sc)


def _slot(w, h=None, v=None, pad=None, fill=None):
    s = w.get_editor_property("slot")
    if h is not None:
        s.set_editor_property("horizontal_alignment", h)
    if v is not None:
        s.set_editor_property("vertical_alignment", v)
    if pad is not None:
        s.set_editor_property("padding", unreal.Margin(*pad))
    if fill is not None:
        size = unreal.SlateChildSize()
        size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
        size.set_editor_property("value", fill)
        s.set_editor_property("size", size)
    return s


def _place(w, x, y, width, height):
    s = w.get_editor_property("slot")
    s.set_editor_property("layout_data", unreal.AnchorData(
        offsets=unreal.Margin(x, y, width, height),
        anchors=unreal.Anchors(unreal.Vector2D(0, 0), unreal.Vector2D(0, 0)),
        alignment=unreal.Vector2D(0, 0)))


async def _add(bp, cls, name, parent=None, var=True):
    r = await call_tool(SUB + "CreateAndAddWidget", widgetBlueprint=bp, widgetClass=cls,
                        widgetDisplayName=name, parentWidget=parent)
    w = unreal.find_object(None, r["widget"]["refPath"])
    if var:
        await call_tool(SUB + "ToggleWidgetAsVariable", widgetBlueprint=bp, widget=r["widget"], bIsVariable=True)
    return w


async def _pill(bp, name, parent, colour, padding, radius=0.0, var=True, centre=False):
    pill = await _add(bp, unreal.load_class(None, PILL), name, parent, var)
    if centre:
        pill.set_editor_property("ContentHAlign", HF.H_ALIGN_CENTER)
        pill.set_editor_property("ContentVAlign", VF.V_ALIGN_CENTER)
    pill.set_editor_property("Colour", colour)
    pill.set_editor_property("ContentPadding", unreal.Margin(*padding))
    pill.set_editor_property("CornerRadius", radius)
    return pill


async def _into(bp, cls, name, pill, var=True):
    r = await call_tool(SUB + "SetNamedSlotContent", widgetBlueprint=bp, slotName="Content", widgetClass=cls,
                        widgetName=name, hostWidget=pill)
    w = unreal.find_object(None, r["widget"]["refPath"])
    if var:
        await call_tool(SUB + "ToggleWidgetAsVariable", widgetBlueprint=bp, widget=r["widget"], bIsVariable=True)
    return w


async def _prompt(bp, name, parent, line, size, ink=INK):
    p = await _add(bp, unreal.load_class(None, PROMPT), name, parent)
    p.set_editor_property("Line", line)
    p.set_editor_property("FontSize", size)
    p.set_editor_property("Ink", ink)
    return p


def _bp():
    path = "%s/%s" % (UI, NAME)
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        f = unreal.WidgetBlueprintFactory()
        f.set_editor_property("parent_class", unreal.UserWidget)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, UI, unreal.WidgetBlueprint, f)
    return unreal.load_asset(path)


def _guard():
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Play In Editor is running: stop it before building the briefing widget")


async def tree():
    _guard()
    bp = _bp()
    info = await call_tool(SUB + "GetWidgets", widgetBlueprint=bp)
    for w in info["widgets"]:
        if w["parent"] is None and not w["bInherited"] and w["namedSlotHost"] is None:
            await call_tool(SUB + "RemoveWidget", widgetBlueprint=bp, widget=w["widget"])
    unreal.SystemLibrary.collect_garbage()

    root = await _add(bp, unreal.Overlay, "Root", var=False)
    root.set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    whole = await _add(bp, unreal.Overlay, "Whole", root)
    whole.set_visibility(unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    _slot(whole, HF.H_ALIGN_FILL, VF.V_ALIGN_FILL)

    blur = await _add(bp, unreal.BackgroundBlur, "Blur", whole, var=False)
    blur.set_editor_property("blur_strength", 9.0)
    _slot(blur, HF.H_ALIGN_FILL, VF.V_ALIGN_FILL)
    tint = await _add(bp, unreal.Image, "Tint", whole, var=False)
    tint.set_editor_property("color_and_opacity", unreal.LinearColor(0.16, 0.14, 0.38, 0.28))
    _slot(tint, HF.H_ALIGN_FILL, VF.V_ALIGN_FILL)

    # a 1920 x 1080 stage scaled to fit any window, so the layout below is in concept pixels
    fit = await _add(bp, unreal.ScaleBox, "Fit", whole, var=False)
    fit.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FIT)
    _slot(fit, HF.H_ALIGN_FILL, VF.V_ALIGN_FILL)
    box = await _add(bp, unreal.SizeBox, "StageBox", fit, var=False)
    box.set_width_override(1920)
    box.set_height_override(1080)
    stage = await _add(bp, unreal.CanvasPanel, "Stage", box, var=False)

    # left: the clip (the catalogue picture until a game has a recorded loop)
    clip = await _pill(bp, "ClipCard", stage, CARD, (24, 24, 24, 26), 40.0, var=False)
    _place(clip, 100, 104, 955, 657)
    clip.set_editor_property("ContentHAlign", HF.H_ALIGN_FILL)
    clip.set_editor_property("ContentVAlign", VF.V_ALIGN_FILL)
    cfit = await _into(bp, unreal.ScaleBox, "ClipFit", clip, var=False)
    cfit.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FILL)
    cfit.set_editor_property("clipping", unreal.WidgetClipping.CLIP_TO_BOUNDS)
    img = await _add(bp, unreal.Image, "ClipImage", cfit)
    b = unreal.SlateBrush()
    b.set_editor_property("image_size", unreal.Vector2D(1280, 720))
    b.set_editor_property("resource_object", unreal.load_asset(UI + "/Previews/T_Card_LightningRod"))
    img.set_editor_property("brush", b)

    # right: what the game is and how to play it
    info_card = await _pill(bp, "InfoCard", stage, CARD, (40, 42, 36, 40), 40.0, var=False)
    _place(info_card, 1080, 104, 741, 657)
    info_card.set_editor_property("ContentHAlign", HF.H_ALIGN_FILL)
    info_card.set_editor_property("ContentVAlign", VF.V_ALIGN_FILL)
    col = await _into(bp, unreal.VerticalBox, "InfoCol", info_card, var=False)
    pfit = await _add(bp, unreal.ScaleBox, "PillFit", col, var=False)       # mode, time and win rule on one row
    pfit.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FIT)
    pfit.set_editor_property("stretch_direction", unreal.StretchDirection.DOWN_ONLY)
    _slot(pfit, HF.H_ALIGN_LEFT)
    pills = await _add(bp, unreal.HorizontalBox, "PillRow", pfit, var=False)
    mode = await _pill(bp, "ModePill", pills, BLUE, (36, 15, 36, 13), centre=True)
    _slot(mode, pad=(0, 0, 14, 0))
    _text(await _into(bp, unreal.TextBlock, "ModeText", mode), "BOARD RACE", 26, WHITE)
    time = await _pill(bp, "TimePill", pills, NAVY, (32, 15, 32, 13), centre=True)
    _text(await _into(bp, unreal.TextBlock, "TimeText", time), "60 SEC", 26, WHITE)
    _slot(time, pad=(0, 0, 14, 0))
    win = await _pill(bp, "WinPill", pills, GOLD, (32, 15, 32, 13), centre=True)        # the definition's WinRule
    _text(await _into(bp, unreal.TextBlock, "WinText", win), "Last ball wins", 26, INK)

    tfit = await _add(bp, unreal.ScaleBox, "TitleFit", col, var=False)      # a long name shrinks to the card
    tfit.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FIT)
    tfit.set_editor_property("stretch_direction", unreal.StretchDirection.DOWN_ONLY)
    _slot(tfit, HF.H_ALIGN_LEFT, pad=(0, 12, 0, 2))
    title = await _add(bp, unreal.TextBlock, "Title", tfit)
    _text(title, "LIGHTNING ROD", 68, PINK)
    t = title.get_editor_property("render_transform")
    t.angle = -1.5
    title.set_editor_property("render_transform", t)

    # up to three rules, each its own block so a wrapped rule still reads as one
    for i, line in enumerate(("The higher you are, the faster you score.",
                              "When the bar fills, the highest ball is struck.", "Struck balls lose points.")):
        rule = await _add(bp, unreal.TextBlock, "Rule%d" % i, col)
        _text(rule, line, RULE_SIZE, INK)
        rule.set_editor_property("auto_wrap_text", True)
        _slot(rule, pad=(0, 4 if i == 0 else RULE_GAP, 0, 0))

    gap = await _add(bp, unreal.Spacer, "InfoGap", col, var=False)
    _slot(gap, fill=1.0)
    head = await _add(bp, unreal.TextBlock, "ControlsHead", col, var=False)
    _text(head, "CONTROLS", 28, BLUE)
    _slot(head, pad=(0, 6, 0, 10))
    # four cells, filled in order by DrawControls: a game that uses fewer actions leaves no holes
    for row, pair in enumerate((("Move", "Look"), ("Jump", "Boost"))):
        line = await _add(bp, unreal.HorizontalBox, "CtlRow%d" % row, col, var=False)
        _slot(line, pad=(0, 0, 0, 12 if row == 0 else 0))
        for i, label in enumerate(pair):
            p = await _prompt(bp, "Ctl%d" % (row * 2 + i), line, "{%s}   %s" % (label.lower(), label), 32)
            _slot(p, HF.H_ALIGN_LEFT, VF.V_ALIGN_CENTER, fill=1.0)

    # bottom: who is here, then the ready prompt (ready check on) or the host's start (ready check off)
    foot = await _pill(bp, "Footer", stage, CARD, (52, 0, 52, 6), 40.0, var=False)
    _place(foot, 100, 796, 1721, 215)
    foot.set_editor_property("ContentHAlign", HF.H_ALIGN_FILL)
    foot.set_editor_property("ContentVAlign", VF.V_ALIGN_FILL)
    stack = await _into(bp, unreal.Overlay, "FootStack", foot, var=False)

    ready = await _add(bp, unreal.HorizontalBox, "ReadyRow", stack)
    _slot(ready, HF.H_ALIGN_FILL, VF.V_ALIGN_FILL)
    count = await _add(bp, unreal.TextBlock, "ReadyCountText", ready)
    _text(count, "3 / 4 READY", 36, INK)
    _slot(count, v=VF.V_ALIGN_CENTER, pad=(0, 0, 36, 0))
    cap = await _add(bp, unreal.SizeBox, "StripCap", ready, var=False)      # 12 players: two rows of six, shrunk to fit
    cap.set_width_override(520)
    cap.set_height_override(140)
    _slot(cap, v=VF.V_ALIGN_CENTER, pad=(0, 26, 0, 0))    # the hats stand above the card
    sfit = await _add(bp, unreal.ScaleBox, "StripFit", cap, var=False)
    sfit.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FIT)
    sfit.set_editor_property("stretch_direction", unreal.StretchDirection.DOWN_ONLY)
    _slot(sfit, HF.H_ALIGN_LEFT, VF.V_ALIGN_CENTER)
    strip = await _add(bp, unreal.UniformGridPanel, "Strip", sfit)
    strip.set_editor_property("slot_padding", unreal.Margin(8, 2, 8, 2))
    sp = await _add(bp, unreal.Spacer, "ReadyGap", ready, var=False)
    _slot(sp, fill=1.0)
    rp = await _pill(bp, "ReadyPill", ready, GREEN, (46, 20, 50, 20), centre=True)
    _slot(rp, v=VF.V_ALIGN_CENTER, pad=(0, 0, 28, 0))
    rl = await _into(bp, unreal.load_class(None, PROMPT), "ReadyLine", rp)
    rl.set_editor_property("Line", "{ready}   Ready")
    rl.set_editor_property("FontSize", 34)
    rl.set_editor_property("Ink", WHITE)
    host = await _prompt(bp, "HostLine", ready, "{start}   Hold to start now", 24)
    _slot(host, v=VF.V_ALIGN_CENTER)
    wait = await _add(bp, unreal.TextBlock, "WaitText", ready)             # a guest, with the ready check off
    _text(wait, "Waiting for the host to start", 30, SOFT)
    _slot(wait, v=VF.V_ALIGN_CENTER)

    # on a rebuild the old graph's widget nodes are left unconnected, so it only compiles after graph()
    return "tree built"


VARS = (("StudioRef", "/Game/BallMania/Lobby/BP_BallStudio.BP_BallStudio_C"),
        ("ShownDef", "/Game/BallMania/Minigames/Core/BP_MinigameDefinition.BP_MinigameDefinition_C"),
        ("U0", "/Script/UMG.UserWidget"), ("U1", "/Script/UMG.UserWidget"), ("U2", "/Script/UMG.UserWidget"))


async def variables():
    _guard()
    bp = _bp()
    have = await call_tool("BlueprintToolsets.BlueprintToolset.ListVariables", blueprint=bp)
    have = [v["name"] for v in (have["variables"] if isinstance(have, dict) else have)]
    lib = unreal.BlueprintEditorLibrary
    for name, cls in VARS:
        if name not in have:
            lib.add_member_variable(bp, name, lib.get_object_reference_type(unreal.load_class(None, cls)))
    for name, kind in (("ReadyCount", "int"), ("bHasBoost", "bool"), ("bOff", "bool")):
        if name not in have:
            lib.add_member_variable(bp, name, lib.get_basic_type_by_name(kind))
    for name in ("RuleLines", "CtlLines"):
        if name not in have:
            lib.add_member_variable(bp, name, lib.get_array_type(lib.get_basic_type_by_name("string")))
    return "variables added"


async def graph():
    _guard()
    r = await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath="%s/%s" % (UI, NAME),
                        dsl=open(DSL, encoding="utf-8").read())
    bp = _bp()
    c = await call_tool(SUB + "CompileWidgetBlueprint", widgetBlueprint=bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    return str(r.get("warnings", "")) + " | " + str(c)


GM = "/Game/BallMania/Minigames/Core/BP_Minigame_GM"


async def manual_start():
    """With the ready check off the round no longer starts by itself once everyone has arrived: it waits for the
    host to hold start (BP_Minigame_PC.ReadyKeys calls StartMatch), so players have time to read the briefing."""
    _guard()
    scope = "EventGraph/CheckAutoStart"
    r = await call_tool("BlueprintToolsets.BlueprintDslToolset.Read", assetPath=GM, scope=scope)
    old = "(`self.StartMatch`)\n      (elif (> _returnvalue 0)"
    if r["dsl"].count(old) != 1:
        return "CheckAutoStart: the auto start was not found %d (already changed?)" % r["dsl"].count(old)
    e = await call_tool("BlueprintToolsets.BlueprintDslToolset.Edit", assetPath=GM, scope=scope, revision=r["revision"],
                        edits=[{"oldString": old, "newString": "_\n      (elif (> _returnvalue 0)"}])
    bp = unreal.load_asset(GM)
    c = await call_tool("BlueprintToolsets.BlueprintToolset.CompileBlueprint", blueprint=bp)
    return "manual start: %s %s saved %s\n%s" % (e["warnings"], c, unreal.EditorAssetLibrary.save_loaded_asset(bp), e["dsl"])


async def build():
    return [await tree(), await variables(), await graph()]
