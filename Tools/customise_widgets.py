"""Builds the widget trees of the customise menu (WBP_LookTile and WBP_Customise) in the sticker style.

Run in the editor's execute_python (call_tool must be the script's own global):

    exec(open("G:/Documents/Projects/BallMania/Tools/customise_widgets.py").read()); await build_tile(); await build_menu()

Each build empties the widget's tree and makes it again. The graph's nodes for those widgets are left unconnected
even when the names stay, so rewrite the graph (Blueprint DSL) after a rebuild; see docs/customise.md.
"""
import unreal

CUST = "/Game/BallMania/Customise"
STYLE = "/Game/BallMania/UI/Style/"
INK = unreal.LinearColor(0.023, 0.01, 0.05, 1.0)          # dark ink text
PINK = unreal.LinearColor(1.0, 0.043, 0.216, 1.0)         # titles
WHITE = unreal.LinearColor(1, 1, 1, 1)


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


def _pill(tex, height):
    """A pill sticker (Tools/pill_stickers.py) for a one-line widget `height` high: half-circle ends at h/2."""
    b = unreal.SlateBrush()
    b.set_editor_property("resource_object", unreal.load_asset(STYLE + tex))
    b.set_editor_property("draw_as", unreal.SlateBrushDrawType.BOX)
    b.set_editor_property("margin", unreal.Margin(0.25, 0, 0.25, 0))
    b.set_editor_property("image_size", unreal.Vector2D(height * 2, height))
    return b


def _text(w, text, size, colour, outline=0, justify="Center", shadow=False):
    w.set_editor_property("text", unreal.Text(text))
    w.set_editor_property("font", _font(size, outline))
    sc = unreal.SlateColor()
    sc.set_editor_property("specified_color", colour)
    w.set_editor_property("color_and_opacity", sc)
    w.set_editor_property("justification", getattr(unreal.TextJustify, justify.upper()))
    if shadow:
        w.set_editor_property("shadow_offset", unreal.Vector2D(0, 3))
        w.set_editor_property("shadow_color_and_opacity", unreal.LinearColor(0.02, 0, 0.05, 0.35))


def _angle(w, deg):
    t = w.get_editor_property("render_transform")
    t.angle = deg
    w.set_editor_property("render_transform", t)


async def _clear(bp):
    info = await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgets", widgetBlueprint=bp)
    for w in info["widgets"]:
        if w["parent"] is None and not w["bInherited"]:
            await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.RemoveWidget", widgetBlueprint=bp,
                            widget=w["widget"])


async def _add(bp, cls, name, parent=None, var=True):
    r = await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.CreateAndAddWidget", widgetBlueprint=bp,
                        widgetClass=cls, widgetDisplayName=name, parentWidget=parent)
    w = unreal.find_object(None, r["widget"]["refPath"])
    if var:
        await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.ToggleWidgetAsVariable", widgetBlueprint=bp,
                        widget=r["widget"], bIsVariable=True)
    return w


def _bp(name):
    path = "%s/%s" % (CUST, name)
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        f = unreal.WidgetBlueprintFactory()
        f.set_editor_property("parent_class", unreal.UserWidget)
        tools.create_asset(name, CUST, unreal.WidgetBlueprint, f)
    return unreal.load_asset(path)


async def build_tile():
    """One square on the grid: a pink ring (the cursor), a sticker, a picture (a ball or a hat), a TAKEN label
    and a tick badge (equipped)."""
    bp = _bp("WBP_LookTile")
    await _clear(bp)
    box = await _add(bp, unreal.SizeBox, "Box")
    box.set_editor_property("width_override", 120)
    box.set_editor_property("height_override", 120)
    stack = await _add(bp, unreal.Overlay, "Stack", box)
    ring = await _add(bp, unreal.Image, "Ring", stack)
    ring.set_editor_property("brush", _sticker())
    ring.set_editor_property("color_and_opacity", unreal.LinearColor(1.0, 0.25, 0.55, 1.0))
    ring.set_visibility(unreal.SlateVisibility.HIDDEN)
    s = ring.get_editor_property("slot")
    s.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
    back = await _add(bp, unreal.Image, "Back", stack)
    back.set_editor_property("brush", _sticker())
    s = back.get_editor_property("slot")
    s.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
    s.set_editor_property("padding", unreal.Margin(7, 7, 7, 7))     # the ring shows round it
    pic = await _add(bp, unreal.Image, "Pic", stack)
    b = unreal.SlateBrush()
    b.set_editor_property("image_size", unreal.Vector2D(78, 78))
    pic.set_editor_property("brush", b)
    s = pic.get_editor_property("slot")
    s.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    s.set_editor_property("padding", unreal.Margin(7, 7, 10, 14))   # the sticker's white sits up and left
    taken = await _add(bp, unreal.TextBlock, "Taken", stack)
    _text(taken, "TAKEN", 22, WHITE, outline=3)
    _angle(taken, -14)
    taken.set_visibility(unreal.SlateVisibility.HIDDEN)
    s = taken.get_editor_property("slot")
    s.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    tick = await _add(bp, unreal.Image, "TickMark", stack)   # "Tick" would clash with the event
    b = unreal.SlateBrush()
    b.set_editor_property("resource_object", unreal.load_asset("/Game/BallMania/Lobby/T_Tick"))
    b.set_editor_property("image_size", unreal.Vector2D(42, 42))
    tick.set_editor_property("brush", b)
    tick.set_visibility(unreal.SlateVisibility.HIDDEN)
    tick.set_editor_property("render_transform", unreal.WidgetTransform(translation=unreal.Vector2D(8, -8)))
    s = tick.get_editor_property("slot")
    s.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_RIGHT)
    s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_TOP)
    await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.CompileWidgetBlueprint", widgetBlueprint=bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)


async def _tab(bp, row, i, label):
    tab = await _add(bp, unreal.Border, "Tab%d" % i, row)
    tab.set_editor_property("background", _sticker(bottom=0.42))
    tab.set_editor_property("padding", unreal.Margin(22, 10, 24, 18))
    tab.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    tab.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    s = tab.get_editor_property("slot")
    s.set_editor_property("padding", unreal.Margin(0, 0, 0 if i == 2 else 6, 0))
    s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_BOTTOM)
    fill = unreal.SlateChildSize()                            # every tab the same width, whatever its label
    fill.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
    fill.set_editor_property("value", 1.0)
    s.set_editor_property("size", fill)
    _angle(tab, (-2.5, 1.5, -1.0)[i])
    col = await _add(bp, unreal.VerticalBox, "TabCol%d" % i, tab, var=False)
    icon = await _add(bp, unreal.Image, "TabIcon%d" % i, col)
    b = unreal.SlateBrush()
    b.set_editor_property("image_size", unreal.Vector2D(64, 64))
    icon.set_editor_property("brush", b)
    icon.get_editor_property("slot").set_editor_property("horizontal_alignment",
                                                          unreal.HorizontalAlignment.H_ALIGN_CENTER)
    text = await _add(bp, unreal.TextBlock, "TabText%d" % i, col)
    _text(text, label, 22, INK)
    text.set_editor_property("justification", unreal.TextJustify.CENTER)
    text.set_editor_property("render_transform", unreal.WidgetTransform(translation=unreal.Vector2D(0, -2)))


async def _chip(bp, row, name, key, label):
    chip = await _add(bp, unreal.Border, name + "Chip", row)
    chip.set_editor_property("background", _pill("T_Pill_White", 72))      # 72 high, measured in play
    chip.set_editor_property("padding", unreal.Margin(44, 8, 44, 14))
    chip.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    chip.get_editor_property("slot").set_editor_property("padding", unreal.Margin(0, 0, 12, 0))
    h = await _add(bp, unreal.HorizontalBox, name + "Row", chip, var=False)
    keyline = await _add(bp, unreal.load_class(None, "/Game/BallMania/UI/WBP_PromptLine.WBP_PromptLine_C"),
                         name + "Key", h)
    keyline.set_editor_property("Line", key)
    keyline.set_editor_property("FontSize", 22)
    keyline.get_editor_property("slot").set_editor_property("vertical_alignment",
                                                             unreal.VerticalAlignment.V_ALIGN_CENTER)
    pic = await _add(bp, unreal.Image, name + "Pic", h)
    b = unreal.SlateBrush()
    b.set_editor_property("image_size", unreal.Vector2D(50, 50))
    pic.set_editor_property("brush", b)
    s = pic.get_editor_property("slot")
    s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    s.set_editor_property("padding", unreal.Margin(8, 0, 8, 0))
    t = await _add(bp, unreal.TextBlock, name + "Text", h)
    _text(t, label, 24, INK)
    t.get_editor_property("slot").set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    t.set_editor_property("render_transform", unreal.WidgetTransform(translation=unreal.Vector2D(0, -2)))


async def build_menu():
    """Tabs over a sticker card with the grid; the ball shows on the left, in the world."""
    bp = _bp("WBP_Customise")
    await _clear(bp)
    root = await _add(bp, unreal.CanvasPanel, "Root", var=False)
    root.set_visibility(unreal.SlateVisibility.VISIBLE)      # catches clicks off the card: drag to turn the ball
    menu = await _add(bp, unreal.VerticalBox, "Menu", root)
    s = menu.get_editor_property("slot")
    s.set_editor_property("layout_data", unreal.AnchorData(
        offsets=unreal.Margin(0, 0, 0, 0), anchors=unreal.Anchors(unreal.Vector2D(0.7, 0.47), unreal.Vector2D(0.7, 0.47)),
        alignment=unreal.Vector2D(0.5, 0.5)))
    s.set_editor_property("auto_size", True)
    _angle(menu, 1.2)
    tabs = await _add(bp, unreal.HorizontalBox, "TabRow", menu)
    tabs.get_editor_property("slot").set_editor_property("padding", unreal.Margin(26, 0, 26, -10))
    for i, label in enumerate(("COLOUR", "PATTERN", "HAT")):
        await _tab(bp, tabs, i, label)
    card = await _add(bp, unreal.Border, "Card", menu)
    card.set_editor_property("background", _sticker())
    card.set_editor_property("padding", unreal.Margin(40, 24, 44, 40))
    card.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    col = await _add(bp, unreal.VerticalBox, "CardCol", card, var=False)
    title = await _add(bp, unreal.TextBlock, "Title", col)
    _text(title, "COLOUR", 52, PINK)
    title.get_editor_property("slot").set_editor_property("horizontal_alignment",
                                                           unreal.HorizontalAlignment.H_ALIGN_CENTER)
    chips = await _add(bp, unreal.HorizontalBox, "SlotRow", col)
    s = chips.get_editor_property("slot")
    s.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    s.set_editor_property("padding", unreal.Margin(0, 4, 0, 10))
    await _chip(bp, chips, "Primary", "{primary}", "MAIN")
    await _chip(bp, chips, "Secondary", "{secondary}", "TRIM")
    grid = await _add(bp, unreal.UniformGridPanel, "Grid", col)
    grid.set_editor_property("slot_padding", unreal.Margin(5, 5, 5, 5))
    grid.get_editor_property("slot").set_editor_property("horizontal_alignment",
                                                          unreal.HorizontalAlignment.H_ALIGN_CENTER)
    name = await _add(bp, unreal.TextBlock, "ItemName", col)
    _text(name, "RED", 32, INK)
    name.get_editor_property("slot").set_editor_property("padding", unreal.Margin(0, 10, 0, 6))
    done = await _add(bp, unreal.Border, "Done", col)
    done.set_editor_property("background", _pill("T_Pill_Green", 69))      # 69 high, measured in play
    done.set_editor_property("padding", unreal.Margin(42, 8, 42, 15))
    done.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    done.get_editor_property("slot").set_editor_property("horizontal_alignment",
                                                          unreal.HorizontalAlignment.H_ALIGN_CENTER)
    _angle(done, -2.0)
    dt = await _add(bp, unreal.TextBlock, "DoneText", done)
    _text(dt, "DONE", 30, WHITE, shadow=True)
    hints = await _add(bp, unreal.load_class(None, "/Game/BallMania/UI/WBP_PromptLine.WBP_PromptLine_C"), "Hints",
                       root)
    s = hints.get_editor_property("slot")
    s.set_editor_property("layout_data", unreal.AnchorData(
        offsets=unreal.Margin(0, 0, 0, 0), anchors=unreal.Anchors(unreal.Vector2D(0.5, 0.95), unreal.Vector2D(0.5, 0.95)),
        alignment=unreal.Vector2D(0.5, 1.0)))
    s.set_editor_property("auto_size", True)
    hints.set_editor_property("FontSize", 26)
    hints.set_editor_property("Ink", WHITE)
    hints.set_editor_property("OutlineSize", 3)
    hints.set_editor_property("Line", "{tabprev}{tabnext} TABS     {move} MOVE     {select} EQUIP     {spin} SPIN     {back} DONE")
    await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.CompileWidgetBlueprint", widgetBlueprint=bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
