"""Builds the board HUD's widget tree (Board/UI/WBP_BoardHUD) in the sticker style. Run in the editor's
execute_python after board_setup.py has made the widget (call_tool must be the script's own global):

    exec(open("G:/Documents/Projects/BallMania/Tools/board_hud.py").read()); await build_board_hud()

After rebuilding, restore the generated graph before compilation. The old widget nodes lose their targets.

  Root        canvas; the graph collapses it outside play
  TopPill     a white WBP_Pill at the top: RoundText ("ROUND 3 / 12") and TurnText ("RED'S TURN", in the ball colour)
  PromptPill  a white WBP_Pill near the bottom holding Prompt, a WBP_PromptLine ("Press {jump} to roll!")
  Card        a sticker card on the left: TURN ORDER and OrderText, one line per player
  CalloutCap  the game mode's callouts (Shout: "+3 TOKENS", "MINIGAME TIME!"), as WBP_ScoreHUD shows them; the board
              has no Score module, so without this they were never seen
"""
import unreal

STYLE = "/Game/BallMania/UI/Style/"
PILL = "/Game/BallMania/UI/Widgets/WBP_Pill.WBP_Pill_C"
PROMPT = "/Game/BallMania/UI/WBP_PromptLine.WBP_PromptLine_C"
HUD_PATH = "/Game/BallMania/Board/UI/WBP_BoardHUD"
INK = unreal.LinearColor(0.023, 0.01, 0.05, 1.0)
PINK = unreal.LinearColor(1.0, 0.043, 0.216, 1.0)
WHITE = unreal.LinearColor(1, 1, 1, 1)
PAPER = unreal.LinearColor(0.955, 0.955, 1.0, 1.0)
WSUB = "UMGEditor.WidgetBlueprintEditorSubsystem."


def _font(size, outline=0, outline_colour=INK):
    f = unreal.SlateFontInfo()
    f.set_editor_property("font_object", unreal.load_asset(STYLE + "F_Sticker"))
    f.set_editor_property("typeface_font_name", "Regular")
    f.set_editor_property("size", size)
    o = unreal.FontOutlineSettings()
    o.set_editor_property("outline_size", outline)
    o.set_editor_property("outline_color", outline_colour)
    f.set_editor_property("outline_settings", o)
    return f


def _sticker(tex="T_Sticker_White", bottom=0.34):
    b = unreal.SlateBrush()
    b.set_editor_property("resource_object", unreal.load_asset(STYLE + tex))
    b.set_editor_property("draw_as", unreal.SlateBrushDrawType.BOX)
    b.set_editor_property("margin", unreal.Margin(0.34, 0.34, 0.34, bottom))
    return b


def _text(w, text, size, colour, outline=0, justify="Left", outline_colour=INK):
    w.set_editor_property("text", unreal.Text(text))
    w.set_editor_property("font", _font(size, outline, outline_colour))
    sc = unreal.SlateColor()
    sc.set_editor_property("specified_color", colour)
    w.set_editor_property("color_and_opacity", sc)
    w.set_editor_property("justification", getattr(unreal.TextJustify, justify.upper()))


def _angle(w, deg):
    t = w.get_editor_property("render_transform")
    t.angle = deg
    w.set_editor_property("render_transform", t)


def _anchor(w, x, y, ax, ay):
    s = w.get_editor_property("slot")
    s.set_editor_property("layout_data", unreal.AnchorData(
        offsets=unreal.Margin(0, 0, 0, 0), anchors=unreal.Anchors(unreal.Vector2D(x, y), unreal.Vector2D(x, y)),
        alignment=unreal.Vector2D(ax, ay)))
    s.set_editor_property("auto_size", True)


async def _clear(bp):
    info = await call_tool(WSUB + "GetWidgets", widgetBlueprint=bp)
    for w in info["widgets"]:
        if w["parent"] is None and w["widget"]["refPath"].endswith(".Root"):
            await call_tool(WSUB + "RemoveWidget", widgetBlueprint=bp, widget=w["widget"])
    # the removed widgets keep their names until collected: without this a rebuild's new TopRow resolved to the old one
    unreal.SystemLibrary.collect_garbage()


async def _add(bp, cls, name, parent=None, var=True):
    r = await call_tool(WSUB + "CreateAndAddWidget", widgetBlueprint=bp, widgetClass=cls, widgetDisplayName=name,
                        parentWidget=parent)
    w = unreal.find_object(None, r["widget"]["refPath"])
    if var:
        await call_tool(WSUB + "ToggleWidgetAsVariable", widgetBlueprint=bp, widget=r["widget"], bIsVariable=True)
    return w


async def _pill(bp, name, parent, colour, padding):
    pill = await _add(bp, unreal.load_class(None, PILL), name, parent)
    pill.set_editor_property("Colour", colour)
    pill.set_editor_property("ContentPadding", padding)
    pill.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
    return pill


async def _into_pill(bp, cls, name, pill, var=True):
    r = await call_tool(WSUB + "SetNamedSlotContent", widgetBlueprint=bp, slotName="Content", widgetClass=cls,
                        widgetName=name, hostWidget=pill)
    w = unreal.find_object(None, r["widget"]["refPath"])
    if var:
        await call_tool(WSUB + "ToggleWidgetAsVariable", widgetBlueprint=bp, widget=r["widget"], bIsVariable=True)
    return w


async def target_portrait(bp, root):
    box = await _add(bp, unreal.SizeBox, "TargetBox", root)
    _anchor(box, .42, .205, .5, .5)
    box.set_width_override(84)
    box.set_height_override(105)
    await _add(bp, unreal.Image, "TargetImage", box)
    box.set_visibility(unreal.SlateVisibility.COLLAPSED)


ROW_PATH = "/Game/BallMania/Board/UI/WBP_JarRow"
ROW_WIDTH, ROW_HEIGHT = 414, 66


def _rect(widget, x, y, width, height):
    slot = widget.get_editor_property("slot")
    slot.set_position(unreal.Vector2D(x, y))
    slot.set_size(unreal.Vector2D(width, height))


def shard_material():
    folder = "/Game/BallMania/Board/Materials"
    name = "M_ShardBadge"
    if unreal.EditorAssetLibrary.does_asset_exist(folder + "/" + name):
        return unreal.load_asset(folder + "/" + name)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_UI)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    lib = unreal.MaterialEditingLibrary
    uv = lib.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -700, 0)
    shape = """
        float2 p = Coord - 0.5;
        p.x += p.y * .18;
        float edge = min(.306-abs(p.x), min(.46-p.y-abs(p.x)*.53, .465+p.y-abs(p.x)*.94));
    """
    for i, (output, code) in enumerate([
        (unreal.MaterialProperty.MP_OPACITY_MASK, "return step(0,edge);"),
        (unreal.MaterialProperty.MP_EMISSIVE_COLOR, """
        float3 c = p.x > .072 ? float3(.58,.027,.008) : float3(1,.185,.014);
        if (p.y < -.12 + p.x*.25) c=float3(1,.64,.12);
        if (p.y > .2 - p.x*.6) c=float3(.79,.055,.008);
        if (p.x < -.08 && p.y < .085) c=float3(1,.87,.51);
        return edge < .072 ? float3(.023,.01,.05) : c;
        """)]):
        node = lib.create_material_expression(mat, unreal.MaterialExpressionCustom, -350, i*210)
        pin = unreal.CustomInput()
        pin.set_editor_property("input_name", "Coord")
        node.set_editor_property("inputs", [pin])
        node.set_editor_property("code", shape + code)
        assert lib.connect_material_expressions(uv, "", node, "Coord")
        assert lib.connect_material_property(node, "", output)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat, False)
    return mat


async def build_jar_row():
    if not unreal.EditorAssetLibrary.does_asset_exist(ROW_PATH):
        factory = unreal.WidgetBlueprintFactory()
        factory.set_editor_property("parent_class", unreal.UserWidget)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "WBP_JarRow", ROW_PATH.rsplit("/", 1)[0], unreal.WidgetBlueprint, factory)
    bp = unreal.load_asset(ROW_PATH)
    await _clear(bp)
    root = await _add(bp, unreal.CanvasPanel, "Root")
    gold = unreal.LinearColor(1, .57758, 0, 1)
    for name, fill, rim in (("Paper", PAPER, INK), ("Highlight", unreal.LinearColor(1, .89627, .43415, 1), gold)):
        pill = await _pill(bp, name, root, fill, unreal.Margin(0, 0, 0, 0))
        _rect(pill, 0, 0, ROW_WIDTH, ROW_HEIGHT)
        pill.set_editor_property("RimColour", rim)
        pill.set_editor_property("RimWidth", 4.0)
        pill.set_editor_property("ShadowDrop", 3.0)
    for name, size in (("DotEdge", 30), ("Dot", 23)):
        dot = await _add(bp, unreal.Image, name, root)
        _rect(dot, 40-size/2, 31-size/2, size, size)
        brush = unreal.SlateBrush()
        brush.set_editor_property("draw_as", unreal.SlateBrushDrawType.ROUNDED_BOX)
        dot.set_editor_property("brush", brush)
        dot.set_color_and_opacity(INK)
    for name,x,w in (("Label", 67, 161), ("Balance", 273, 53), ("Total", 365, 40)):
        fit = await _add(bp, unreal.ScaleBox, name + "Fit", root, False)
        _rect(fit, x, 6, w, 50)
        fit.set_editor_property("stretch_direction", unreal.StretchDirection.DOWN_ONLY)
        field = await _add(bp, unreal.TextBlock, name, fit)
        _text(field, "", 23, INK)
        field.get_editor_property("slot").set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_LEFT)
    shard = await _add(bp, unreal.Image, "Shard", root, False)
    _rect(shard, 232, 11, 38, 40)
    shard.set_brush_from_material(shard_material())
    cookie = await _add(bp, unreal.Image, "Cookie", root, False)
    _rect(cookie, 322, 13, 37, 37)
    cookie.set_brush_from_texture(unreal.load_asset(STYLE + "T_Cookie"))
    await call_tool(WSUB + "CompileWidgetBlueprint", widgetBlueprint=bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp, False)


TAG_PATH = "/Game/BallMania/Board/UI/WBP_ForkTag"


async def build_fork_tag():
    """The small pill by each fork arrow (BP_BoardForkArrows Tag0/Tag1, screen-space WidgetComponents): the way's
    name, the cookie and the spaces to the jar ("VENTS [cookie] 14"), or racing "12 TO THE TEMPLE". Two WBP_Pills as
    in WBP_JarRow: the paper one, and the yellow-rimmed Highlight shown over it for the highlighted way. The graph
    (SetTag) is Tools/board/src/WBP_ForkTag.bp. Run before board_setup.setup(): the arrows' defaults load this class.

        exec(open("G:/Documents/Projects/BallMania/Tools/board_hud.py").read()); await build_fork_tag()
    """
    if not unreal.EditorAssetLibrary.does_asset_exist(TAG_PATH):
        factory = unreal.WidgetBlueprintFactory()
        factory.set_editor_property("parent_class", unreal.UserWidget)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "WBP_ForkTag", TAG_PATH.rsplit("/", 1)[0], unreal.WidgetBlueprint, factory)
    bp = unreal.load_asset(TAG_PATH)
    await _clear(bp)
    root = await _add(bp, unreal.Overlay, "Root")
    gold = unreal.LinearColor(1, .57758, 0, 1)
    for name, fill, rim in (("Paper", PAPER, INK), ("Highlight", unreal.LinearColor(1, .89627, .43415, 1), gold)):
        pill = await _pill(bp, name, root, fill, unreal.Margin(0, 0, 0, 0))
        slot = pill.get_editor_property("slot")
        slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        slot.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        pill.set_editor_property("RimColour", rim)
        pill.set_editor_property("RimWidth", 4.0)
        pill.set_editor_property("ShadowDrop", 3.0)
    row = await _add(bp, unreal.HorizontalBox, "Row", root, False)
    row.get_editor_property("slot").set_editor_property("padding", unreal.Margin(22, 7, 24, 9))
    name = await _add(bp, unreal.TextBlock, "Name", row)
    _text(name, "VENTS", 23, INK)                         # the jar rows' size
    cookie = await _add(bp, unreal.Image, "Cookie", row)
    cookie.set_brush_from_texture(unreal.load_asset(STYLE + "T_Cookie"))
    cookie.set_desired_size_override(unreal.Vector2D(30, 30))
    number = await _add(bp, unreal.TextBlock, "Number", row)
    _text(number, "14", 23, INK)
    for w, pad in ((name, (0, 0, 10, 0)), (cookie, (0, 0, 6, 0)), (number, (0, 0, 0, 0))):
        s = w.get_editor_property("slot")
        s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
        s.set_editor_property("padding", unreal.Margin(*pad))
    await call_tool(WSUB + "CompileWidgetBlueprint", widgetBlueprint=bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp, False)


async def fork_tags(bp, root):
    """ForkTag0/1: the pills by the fork arrows (WBP_ForkTag), placed each frame at the arrow heads by the graph's
    ForkTags. Anchored top left and aligned on their bottom centre, so the render translation is the point."""
    tag_class = unreal.load_class(None, TAG_PATH + ".WBP_ForkTag_C")
    for i in (0, 1):
        tag = await _add(bp, tag_class, "ForkTag%d" % i, root)
        _anchor(tag, 0, 0, .5, 1)
        tag.set_visibility(unreal.SlateVisibility.COLLAPSED)


async def add_fork_tags():
    """Add only the two fork pills to an existing board HUD (no rebuild, so the graph keeps its references)."""
    bp = unreal.load_asset(HUD_PATH)
    root = unreal.find_object(None, bp.get_path_name().rsplit(".", 1)[0] + ".WBP_BoardHUD:WidgetTree.Root")
    if root is None:
        info = await call_tool(WSUB + "GetWidgets", widgetBlueprint=bp)
        ref = next(w["widget"] for w in info["widgets"] if w["widget"]["refPath"].endswith(".Root"))
        root = unreal.find_object(None, ref["refPath"])
    await fork_tags(bp, root)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    return "fork tags added"


async def build_board_hud():
    await build_jar_row()
    bp = unreal.load_asset(HUD_PATH)
    await _clear(bp)
    root = await _add(bp, unreal.CanvasPanel, "Root")
    root.set_visibility(unreal.SlateVisibility.COLLAPSED)

    top = await _pill(bp, "TopPill", root, PAPER, unreal.Margin(40, 8, 40, 10))
    _anchor(top, 0.5, 0.035, 0.5, 0.0)
    _angle(top, -1.5)
    row = await _into_pill(bp, unreal.HorizontalBox, "TopRow", top, var=False)
    rnd = await _add(bp, unreal.TextBlock, "RoundText", row)
    _text(rnd, "ROUND 1 / 9", 24, INK)
    s = rnd.get_editor_property("slot")
    s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    s.set_editor_property("padding", unreal.Margin(0, 0, 26, 0))
    turn = await _add(bp, unreal.TextBlock, "TurnText", row)
    _text(turn, "RED'S TURN", 36, PINK, outline=2)
    turn.get_editor_property("slot").set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)

    prompt_pill = await _pill(bp, "PromptPill", root, PAPER, unreal.Margin(44, 6, 44, 8))
    _anchor(prompt_pill, 0.5, 0.94, 0.5, 1.0)
    _angle(prompt_pill, 1.2)
    line = await _into_pill(bp, unreal.load_class(None, PROMPT), "Prompt", prompt_pill)
    line.set_editor_property("FontSize", 30)
    line.set_editor_property("Line", "Press {jump} to roll!")

    card = await _add(bp, unreal.Border, "Card", root)
    card.set_editor_property("background", _sticker())
    card.set_editor_property("padding", unreal.Margin(30, 20, 36, 30))
    _anchor(card, 0.015, 0.225, 0.0, 0.0)
    _angle(card, -1.5)
    col = await _add(bp, unreal.VerticalBox, "CardCol", card, var=False)
    table = await _add(bp, unreal.HorizontalBox, "OrderTable", col, False)
    names = await _add(bp, unreal.VerticalBox, "Names", table, False)
    title = await _add(bp, unreal.TextBlock, "OrderTitle", names)
    _text(title, "STANDINGS", 25, PINK)
    standings = await _add(bp, unreal.Overlay, "Standings", names, var=False)
    order = await _add(bp, unreal.TextBlock, "OrderText", standings)
    order.get_editor_property("slot").set_editor_property("padding", unreal.Margin(24, 0, 0, 0))
    for name, colour in (("GoldBadge", unreal.LinearColor(1, .59, .01, 1)),
                         ("SilverBadge", unreal.LinearColor(.44, .53, .69, 1))):
        box = await _add(bp, unreal.SizeBox, name, standings)
        box.set_width_override(19)
        box.set_height_override(19)
        box.get_editor_property("slot").set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_LEFT)
        box.get_editor_property("slot").set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_TOP)
        icon = await _add(bp, unreal.Image, name + "Icon", box, var=False)
        icon.set_brush_from_material(unreal.load_asset("/Game/BallMania/Board/Materials/M_DieBadge"))
        icon.set_color_and_opacity(colour)
        box.set_visibility(unreal.SlateVisibility.COLLAPSED)
    _text(order, "> RED   10 tokens   60 to go\n   BLUE   10 tokens   60 to go", 17, INK)
    order.set_editor_property("line_height_percentage", 1.15)

    rows = await _add(bp, unreal.CanvasPanel, "JarRows", root)
    _anchor(rows, .018, .118, 0, 0)
    row_class = unreal.load_class(None, ROW_PATH + ".WBP_JarRow_C")
    for i in range(12):
        item = await _add(bp, row_class, "Entry%d" % i, rows, False)
        _rect(item, 0, 0, ROW_WIDTH, ROW_HEIGHT)
        item.set_render_transform_pivot(unreal.Vector2D(0, .5))
        _angle(item, -.3 if i%2 else -.7)
    rows.set_visibility(unreal.SlateVisibility.COLLAPSED)

    counter = await _pill(bp, "Counter", root, PAPER, unreal.Margin(32, 4, 32, 10))
    _anchor(counter, 0.5, 0.775, 0.5, 0.5)
    _angle(counter, -4)
    stack = await _into_pill(bp, unreal.VerticalBox, "CountStack", counter, var=False)
    count = await _add(bp, unreal.TextBlock, "CountText", stack)
    _text(count, "6", 56, PINK, justify="Center")
    label = await _add(bp, unreal.TextBlock, "CountLabel", stack)
    _text(label, "SPACES LEFT", 17, INK, justify="Center")
    counter.set_visibility(unreal.SlateVisibility.COLLAPSED)
    pop = await _add(bp, unreal.TextBlock, "RollPop", root)
    _anchor(pop, 0.5, 0.64, 0.5, 0.5)
    _text(pop, "6", 108, PINK, outline=10, justify="Center", outline_colour=WHITE)
    pop.set_visibility(unreal.SlateVisibility.COLLAPSED)
    active = await _add(bp, unreal.TextBlock, "ActiveName", col)
    _text(active, "", 24, PINK, outline=2)
    # callouts: the same look and place as WBP_ScoreHUD's (pink, white outline, between the round and standings, shrunk to fit)
    cap = await _add(bp, unreal.SizeBox, "CalloutCap", root)
    cap.set_editor_property("override_max_desired_width", True)
    cap.set_editor_property("max_desired_width", 790.0)
    _anchor(cap, 0.53, 0.15, 0.5, 0.5)
    fit = await _add(bp, unreal.ScaleBox, "CalloutFit", cap, var=False)
    fit.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FIT)
    fit.set_editor_property("stretch_direction", unreal.StretchDirection.DOWN_ONLY)
    callout = await _add(bp, unreal.TextBlock, "CalloutText", fit)
    _text(callout, "MINIGAME TIME!", 43, PINK, outline=5, justify="Center", outline_colour=WHITE)
    callout.set_render_transform_pivot(unreal.Vector2D(0.5, 0.5))
    cap.set_visibility(unreal.SlateVisibility.COLLAPSED)
    await target_portrait(bp, root)
    await jar_card(bp, root)
    await fork_tags(bp, root)
    # Replacing a tree disconnects references even when the new names match.
    graph = unreal.Paths.project_dir() + "Tools/board/WBP_BoardHUD.bp"
    with open(graph, encoding="utf-8") as source:
        await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=HUD_PATH, dsl=source.read())
    await call_tool(WSUB + "CompileWidgetBlueprint", widgetBlueprint=bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    return "board HUD built"


async def jar_card(bp,root):
    import math
    card=await _add(bp,unreal.Border,"JarCard",root)
    _anchor(card,.5,.91,.5,1)
    card.set_editor_property("background",_sticker())
    card.set_editor_property("padding",unreal.Margin(36,16,36,24))
    _angle(card,-1)
    row=await _add(bp,unreal.HorizontalBox,"JarRow",card,False)
    col=await _add(bp,unreal.VerticalBox,"Offer",row,False)
    heading=await _add(bp,unreal.HorizontalBox,"OfferHeading",col,False)
    _text(await _add(bp,unreal.TextBlock,"OfferTitle",heading,False),"COOKIE JAR    ",28,PINK)
    coin=await _add(bp,unreal.SizeBox,"CostIcon",heading,False)
    coin.set_width_override(40)
    coin.set_height_override(40)
    icon=await _add(bp,unreal.Image,"ShardIcon",coin,False)
    icon.set_brush_from_material(shard_material())
    _text(await _add(bp,unreal.TextBlock,"PriceText",heading)," 15 SHARDS   HAVE 5",25,INK)
    choices=await _add(bp,unreal.HorizontalBox,"Choices",col,False)
    for key,colour in [("Open",unreal.LinearColor(1,.71,.05,1)),("Skip",unreal.LinearColor(.37,.82,1,1))]:
        pill=await _pill(bp,key+"Choice",choices,colour,unreal.Margin(26,6,26,9))
        prompt=await _into_pill(bp,unreal.load_class(None,PROMPT),key+"Key",pill)
        prompt.set_editor_property("FontSize",24)
        prompt.set_editor_property("Line","{jump} OPEN" if key=="Open" else "{prev} SKIP")
    clock=await _add(bp,unreal.SizeBox,"ClockSize",row,False)
    clock.set_width_override(108)
    clock.set_height_override(108)
    ring=await _add(bp,unreal.CanvasPanel,"JarClock",clock,False)
    for i in range(8):
        dot=await _add(bp,unreal.TextBlock,"Tick"+str(i),ring)
        _text(dot,"\u2022",22,PINK)
        _anchor(dot,.5+.38*math.sin(i*math.pi/4),.5-.38*math.cos(i*math.pi/4),.5,.5)
    secs=await _add(bp,unreal.TextBlock,"JarSeconds",ring)
    _anchor(secs,.5,.5,.5,.5)
    _text(secs,"8",28,INK)
    card.set_visibility(unreal.SlateVisibility.COLLAPSED)
