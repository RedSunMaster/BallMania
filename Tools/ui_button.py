"""Reusable sticker widgets: WBP_Button and WBP_Pill (/Game/BallMania/UI/Widgets).

Each is drawn by two Slate Rounded Box layers (BFL_UI.MakePillLayer: the rim, then the fill, each inset behind a
see-through outline so its edge is smoothed even when tilted), so its colours, size and rim are plain variables
on the placed widget and there is no texture at all. The shadow is a third layer, the same pill in ShadowColour
moved ShadowDrop units down, so it is always exactly the button's shape.

The widgets themselves were built by hand through the MCP tools (17 December 2026); their graphs are in the
Blueprints. This script holds the one-off conversion of old widgets, run in the editor after
exec(open(r"G:/Documents/Projects/BallMania/Tools/ui_button.py").read()):

Convert old pill buttons:             await convert("/Game/.../WBP_Menu")       (SizeBox > Button > TextBlock)
Convert old one-line strips:          await convert_strips("/Game/.../WBP_X", ["Name"])   (Border > one child)
See docs/unreal/editor-scripting.md, "Changing a widget's class by script", for what conversion has to take care of.
"""

# The old per-colour textures' fills (sRGB), for converting old buttons: the colour is read from the texture's name.
OLD_FILLS = {
    "Blue": (47, 123, 255), "Green": (23, 178, 106), "Orange": (255, 149, 0), "Pink": (255, 61, 127),
    "Purple": (139, 92, 246), "Slate": (69, 74, 92), "White": (250, 250, 255),
}
BUTTON = "/Game/BallMania/UI/Widgets/WBP_Button"


def linear(rgb, a=1.0):
    """An sRGB 0-255 colour as the LinearColor a colour picker shows it as."""
    import unreal
    f = [((c / 255.0 + 0.055) / 1.055) ** 2.4 if c / 255.0 > 0.04045 else c / 255.0 / 12.92 for c in rgb]
    return unreal.LinearColor(f[0], f[1], f[2], a)


def _old_colour(button):
    import re
    res = button.get_editor_property("widget_style").get_editor_property("normal").get_editor_property("resource_object")
    m = res and re.match(r"T_(?:Sticker|Pill\d*)_([A-Za-z]+)$", res.get_name())
    return m.group(1) if m and m.group(1) in OLD_FILLS else None


def _entries(dsl):
    """Split Blueprint DSL into its top-level entries (balanced brackets, strings and ; comments skipped)."""
    out, depth, start, i, n = [], 0, None, 0, len(dsl)
    while i < n:
        ch = dsl[i]
        if ch == '"':
            i += 1
            while i < n and dsl[i] != '"':
                i += 2 if dsl[i] == "\\" else 1
        elif ch == ";":
            while i < n and dsl[i] != "\n":
                i += 1
        elif ch == "(":
            if depth == 0:
                start = i
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                out.append(dsl[start:i + 1])
        i += 1
    return out


async def _rewrite(bp_path, fix):
    """Write back only the DSL entries `fix` changes (a whole-asset write drops comment boxes)."""
    dsl = (await call_tool("BlueprintToolsets.BlueprintDslToolset.Read", assetPath=bp_path))["dsl"]
    changed = [new for new in (fix(e) for e in _entries(dsl)) if new is not None]
    if changed:
        await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=bp_path, dsl="\n\n".join(changed))
    return len(changed)


async def convert(bp_path):
    """Swap every old pill button (SizeBox > Button > TextBlock, a per-colour texture) of a widget Blueprint for a
    WBP_Button with the same name, words, colour, size, tilt and slot. Click handlers carry over (the new widget's
    OnClicked matches); graph calls that set a label's text are moved to WBP_Button.SetLabel."""
    import re
    import unreal
    bp = unreal.load_asset(bp_path)
    ref = {"refPath": bp.get_path_name()}
    info = await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgets", widgetBlueprint=ref)
    found = []
    for w in info["widgets"]:
        o = unreal.find_object(None, w["widget"]["refPath"])
        if isinstance(o, unreal.Button) and isinstance(o.get_parent(), unreal.SizeBox) and _old_colour(o):
            box = o.get_parent()
            label = o.get_child_at(0) if o.get_children_count() else None
            slot = box.get_editor_property("slot")
            keep = {}
            for p in ("padding", "horizontal_alignment", "vertical_alignment", "size"):
                try:
                    keep[p] = slot.get_editor_property(p)
                except Exception:
                    pass
            found.append(dict(name=o.get_name(), box=box.get_path_name(), slot=keep,
                              label=label.get_name() if isinstance(label, unreal.TextBlock) else None,
                              text=label.get_editor_property("text") if isinstance(label, unreal.TextBlock) else unreal.Text(""),
                              size=label.get_editor_property("font").get_editor_property("size") if isinstance(label, unreal.TextBlock) else 34,
                              colour=_old_colour(o), tilt=box.get_editor_property("render_transform").angle,
                              # a hidden box hid its button: the button keeps that, or it shows up once the box goes
                              vis=box.get_editor_property("visibility"),
                              h=box.get_editor_property("height_override"), w=box.get_editor_property("width_override")))
    # 0. graph uses of a button's SizeBox (showing or hiding it) move to the button, which is a widget too
    boxes = {unreal.find_object(None, f["box"]).get_name(): f["name"] for f in found}
    box_ref = re.compile(r"\(`self\.(%s)`\)" % "|".join(map(re.escape, boxes)))

    def unbox(e):
        return box_ref.sub(lambda m: "(`self.%s`)" % boxes[m.group(1)], e) if box_ref.search(e) else None
    await _rewrite(bp_path, unbox)

    labels = {f["label"]: f["name"] for f in found if f["label"]}
    setter = re.compile(r"\(`TextBlock\.SetText` \(`self\.(%s)`\)" % "|".join(map(re.escape, labels)) if labels else r"(?!)")

    # 1. the label setters become no-ops while the widgets change (their nodes would be left broken), and the
    # click events go: one bound to Button.OnClicked is left bound to nothing when its widget changes class
    held = {}
    clicks = ["(event `self.%s.OnClicked`" % f["name"] for f in found]
    dsl = (await call_tool("BlueprintToolsets.BlueprintDslToolset.Read", assetPath=bp_path))["dsl"]
    click_entries = [e for e in _entries(dsl) if e.split("\n")[0] in clicks]
    if click_entries:
        await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=bp_path,
                        dsl="\n".join(e.split("\n")[0] + " :!delete)" for e in click_entries))

    def park(e):
        if not setter.search(e):
            return None
        held[e.split("\n")[0]] = e
        return _blank_setters(e, setter)
    await _rewrite(bp_path, park)

    # 2. the widgets
    for f in found:
        if f["label"]:
            lab = unreal.find_object(None, bp.get_path_name() + ":WidgetTree." + f["label"])
            await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.RemoveWidget", widgetBlueprint=ref,
                            widget={"refPath": lab.get_path_name()})
        old = unreal.find_object(None, bp.get_path_name() + ":WidgetTree." + f["name"])
        rep = await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.ReplaceWidgetWithTemplate", widgetBlueprint=ref,
                              widgetToReplace={"refPath": old.get_path_name()},
                              templateClass={"refPath": BUTTON + ".WBP_Button_C"})
        f["report"] = rep.get("missingReferencesWarning", "") if isinstance(rep, dict) else rep
        await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.ReplaceWidgetWithChild", widgetBlueprint=ref,
                        widgetToReplace={"refPath": f["box"]})
        new = unreal.find_object(None, bp.get_path_name() + ":WidgetTree." + f["name"])
        slot = new.get_editor_property("slot")
        for p, v in f["slot"].items():
            try:
                slot.set_editor_property(p, v)
            except Exception:
                pass
        new.set_editor_property("Label", f["text"])
        new.set_editor_property("Colour", linear(OLD_FILLS[f["colour"]]))
        new.set_editor_property("Height", f["h"])
        new.set_editor_property("Width", f["w"])
        new.set_editor_property("Tilt", f["tilt"])
        new.set_editor_property("FontSize", f["size"])
        new.set_editor_property("visibility", f["vis"])
        new.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))  # see convert_strips
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)

    # 3. the click events, now bound to WBP_Button.OnClicked, and the label setters, now on the buttons
    if click_entries:
        await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=bp_path,
                        dsl="\n\n".join(setter.sub(lambda m: "(`%s.SetLabel` (`self.%s`)" % (BUTTON, labels[m.group(1)]), e)
                                        for e in click_entries))

    def restore(e):
        orig = held.get(e.split("\n")[0])
        if orig is None:
            return None
        return setter.sub(lambda m: "(`%s.SetLabel` (`self.%s`)" % (BUTTON, labels[m.group(1)]), orig)
    await _rewrite(bp_path, restore)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    return [(f["name"], f["colour"], f["h"], f["w"], f["tilt"], f["report"]) for f in found]


PILL = "/Game/BallMania/UI/Widgets/WBP_Pill"


async def convert_strips(bp_path, names):
    """Swap one-line strips (a Border drawn with an old per-colour pill texture, holding one child) for WBP_Pill:
    same name, slot, tilt and visibility; the child moves into the pill's Content slot. The old texture had 3
    units of clear space above the pill and 9 below for its shadow, so the vertical padding loses 12 in all.
    Graph calls that only a Border has (SetBrushFromTexture, SetBrushColor) must be moved off first."""
    import unreal
    bp = unreal.load_asset(bp_path)
    ref = {"refPath": bp.get_path_name()}
    report = []
    for name in names:
        old = unreal.find_object(None, bp.get_path_name() + ":WidgetTree." + name)
        colour = _old_colour_brush(old.get_editor_property("background"))
        child = old.get_child_at(0)
        pad = old.get_editor_property("padding")
        vpad = max(0.0, (pad.top + pad.bottom - 12) / 2)
        keep = dict(rt=old.get_editor_property("render_transform"), vis=old.get_editor_property("visibility"),
                    ha=old.get_editor_property("horizontal_alignment"), va=old.get_editor_property("vertical_alignment"),
                    pad=unreal.Margin(pad.left, vpad, pad.right, vpad), child=child.get_name(),
                    child_class=child.get_class().get_path_name())
        # the child waits in the strip's parent while the strip changes class
        parent = old.get_parent()
        await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.MoveWidget", widgetBlueprint=ref,
                        widget={"refPath": child.get_path_name()}, newParent={"refPath": parent.get_path_name()},
                        childIndex=-1)
        await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.ReplaceWidgetWithTemplate", widgetBlueprint=ref,
                        widgetToReplace={"refPath": old.get_path_name()},
                        templateClass={"refPath": PILL + ".WBP_Pill_C"})
        new = unreal.find_object(None, bp.get_path_name() + ":WidgetTree." + name)
        await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.SetNamedSlotContent", widgetBlueprint=ref,
                        slotName="Content", widgetClass={"refPath": keep["child_class"]}, widgetName=keep["child"],
                        hostWidget={"refPath": new.get_path_name()})
        new.set_editor_property("render_transform", keep["rt"])
        new.set_editor_property("visibility", keep["vis"])
        # ReplaceWidgetWithTemplate copies same-named properties, so the Border's Padding lands on the
        # pill's own (outer) Padding and pads it from outside; it belongs inside, as ContentPadding
        new.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
        new.set_editor_property("ContentPadding", keep["pad"])
        new.set_editor_property("ContentHAlign", keep["ha"])
        new.set_editor_property("ContentVAlign", keep["va"])
        new.set_editor_property("Colour", linear(OLD_FILLS[colour or "White"]))
        report.append((name, colour, keep["child"], keep["pad"].to_tuple()))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    return report


def _old_colour_brush(brush):
    import re
    res = brush.get_editor_property("resource_object")
    m = res and re.match(r"T_(?:Sticker|Pill\d*)_([A-Za-z]+)$", res.get_name())
    return m.group(1) if m and m.group(1) in OLD_FILLS else None


def _blank_setters(entry, setter):
    """Replace each whole (TextBlock.SetText (self.XLabel) ...) statement in an entry with _ ."""
    out, i = [], 0
    for m in setter.finditer(entry):
        if m.start() < i:
            continue
        depth, j = 0, m.start()
        while True:
            if entry[j] == "(":
                depth += 1
            elif entry[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out.append(entry[i:m.start()] + "_")
        i = j + 1
    out.append(entry[i:])
    return "".join(out)

