"""Builds the board HUD's widget tree (Board/UI/WBP_BoardHUD) in the sticker style. Run in the editor's
execute_python after board_setup.py has made the widget (call_tool must be the script's own global):

    exec(open("G:/Documents/Projects/BallMania/Tools/board_hud.py").read()); await build_board_hud()

Then write its graph again (board_setup.write_graphs(["WBP_BoardHUD"])): a rebuild leaves the graph's widget nodes
unconnected even when the names stay (docs/unreal/editor-scripting.md).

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
        if w["parent"] is None and not w["bInherited"]:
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


async def build_board_hud():
    bp = unreal.load_asset(HUD_PATH)
    await _clear(bp)
    root = await _add(bp, unreal.CanvasPanel, "Root")
    root.set_visibility(unreal.SlateVisibility.HIT_TEST_INVISIBLE)

    top = await _pill(bp, "TopPill", root, PAPER, unreal.Margin(40, 8, 40, 10))
    _anchor(top, 0.5, 0.035, 0.5, 0.0)
    _angle(top, -1.5)
    row = await _into_pill(bp, unreal.HorizontalBox, "TopRow", top, var=False)
    rnd = await _add(bp, unreal.TextBlock, "RoundText", row)
    _text(rnd, "ROUND 1 / 12", 24, INK)
    s = rnd.get_editor_property("slot")
    s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    s.set_editor_property("padding", unreal.Margin(0, 0, 26, 0))
    turn = await _add(bp, unreal.TextBlock, "TurnText", row)
    _text(turn, "RED'S TURN", 36, PINK, outline=2)
    turn.get_editor_property("slot").set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)

    prompt_pill = await _pill(bp, "PromptPill", root, PAPER, unreal.Margin(44, 6, 44, 8))
    _anchor(prompt_pill, 0.5, 0.86, 0.5, 1.0)
    _angle(prompt_pill, 1.2)
    line = await _into_pill(bp, unreal.load_class(None, PROMPT), "Prompt", prompt_pill)
    line.set_editor_property("FontSize", 30)
    line.set_editor_property("Line", "Press {jump} to roll!")

    card = await _add(bp, unreal.Border, "Card", root)
    card.set_editor_property("background", _sticker())
    card.set_editor_property("padding", unreal.Margin(30, 20, 36, 30))
    _anchor(card, 0.015, 0.2, 0.0, 0.0)
    _angle(card, -1.5)
    col = await _add(bp, unreal.VerticalBox, "CardCol", card, var=False)
    title = await _add(bp, unreal.TextBlock, "OrderTitle", col)
    _text(title, "TURN ORDER", 28, PINK)
    order = await _add(bp, unreal.TextBlock, "OrderText", col)
    _text(order, "> RED   10 tokens   60 to go\n   BLUE   10 tokens   60 to go", 20, INK)
    order.set_editor_property("line_height_percentage", 1.15)

    # callouts: the same look and place as WBP_ScoreHUD's (pink, white outline, a quarter down, shrunk to fit)
    cap = await _add(bp, unreal.SizeBox, "CalloutCap", root)
    cap.set_editor_property("override_max_desired_width", True)
    cap.set_editor_property("max_desired_width", 1400.0)
    _anchor(cap, 0.5, 0.26, 0.5, 0.5)
    fit = await _add(bp, unreal.ScaleBox, "CalloutFit", cap, var=False)
    fit.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FIT)
    fit.set_editor_property("stretch_direction", unreal.StretchDirection.DOWN_ONLY)
    callout = await _add(bp, unreal.TextBlock, "CalloutText", fit)
    _text(callout, "MINIGAME TIME!", 72, PINK, outline=8, justify="Center", outline_colour=WHITE)
    callout.set_render_transform_pivot(unreal.Vector2D(0.5, 0.5))
    cap.set_visibility(unreal.SlateVisibility.COLLAPSED)
    await call_tool(WSUB + "CompileWidgetBlueprint", widgetBlueprint=bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    return "board HUD built"
