"""Zombie Tag's role tags: a constant-screen-size pill over every ball (follow-up pass, 21 December 2026).

The overhead camera shows the whole graveyard when players spread out, so a 50 cm ball is only 20 to 26 px tall
at 1080p. The tag is drawn in screen space, so it stays the same size whatever the zoom:
  - your own ball: a yellow pill "YOU" with the yellow focus rim (green with the rim once you are a zombie);
  - other survivors: a pill in their ball colour with their ball name;
  - zombies: a green pill with the player's ball name, or "ZOMBIE" for the AI horde.
It replaces the shared name tag on Zombie Tag balls only (BP_ZT_Ball.MarkerLook hides NameTag).

Run in the editor's execute_python, outside Play In Editor:

    exec(open("G:/Documents/Projects/BallMania/Tools/zt_tag_build.py").read()); await build()

build() makes WBP_ZT_Tag (a WBP_Pill holding a TextBlock, plus a Show event) and adds the RoleTag widget component
to BP_ZT_Ball. The ball's graph (MarkerLook) is written separately; see docs/minigames/zombie-tag.md.
"""
exec(open("G:/Documents/Projects/BallMania/Tools/briefing_build.py").read())

UI = "/Game/BallMania/Minigames/ZombieTag"
NAME = "WBP_ZT_Tag"
BALL = "/Game/BallMania/Minigames/ZombieTag/BP_ZT_Ball"

TAG_GRAPH = '''(event `Show`
  (params (Label :type String) (Colour :type "LinearColor Structure") (Focus :type Boolean))
  ; one call per change of role, owner or name (BP_ZT_Ball.MarkerLook keeps a key)
  (`TextBlock.SetText` (`self.Text`) (`KismetTextLibrary.Conv_StringToText` Label))
  (`/Game/BallMania/UI/Widgets/WBP_Pill.SetColour` (`self.Tag`) Colour)
  (`/Game/BallMania/UI/Widgets/WBP_Pill.SetFocused` (`self.Tag`) Focus))
'''


def _outlined(size):
    f = _font(size)
    o = unreal.FontOutlineSettings()
    o.set_editor_property("outline_size", 2)
    o.set_editor_property("outline_color", INK)
    f.set_editor_property("outline_settings", o)
    return f


async def tag_tree():
    _guard()
    bp = _bp()
    info = await call_tool(SUB + "GetWidgets", widgetBlueprint=bp)
    for w in info["widgets"]:
        if w["parent"] is None and not w["bInherited"] and w["namedSlotHost"] is None:
            await call_tool(SUB + "RemoveWidget", widgetBlueprint=bp, widget=w["widget"])
    unreal.SystemLibrary.collect_garbage()
    pill = await _pill(bp, "Tag", None, WHITE, (14, 1, 14, 3), centre=True)
    # thin rims for a small tag (the pill's 8 / 11 hid most of the fill): white for others, yellow for your own ball,
    # so your tag stays green inside once you're a zombie
    pill.set_editor_property("RimWidth", 4.0)
    pill.set_editor_property("FocusRimWidth", 5.0)
    pill.set_editor_property("ShadowDrop", 3.0)
    text = await _into(bp, unreal.TextBlock, "Text", pill)
    _text(text, "YOU", 21, WHITE)
    text.set_editor_property("font", _outlined(21))
    # no compile here: on a rebuild the old Show graph points at the removed widgets until tag_graph rewrites it
    return bp.get_path_name()


async def tag_graph():
    bp = _bp()
    await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=bp.get_path_name().split(".")[0], dsl=TAG_GRAPH)
    await call_tool(SUB + "CompileWidgetBlueprint", widgetBlueprint={"refPath": bp.get_path_name()})
    unreal.EditorAssetLibrary.save_asset(bp.get_path_name().split(".")[0], only_if_is_dirty=False)


async def ball_component():
    """RoleTag on BP_ZT_Ball: screen space, drawn at its desired size, its bottom centre 62 cm over the ball."""
    _guard()
    bp = unreal.load_asset(BALL)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    have = {lib.get_object(lib.get_data(h)).get_name().replace("_GEN_VARIABLE", ""): h for h in handles
            if lib.get_object(lib.get_data(h))}
    if "RoleTag" not in have:
        params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.WidgetComponent,
                                              blueprint_context=bp)
        h, fail = sds.add_new_subobject(params)
        sds.rename_subobject(h, "RoleTag")
        handles = sds.k2_gather_subobject_data_for_blueprint(bp)
        have = {lib.get_object(lib.get_data(x)).get_name().replace("_GEN_VARIABLE", ""): x for x in handles
                if lib.get_object(lib.get_data(x))}
    c = lib.get_object(lib.get_data(have["RoleTag"]))
    c.set_editor_property("space", unreal.WidgetSpace.SCREEN)
    c.set_editor_property("widget_class", unreal.load_class(None, UI + "/" + NAME + "." + NAME + "_C"))
    c.set_editor_property("draw_at_desired_size", True)
    c.set_editor_property("pivot", unreal.Vector2D(0.5, 1.0))
    c.set_editor_property("relative_location", unreal.Vector(0, 0, 62))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(BALL, only_if_is_dirty=False)
    return str(c.get_editor_property("widget_class"))


async def build():
    return [await tag_tree(), await tag_graph(), await ball_component()]
