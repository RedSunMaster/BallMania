"""The editor half of Tools/hud_frame.py, which see. MODE and FORCE are put in front of it. Not run by itself.

The layouts below are only the starting point: since 23 December 2026 the Designer layout of each widget is the truth, and
nothing here touches a widget that exists unless MODE is "rebuild" and FORCE is on. Units are 1920 x 1080 design pixels.

No fixed sizes: a part is as big as its content plus padding. Things with no size of their own (bar, ring, dots,
portraits) take it from the text beside them: TextSize times an Ems variable. Numbers that tick sit on hidden text with
the widest digits (_steady), so the pill doesn't jitter. The only caps are where long words wrap or end in dots.
"""
import hashlib, os
import unreal

exec(open("G:/Documents/Projects/BallMania/Tools/board_hud.py", encoding="utf-8").read())   # _add, _pill, _text, ...

B = "/Game/BallMania/"
W = B + "UI/Widgets/"
SRC = "G:/Documents/Projects/BallMania/Tools/hud/"
BT = "BlueprintToolsets.BlueprintToolset"
SHORT = {"PC": B + "Minigames/Core/BP_Minigame_PC", "GS": B + "Minigames/Core/BP_Minigame_GS", "PS": B + "Minigames/Core/BP_Minigame_PS",
         "DEF": B + "Minigames/Core/BP_MinigameDefinition", "PB": B + "Core/Engine/BP_PlayerController_Base",
         "ROW": W + "WBP_HudScoreRow", "METER": W + "WBP_HudMeter", "FEED": W + "WBP_HudFeedLine", "RING": W + "WBP_HudRing", "PILL": W + "WBP_Pill",
         "BADGE": W + "WBP_Badge", "UI": W + "BFL_UI", "PROMPT": B + "UI/WBP_PromptLine", "SEG": B + "UI/WBP_PromptSeg", "STUDIO": B + "Lobby/BP_BallStudio",
         "CHAR": B + "Core/Characters/BP_Character", "KM": "KismetMathLibrary", "KS": "KismetStringLibrary", "KA": "KismetArrayLibrary", "SYS": "KismetSystemLibrary", "TXT": "KismetTextLibrary"}
GOLD = unreal.LinearColor(1.0, 0.72, 0.06, 1)
SLATE = unreal.LinearColor(0.35, 0.37, 0.45, 1)
SUN = unreal.LinearColor(1.0, 0.66, 0.02, 1)
BLUE = unreal.LinearColor(0.016, 0.22, 0.89, 1)
CLEAR = unreal.LinearColor(0, 0, 0, 0)
S, I, F, BO = "String", "Integer", "Float (double-precision)", "Boolean"
COL = "LinearColor Structure"
VARS = {
    "WBP_HudMeter": [(n, F, 1) for n in ("TextSize", "BarEms", "BarHighEms", "EndEms", "EndRest", "Percent", "UrgentFrom", "UrgentBeats", "DrainSeconds")]
                    + [(n, COL, 1) for n in ("TrackColour", "FillColour", "UrgentColour", "FlashColour", "EndColour", "EndUrgentColour")]
                    + [("EndIcon", "Texture2D Object Reference", 1), ("MaxEnds", I, 1), ("Tag", S, 0), ("SeenCount", I, 0), ("EndsShown", I, 0), ("Locked", BO, 0)]
                    + [(n, F, 0) for n in ("Shown", "Beat", "Urge", "Flash", "FlashAt", "EndScale")],
    "WBP_HudRing": [(n, F, 1) for n in ("TextSize", "Ems", "Fraction")] + [(n, COL, 1) for n in ("Colour", "ChargingColour", "TrackColour", "LockedColour")] + [("bLocked", BO, 0)]
                   + [(n, F, 0) for n in ("ReadyAt", "Pulse")],
    "WBP_HudFeedLine": [("TextSize", F, 1), ("DotEms", F, 1)],
    "WBP_HudScoreRow": [("TextSize", F, 1), ("PicEms", F, 1), ("DotEms", F, 1), ("HighlightColour", COL, 1), ("SeenBall", I, 0), ("bPortrait", BO, 0), ("SeenName", S, 0), ("NameCap", F, 0), ("NameLen", I, 0), ("NameRoom", F, 0), ("SeenMine", BO, 0)],
    "WBP_HudFrame": [(n, F, 0) for n in ("Now", "PhaseAt", "PromptsAt", "NextBoard", "AlertAt", "AlertUntil", "AlertScale", "PromptAlpha",
                                          "BoostPct", "MarkerUntil", "ValueFrom", "ValueAge", "PlaceSince", "OwnBoostPct", "LabelY", "NoBallAt", "Fit")]
                    + [(n, I, 0) for n in ("SeenPhase", "LastCallout", "LastPts", "MyBall", "MyPts", "MyPos", "Higher", "Total", "WindowAt", "RowAt",
                                           "PlaceShown", "LeftCount", "AlertPri", "NextAt", "DevRows", "DevBolts", "DevExtra", "ScoreLen",
                                           "BoardMode", "Board", "AliveCount", "RowCap", "NoteAt", "SeenPlace", "ShownPlace", "BallBoost")]
                    + [(n, BO, 0) for n in ("InPlay", "InCount", "InFinale", "MeterOn", "AlertOn", "HasBoost", "BallSeen", "MarkerOn", "bScored", "bOwnBoost",
                                            "OwnBoostLocked", "OwnBoostHidden", "HeldUrgent", "HeldFirst", "bOwnLeft", "bNoOutAlert", "GoHold", "Watching", "StillIn", "RingLocked", "RingHidden", "DraftOn")]
                    + [(n, S, 0) for n in ("TitleOverride", "WinOverride", "AlertText0", "AlertShown", "HeldText", "MoveWord",
                                           "JumpWord", "BoostWord", "MoveLabel", "JumpLabel", "BoostLabel", "ControlSig", "SeenSig", "StatusShown", "RankWide", "ScoreWide", "StatusWide0",
                                           "NoteWide", "CellText", "PlaceWord", "WatchWord", "BallWord")]
                    + [(n, COL, 0) for n in ("AlertCol", "HeldCol", "CellCol")]
                    + [(n, "Vector2D Structure", 0) for n in ("BallAt", "MarkerAt")]
                    + [(n, "[]Integer", 0) for n in ("Balls", "Pts", "Above", "SBalls", "SPts", "SRank", "QPri", "Keys", "OutSeen", "NoteBalls")]
                    + [(n, "[]Boolean", 0) for n in ("Outs", "SOuts")]
                    + [(n, "[]String", 0) for n in ("QText", "FText", "Notes")] + [(n, "[]" + F, 0) for n in ("QSecs", "FAt")]
                    + [(n, "[]" + COL, 0) for n in ("QCol", "FCol", "Colours", "NoteCols")],
}
# what Richard may want to change without opening a graph: Class Defaults of WBP_HudFrame, by category. (type, value, what it does)
KNOBS = {"WBP_HudFrame": {
    "HUD Timings": dict(
        TitleSeconds=(F, 4.0, "How long the small title stands beside the clock after GO, in seconds."),
        TitleMaxLetters=(I, 20, "A game name longer than this has no small title beside the clock: it would run into the score card."),
        PromptSeconds=(F, 6.5, "How long the move and jump prompts stay before they fade. They return when an action or the input device changes."),
        PromptFade=(F, 0.5, "How long the prompts take to fade out."),
        GoSeconds=(F, 1.3, "How long after GO alerts wait, so that they don't cover the big GO!. Nothing is lost: they queue."),
        WatchAfter=(F, 6.0, "A player still in the game but without a ball for this long counts as watching. Longer than any game takes to give a ball back."),
        AlertSeconds=(F, 2.0, "How long a game's shout and YOU'RE OUT stay up. A game that calls PushAlert gives its own time."),
        FeedSeconds=(F, 4.5, "How long a line stays in the feed."),
        FeedFade=(F, 0.6, "How much of that time it spends fading out."),
        MarkerSeconds=(F, 4.0, "How long YOU floats over your ball at the start."),
        MarkerDelay=(F, 1.4, "When it comes, in seconds after GO: once the big GO! has left the middle of the screen."),
        ValueSeconds=(F, 0.8, "How long +N stays beside your ball.")),
    "HUD Narrow Screens": dict(
        FullWidth=(F, 1920.0, "The UI width from which the zones are full size. A narrower screen shrinks them all by its share of it.")),
    "HUD Scores": dict(
        MaxRows=(I, 6, "Most rows on the card (3 to 12). With more players it shows the leader, a gap, then you and your nearest rivals."),
        NameMaxWidth=(F, 230.0, "A longer name ends in dots, on one line; (YOU) counts too. In 1920 x 1080 pixels."),
        FeedLines=(I, 3, "Most lines in the feed at once (1 to 5).")),
    "HUD Words": dict(
        PointsTitle=(S, "SCORES", "Card title when it counts points."),
        PlayersTitle=(S, "PLAYERS", "Card title in an elimination game."),
        PlacesTitle=(S, "PLACES", "Card title when the game keeps live places, such as a race."),
        OutCell=(S, "OUT", "End of the row of a player who is out."),
        OutWords=(S, "IS OUT", "What the feed says after the name of a player who goes out. A game can change it with SetOutWords."),
        MyOutWords=(S, "YOU'RE OUT!", "The alert for the player it happens to."),
        LeftWord=(S, "LEFT", "After the number of players still in, top right."),
        WatchingWord=(S, "WATCHING ", "Before the name of the ball a spectator is following. Keep the space at the end."),
        OverviewWord=(S, "OVERVIEW", "While a spectator looks at the whole arena.")),
    "HUD World Labels": dict(
        MarkerLift=(F, 70.0, "How far over your ball YOU floats, in world units. Negative puts it under the ball. A game can change it with SetMarkerLift."),
        AlertReserve=(F, 276.0, "Labels in the world stay at least this far below the top edge of ZoneTop, so they never cover the clock, the meter or an alert."),
        AlertHalfWidth=(F, 480.0, "How far to each side of ZoneTop's middle that holds: half an alert and half a label."),
        LabelHeight=(F, 90.0, "The height allowed for one label in the world."),
        BallClear=(F, 190.0, "How far to the side a label moves to leave your own ball clear.")),
    "HUD Preview": dict(
        PreviewMoment=(I, 0, "What the Designer shows, never the game: 0 in play, 1 the countdown, 2 out and watching. Compile to refresh.")),
    "HUD Colours": dict(
        Pink=(COL, PINK, "Alerts, and the clock in its last ten seconds."),
        PinkSoft=(COL, unreal.LinearColor(1, 0.36, 0.52, 1), "Spare."),
        Ink=(COL, INK, "Text on white."),
        Gold=(COL, GOLD, "First place, and +N."),
        Paper=(COL, PAPER, "The place pill when you aren't first.")),
}}


async def make(name):
    path = W + name
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        factory = unreal.WidgetBlueprintFactory()
        factory.set_editor_property("parent_class", unreal.UserWidget)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, W[:-1], unreal.WidgetBlueprint, factory)
    bp = unreal.load_asset(path)
    ref = {"refPath": path + "." + name}
    have = await call_tool(BT + ".ListVariables", blueprint=ref)
    have = {v["name"] for v in (have if not isinstance(have, dict) else have["variables"])}
    for var, typ, edit in VARS[name]:
        if var not in have:
            opts = {"containerType": "Array"} if typ.startswith("[]") else {}
            await call_tool(BT + ".AddVariable", blueprint=ref, variableName=var, typeName=typ.replace("[]", ""), options=opts)
        if edit:
            await call_tool(BT + ".SetVariableInstanceEditable", blueprint=ref, variableName=var, bInstanceEditable=True)
    new = []
    for cat, knobs in KNOBS.get(name, {}).items():
        for var, (typ, value, tip) in knobs.items():
            if var not in have:
                await call_tool(BT + ".AddVariable", blueprint=ref, variableName=var, typeName=typ, options={})
                new.append((var, value))
            await call_tool(BT + ".SetVariableInstanceEditable", blueprint=ref, variableName=var, bInstanceEditable=True)
            await call_tool(BT + ".SetVariableCategory", blueprint=ref, variableName=var, category=cat)
            await call_tool(BT + ".SetVariableTooltip", blueprint=ref, variableName=var, tooltip=tip)
    if name in KNOBS:
        for var, typ, edit in VARS[name]:
            await call_tool(BT + ".SetVariableCategory", blueprint=ref, variableName=var, category="Workings (set by the graph)")
        for fn in ("ActionLabel", "TopFloor", "KeepClear", "BallColour"):
            if not unreal.find_object(None, ref["refPath"] + ":" + fn):
                await call_tool(BT + ".AddFunctionGraph", blueprint=ref, graphName=fn)
    if new:                             # a value that exists is Richard's: only a new variable gets one here
        await call_tool(WSUB + "CompileWidgetBlueprint", widgetBlueprint=bp)
        cdo = unreal.get_default_object(bp.generated_class())
        for var, value in new:
            cdo.set_editor_property(var, value)
    return bp


async def widgets(bp):
    """Every widget in the layout, by name."""
    r = await call_tool(WSUB + "GetWidgets", widgetBlueprint=bp)
    return {w["widgetName"]: unreal.find_object(None, w["widget"]["refPath"]) for w in r["widgets"]}


async def graph_text(name):
    r = await call_tool("BlueprintToolsets.BlueprintDslToolset.Read", assetPath=W + name + "." + name)
    return r["dsl"]


def stamp(name, text=None):
    """The graph as this script last left it, so that a later run sees a change made by hand in the editor."""
    path = SRC + "written/" + name + ".txt"
    if text is None:
        return open(path, encoding="utf-8").read() if os.path.exists(path) else None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write(text)


async def finish(bp, name, defaults=None):
    text = open(SRC + name + ".bp", encoding="utf-8").read()
    for k in sorted(SHORT, key=len, reverse=True):
        text = text.replace("@" + k + ".", SHORT[k] + ".").replace("@" + k + "`", SHORT[k] + "`").replace("@" + k + " ", SHORT[k] + " ")
    last = stamp(name)
    if last and not FORCE and last != await graph_text(name):
        raise RuntimeError(name + "'s graph was changed in the editor since this script last wrote it (Tools/hud/written/). Put the "
                           "change into Tools/hud/" + name + ".bp, then run again with --force.")
    r = await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=W + name, dsl=text)
    c = await call_tool(WSUB + "CompileWidgetBlueprint", widgetBlueprint=bp)
    cdo = unreal.get_default_object(bp.generated_class())
    for k, v in (defaults or {}).items():
        cdo.set_editor_property(k, v)
    await call_tool(WSUB + "CompileWidgetBlueprint", widgetBlueprint=bp)
    saved = unreal.EditorAssetLibrary.save_asset(W + name, False) if not NOSAVE else False      # False when another open editor holds the file
    stamp(name, await graph_text(name))
    return name, [w for w in r["warnings"]], str(c)[:600], "saved" if saved else "NOT SAVED: is it open in another editor?"


async def wipe(name):
    bp = unreal.load_asset(W + name)
    await _clear(bp)
    return bp


def _slot(w, **kw):
    s = w.get_editor_property("slot")
    for k, v in kw.items():
        s.set_editor_property(k, v)


VC = dict(vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
HC = dict(horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_CENTER)
HL = dict(horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_LEFT)
HR = dict(horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_RIGHT)
HF = dict(horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_FILL)
VF = dict(vertical_alignment=unreal.VerticalAlignment.V_ALIGN_FILL)


def cls(name):
    return unreal.load_class(None, W + name + "." + name + "_C")


def pad(h, v, size=0):
    """A pill's padding, the same above and below: the font's capitals sit in the middle of its line, and the pill's
    shadow takes no room, so anything uneven pushes the words off centre. The one correction the font needs is here:
    from size 30 up its line rounds to 1 px too high (measured in 1080p captures)."""
    drop = 1 if size >= 30 else 0
    return unreal.Margin(h, v + drop, h, v - drop)


# where long words wrap, in design pixels: only what would otherwise run into the middle of the screen or off it
WRAP = {"LineText": 460, "AlertText": 700, "RoleText": 420}   # a feed line, an alert, the player's own card


def _wrap(t):
    t.set_editor_property("wrap_text_at", float(WRAP[t.get_name()]))
    t.set_editor_property("wrapping_policy", unreal.TextWrappingPolicy.ALLOW_PER_CHARACTER_WRAPPING)


def _em(image, text_size, ems):
    """An image as big as so many times the text it belongs to."""
    brush = image.get_editor_property("brush")
    brush.set_editor_property("image_size", unreal.DeprecateSlateVector2D(text_size * ems, text_size * ems))
    image.set_editor_property("brush", brush)


async def _steady(bp, name, over, words, widest, size, colour, justify="Center", **kw):
    """Text that changes as it is read (a clock, a score) over hidden text with the widest digits it is likely to show.
    It holds the width still, and longer words still grow it."""
    align = getattr(unreal.HorizontalAlignment, "H_ALIGN_" + justify.upper())
    for n, w in ((name.replace("Text", "Wide"), widest), (name, words)):
        t = await _add(bp, unreal.TextBlock, n, over)
        _text(t, w, size, colour, justify=justify, **kw)
        _slot(t, horizontal_alignment=align, **VC)
        if w is widest:
            t.set_visibility(unreal.SlateVisibility.HIDDEN)
    return over


def ring_material():
    """A ring that fills clockwise from the top; a full ring is "ready". Drawn by the material, so it is sharp at any size.
    The Dot input can fill the middle; WBP_HudRing keeps it at 0 (Richard, 22 December 2026: leave the middle empty)."""
    path = W + "M_UI_Ring"
    mel = unreal.MaterialEditingLibrary
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        mat = unreal.load_asset(path)
        mel.delete_all_material_expressions(mat)
    else:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_UI_Ring", W[:-1], unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_UI)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    node = mel.create_material_expression(mat, unreal.MaterialExpressionCustom, -300, 0)
    node.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT4)
    pins = []
    for n in ("UV", "Fraction", "Colour", "Track", "Dot"):
        pin = unreal.CustomInput()
        pin.set_editor_property("input_name", n)
        pins.append(pin)
    node.set_editor_property("inputs", pins)
    node.set_editor_property("code", """
        float2 p = UV * 2.0 - 1.0;
        float r = length(p);
        float px = max(fwidth(p.x), 0.001);
        float ring = saturate((0.86 - r) / px + 0.5) * saturate((r - 0.56) / px + 0.5);
        float edge = saturate((0.97 - r) / px + 0.5) * saturate((r - 0.45) / px + 0.5);   // hollow: the pill shows through
        float turn = frac(atan2(p.x, -p.y) / 6.2831853);
        float on = Fraction >= 1.0 ? 1.0 : saturate((Fraction - turn) * 6.2831853 * r / px + 0.5) * step(0.001, Fraction);
        float dot = Dot * saturate((0.27 - r) / px + 0.5);
        float paint = max(ring * on, dot);
        return float4(lerp(Track.rgb, Colour.rgb, paint), max(edge, dot));
    """)
    uv = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -700, 0)
    assert mel.connect_material_expressions(uv, "", node, "UV")
    for i, (n, v) in enumerate((("Fraction", 1.0), ("Dot", 0.0), ("Colour", PINK), ("Track", INK))):
        kind = unreal.MaterialExpressionScalarParameter if isinstance(v, float) else unreal.MaterialExpressionVectorParameter
        e = mel.create_material_expression(mat, kind, -700, 150 + 150 * i)
        e.set_editor_property("parameter_name", n)
        e.set_editor_property("default_value", v)
        assert mel.connect_material_expressions(e, "", node, n)
    for prop, mask in ((unreal.MaterialProperty.MP_EMISSIVE_COLOR, "rgb"), (unreal.MaterialProperty.MP_OPACITY, "a")):
        m = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, 0, 0 if mask == "rgb" else 200)
        for c in "rgba":
            m.set_editor_property(c, c in mask)
        assert mel.connect_material_expressions(node, "", m, "")
        assert mel.connect_material_property(m, "", prop)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(path, False)
    return mat


async def build_ring():
    mat = ring_material()
    bp = await wipe("WBP_HudRing")
    box = await _add(bp, unreal.Overlay, "Root")
    img = await _add(bp, unreal.Image, "Ring", box)
    brush = unreal.SlateBrush()
    brush.set_editor_property("resource_object", mat)
    img.set_editor_property("brush", brush)
    img.set_render_transform_pivot(unreal.Vector2D(0.5, 0.5))
    return dict(TextSize=27.0, Ems=1.7, Fraction=1.0, Colour=PINK, ChargingColour=unreal.LinearColor(1, 0.36, 0.52, 1),
                                                TrackColour=INK, LockedColour=SLATE, ReadyAt=-10.0, Pulse=1.0)


async def build_meter():
    bp = await wipe("WBP_HudMeter")
    row = await _add(bp, unreal.HorizontalBox, "Root")
    # the bar runs into the middle of the first icon: they share an overlay, and the bar's right padding is half an icon
    first = await _add(bp, unreal.Overlay, "BarAndEnd", row, False)
    _slot(first, **VC)
    over = await _add(bp, unreal.Overlay, "BarStack", first)
    _slot(over, **HL, **VC)
    track = await _add(bp, unreal.Image, "Track", over)
    _slot(track, **HF, **VF)
    bar = await _add(bp, unreal.ProgressBar, "Bar", over)
    _slot(bar, padding=unreal.Margin(4, 4, 4, 4), **HF, **VF)
    style = bar.get_editor_property("widget_style")
    none, fill = unreal.SlateBrush(), unreal.SlateBrush()
    none.set_editor_property("draw_as", unreal.SlateBrushDrawType.NO_DRAW_TYPE)
    fill.set_editor_property("draw_as", unreal.SlateBrushDrawType.ROUNDED_BOX)
    style.set_editor_property("background_image", none)
    style.set_editor_property("fill_image", fill)
    bar.set_editor_property("widget_style", style)
    for i in range(4):
        e = await _add(bp, cls("WBP_Badge"), "End%d" % i, row if i else first)
        e.set_render_transform_pivot(unreal.Vector2D(0.5, 0.5))
        _slot(e, **(dict(padding=unreal.Margin(12, 0, 0, 0)) if i else HR), **VC)
    count = await _add(bp, unreal.TextBlock, "CountText", row)
    _text(count, "5", 28, INK)
    _slot(count, padding=unreal.Margin(8, 0, 6, 0), **VC)
    return dict(TextSize=27.0, BarEms=10.0, BarHighEms=0.95, EndEms=1.63, EndRest=0.8, TrackColour=INK, FillColour=PINK, EndColour=SUN, Percent=1.0,
                                                 UrgentColour=unreal.LinearColor(1, 0.95, 0.6, 1), FlashColour=WHITE, MaxEnds=4, EndsShown=1,
                                                 EndUrgentColour=unreal.LinearColor(1, 0.2, 0.01, 1), UrgentFrom=2.0, UrgentBeats=3.5,
                                                 DrainSeconds=0.35, FlashAt=-10.0, EndScale=1.0)


async def build_feed_line():
    bp = await wipe("WBP_HudFeedLine")
    pill = await _pill(bp, "Root", None, PAPER, pad(20, 6))
    pill.set_editor_property("RimWidth", 4.0)
    pill.set_editor_property("ShadowDrop", 3.0)
    row = await _into_pill(bp, unreal.HorizontalBox, "Line", pill, False)
    dot = await _add(bp, unreal.Image, "Dot", row)
    _slot(dot, padding=unreal.Margin(0, 0, 9, 0), **VC)
    t = await _add(bp, unreal.TextBlock, "LineText", row)
    _text(t, "BLUE STRUCK  -6", 21, INK)
    _slot(t, **VC)
    _wrap(t)
    return dict(TextSize=21.0, DotEms=0.95)


async def build_score_row():
    bp = await wipe("WBP_HudScoreRow")
    col = await _add(bp, unreal.VerticalBox, "Root")
    gap = await _add(bp, unreal.TextBlock, "GapText", col)
    _text(gap, "•  •  •", 15, unreal.LinearColor(0.2, 0.2, 0.3, 1), justify="Center")
    over = await _add(bp, unreal.Overlay, "Stack", col, False)
    hi = await _add(bp, unreal.Image, "Highlight", over)
    _slot(hi, **HF, **VF)
    row = await _add(bp, unreal.HorizontalBox, "Line", over, False)
    _slot(row, padding=pad(12, 1), **HF, **VC)
    # every row holds the widest rank and score on the board (SetColumns), so the columns line up; the name takes the rest
    cell = await _add(bp, unreal.Overlay, "RankCell", row, False)
    _slot(await _steady(bp, "RankText", cell, "1.", "4.", 23, INK, "Left"), padding=unreal.Margin(0, 0, 9, 0), **VC)
    pics = await _add(bp, unreal.Overlay, "Pics", row, False)
    _slot(pics, padding=unreal.Margin(0, 0, 8, 0), **VC)
    _slot(await _add(bp, unreal.Image, "Portrait", pics), **HC, **VC)
    _slot(await _add(bp, unreal.Image, "Dot", pics), **HC, **VC)
    name = await _add(bp, unreal.TextBlock, "NameText", row)
    _text(name, "TEAL (YOU)", 23, INK)
    size = unreal.SlateChildSize()
    size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
    _slot(name, size=size, padding=pad(0, 3), **VC)
    cell = await _add(bp, unreal.Overlay, "ScoreCell", row, False)
    _slot(await _steady(bp, "ScoreText", cell, "36", "00", 23, INK, "Right"), padding=unreal.Margin(24, 0, 0, 0), **VC)
    return dict(HighlightColour=unreal.LinearColor(1, 0.8, 0.25, 1), SeenBall=-1, TextSize=23.0,
                                                    PicEms=1.74, DotEms=0.95)


async def build_frame():
    bp = await wipe("WBP_HudFrame")
    root = await _add(bp, unreal.CanvasPanel, "Root")
    X, Y = 0.05, 0.05                       # the 5% safe margin

    # world labels first, so every zone draws over them
    you = await _add(bp, unreal.Overlay, "YouMarker", root)
    _anchor(you, 0, 0, 0.5, 1)
    tip = await _add(bp, unreal.Image, "YouTip", you)
    _slot(tip, padding=unreal.Margin(0, 0, 0, 1), vertical_alignment=unreal.VerticalAlignment.V_ALIGN_BOTTOM, **HC)
    _angle(tip, 45)
    _em(tip, 24, 0.83)
    tip.set_color_and_opacity(WHITE)
    ypill = await _pill(bp, "YouPill", you, SUN, pad(20, 3))
    ypill.set_editor_property("RimWidth", 4.0)
    ypill.set_editor_property("ShadowDrop", 3.0)
    _slot(ypill, padding=unreal.Margin(0, 0, 0, 9), **HC)
    _text(await _into_pill(bp, unreal.TextBlock, "YouText", ypill, False), "YOU", 24, INK)
    val = await _add(bp, unreal.TextBlock, "ValueText", root)
    _anchor(val, 0, 0, 0, 0.5)
    _text(val, "+4", 40, GOLD, outline=4)

    # top left: scores
    card = await _pill(bp, "ZoneScores", root, PAPER, pad(18, 12))
    card.set_editor_property("CornerRadius", 30.0)
    _anchor(card, X, Y, 0, 0)
    _angle(card, -1.2)
    col = await _into_pill(bp, unreal.VerticalBox, "ScoreCol", card, False)
    head = await _add(bp, unreal.TextBlock, "ScoreTitle", col)
    _text(head, "SCORES", 28, PINK, justify="Center")
    _slot(head, padding=unreal.Margin(0, 0, 0, 2), **HC)
    rows = await _add(bp, unreal.VerticalBox, "Rows", col)
    for i in range(6):
        await _add(bp, cls("WBP_HudScoreRow"), "Row%d" % i, rows, False)

    # top centre: the big title (until GO), then title + clock on one line with the game's meter under it
    title = await _add(bp, unreal.VerticalBox, "TitleBox", root)
    _anchor(title, 0.5, Y, 0.5, 0)
    title.set_render_transform_pivot(unreal.Vector2D(0.5, 0))
    t = await _add(bp, unreal.TextBlock, "TitleText", title)
    _text(t, "LIGHTNING ROD", 92, PINK, outline=14, justify="Center", outline_colour=WHITE)
    _slot(t, **HC)
    t = await _add(bp, unreal.TextBlock, "TitleSub", title)
    _text(t, "Climb high, but not highest", 32, WHITE, outline=5, justify="Center")
    _slot(t, **HC)
    top = await _add(bp, unreal.VerticalBox, "ZoneTop", root)
    _anchor(top, 0.5, Y, 0.5, 0)
    line = await _add(bp, unreal.HorizontalBox, "TopLine", top, False)
    _slot(line, **HC)
    name = await _pill(bp, "TitlePill", line, BLUE, pad(30, 7, 30))
    name.set_editor_property("RimWidth", 6.0)
    _slot(name, padding=unreal.Margin(0, 0, 12, 0), **VC)
    _text(await _into_pill(bp, unreal.TextBlock, "TitleSmall", name), "LIGHTNING ROD", 30, WHITE)
    clock = await _pill(bp, "ClockPill", line, PAPER, pad(30, 5, 36))
    clock.set_editor_property("RimWidth", 6.0)
    _slot(clock, **VC)
    await _steady(bp, "ClockText", await _into_pill(bp, unreal.Overlay, "ClockCell", clock, False), "0:24", "0:00", 36, INK)
    mp = await _pill(bp, "MeterPill", top, PAPER, pad(14, 3))
    mp.set_editor_property("RimWidth", 6.0)
    _slot(mp, padding=unreal.Margin(0, 10, 0, 0), **HC)
    m = await _into_pill(bp, cls("WBP_HudMeter"), "Meter", mp)
    m.set_editor_property("EndIcon", unreal.load_asset(B + "UI/T_UI_BoltGlyph"))
    m.set_editor_property("FillColour", GOLD)
    m.set_editor_property("Percent", 0.0)

    # one alert at a time, under whatever the top stack holds
    t = await _add(bp, unreal.TextBlock, "AlertText", top)
    _text(t, "STRUCK! -17", 60, PINK, outline=7, justify="Center", outline_colour=WHITE)
    _wrap(t)
    _slot(t, padding=unreal.Margin(0, 16, 0, 0), **HC)
    t.set_render_transform_pivot(unreal.Vector2D(0.5, 0.5))

    # top right: where you stand. The win rule under it only shows for a game that calls SetWinRule
    goal = await _add(bp, unreal.VerticalBox, "ZoneGoal", root)
    _anchor(goal, 1 - X, Y, 1, 0)
    place = await _pill(bp, "PlacePill", goal, GOLD, pad(34, 5))
    place.set_editor_property("RimWidth", 6.0)
    _angle(place, 1.2)
    _slot(place, **HR)
    _text(await _into_pill(bp, unreal.TextBlock, "PlaceText", place), "2ND", 44, INK, justify="Center")
    win = await _pill(bp, "WinPill", goal, PAPER, pad(26, 6))
    _slot(win, padding=unreal.Margin(0, 8, 0, 0), **HR)
    _text(await _into_pill(bp, unreal.TextBlock, "WinText", win), "MOST POINTS WINS", 24, PINK, justify="Center")

    # left middle: the feed
    feed = await _add(bp, unreal.VerticalBox, "ZoneFeed", root)
    _anchor(feed, X, 0.47, 0, 0)
    for i in range(3):
        f = await _add(bp, cls("WBP_HudFeedLine"), "Feed%d" % i, feed, False)
        _slot(f, padding=unreal.Margin(0, 0, 0, 7), **HL)

    # bottom centre: controls, the recharge ring on the same line as its prompt
    con = await _pill(bp, "ZoneControls", root, PAPER, pad(11, 10))
    _anchor(con, 0.5, 1 - Y, 0.5, 1)
    row = await _into_pill(bp, unreal.HorizontalBox, "ControlRow", con, False)

    def _prompt(p, words, gap=17):
        p.set_editor_property("FontSize", 27)
        p.set_editor_property("Line", words)
        p.set_editor_property("bReserveIcon", True)     # the line is as tall as its tallest icon, so the pill grows to it
        _slot(p, padding=pad(gap, 0), **VC)

    prompt = unreal.load_class(None, B + "UI/WBP_PromptLine.WBP_PromptLine_C")
    for n, words in (("MovePrompt", "{move} MOVE"), ("JumpPrompt", "{jump} JUMP")):
        p = await _add(bp, prompt, n, row)
        _prompt(p, words)
    group = await _add(bp, unreal.HorizontalBox, "BoostGroup", row)
    _slot(group, padding=pad(17, 0), **VC)
    p = await _add(bp, prompt, "BoostPrompt", group)
    _prompt(p, "{boost} BOOST", 0)
    m = await _add(bp, cls("WBP_HudRing"), "BoostRing", group)
    _slot(m, padding=unreal.Margin(12, 0, 6, 0), **VC)      # 6: the clear edge the key icons have on the left

    # bottom right: your own state. Bottom left (ZoneSpare) is kept empty on purpose
    st = await _pill(bp, "ZoneStatus", root, BLUE, pad(34, 8, 32))
    st.set_editor_property("RimWidth", 6.0)
    _anchor(st, 1 - X, 1 - Y, 1, 1)
    await _steady(bp, "StatusText", await _into_pill(bp, unreal.Overlay, "StatusCell", st, False), "STUNNED 0.8", "STUNNED 0.0", 32, WHITE, outline=2)
    spare = await _add(bp, unreal.Overlay, "ZoneSpare", root)
    _anchor(spare, X, 1 - Y, 0, 1)
    spare.set_visibility(unreal.SlateVisibility.COLLAPSED)

    hud = unreal.get_default_object(unreal.load_asset(B + "UI/WBP_MinigameHUD").generated_class())
    return dict(SeenPhase=-1, BoardMode=-1, ValueFrom=-10.0, Colours=hud.get_editor_property("Colours"))


# ---- parts that came after the first layout (23 December 2026). Each is added only if no widget has its name, so this can
# run on a layout Richard has changed: it never moves or resizes anything that is there.
async def add_ring(bp, have):
    if "Lock" not in have:
        img = await _add(bp, unreal.Image, "Lock", have["Root"])
        img.set_brush_from_texture(unreal.load_asset(B + "Minigames/RedRagRodeo/T_UI_LockGlyph"), False)
        img.set_color_and_opacity(INK)
        _slot(img, **HC, **VC)
        img.set_visibility(unreal.SlateVisibility.COLLAPSED)
        return dict(LockedColour=SLATE)


async def add_meter(bp, have):
    if unreal.get_default_object(bp.generated_class()).get_editor_property("EndRest") == 0.0:
        return dict(EndRest=0.8)


async def add_feed_line(bp, have):
    pass


async def add_score_row(bp, have):
    if "NameLine" in have:
        return
    # the name in a box with a widest width, on one line with dots at the end, and (YOU) after it where dots can't eat it
    old = have["NameText"]
    slot = old.get_editor_property("slot")
    line = await _add(bp, unreal.HorizontalBox, "NameLine", have["Line"], False)
    ls = line.get_editor_property("slot")
    for k in ("size", "padding", "vertical_alignment", "horizontal_alignment"):
        ls.set_editor_property(k, slot.get_editor_property(k))
    box = await _add(bp, unreal.SizeBox, "NameBox", line)
    _slot(box, **VC)
    await call_tool(WSUB + "MoveWidget", widgetBlueprint=bp, widget=old, newParent=box, childIndex=-1)
    await call_tool(WSUB + "MoveWidget", widgetBlueprint=bp, widget=line, newParent=have["Line"], childIndex=2)
    old = (await widgets(bp))["NameText"]
    old.set_editor_property("wrap_text_at", 0.0)
    # the graph (FitName) cuts a long name itself: Slate only draws its own dots on a clipped text, and clipping inside the
    # tilted card blanks the rows after it
    tag = await _add(bp, unreal.TextBlock, "YouTag", line)
    _text(tag, " (YOU)", 23, INK)
    _slot(tag, **VC)
    box.set_max_desired_width(230.0)
    for n in ("RankCell", "Line"):
        await call_tool(WSUB + "ToggleWidgetAsVariable", widgetBlueprint=bp, widget=(await widgets(bp))[n], bIsVariable=True)


async def add_frame(bp, have):
    X, Y = 0.05, 0.05
    root = have["Root"]
    for i in range(12):
        if "Row%d" % i not in have:
            await _add(bp, cls("WBP_HudScoreRow"), "Row%d" % i, have["Rows"], False)
    for i in range(5):
        if "Feed%d" % i not in have:
            f = await _add(bp, cls("WBP_HudFeedLine"), "Feed%d" % i, have["ZoneFeed"], False)
            _slot(f, padding=unreal.Margin(0, 0, 0, 7), **HL)
    prompt = unreal.load_class(None, B + "UI/WBP_PromptLine.WBP_PromptLine_C")
    if "ZoneRole" not in have:          # right middle, across from the feed: the player's own card
        card = await _pill(bp, "ZoneRole", root, PAPER, pad(28, 16))
        card.set_editor_property("CornerRadius", 30.0)
        _anchor(card, 1 - X, 0.47, 1, 0)
        _angle(card, 1.2)
        col = await _into_pill(bp, unreal.VerticalBox, "RoleCol", card, False)
        t = await _add(bp, unreal.TextBlock, "RoleTitle", col)
        _text(t, "YOU'RE ROCK!", 40, PINK, justify="Center")
        _slot(t, **HC)
        t = await _add(bp, unreal.TextBlock, "RoleText", col)
        _text(t, "Catch scissors. Run from paper.", 25, INK, justify="Center")
        t.set_editor_property("wrap_text_at", float(WRAP["RoleText"]))
        _slot(t, padding=unreal.Margin(0, 4, 0, 0), **HC)
    if "ZoneSpectate" not in have:      # bottom centre, where the controls are while you play
        pill = await _pill(bp, "ZoneSpectate", root, PAPER, pad(34, 8))
        _anchor(pill, 0.5, 1 - Y, 0.5, 1)
        col = await _into_pill(bp, unreal.VerticalBox, "SpectateCol", pill, False)
        t = await _add(bp, unreal.TextBlock, "SpectateText", col)
        _text(t, "WATCHING RED", 30, PINK, justify="Center")
        _slot(t, **HC)
        p = await _add(bp, prompt, "SpectateHint", col, False)
        p.set_editor_property("FontSize", 21)
        p.set_editor_property("Line", "{prev} {next} SWITCH BALL     {overview} OVERVIEW     {look} LOOK")
        p.set_editor_property("bReserveIcon", True)
        _slot(p, **HC)
    if "DraftGroup" not in have:
        g = await _add(bp, unreal.HorizontalBox, "DraftGroup", have["ControlRow"])
        _slot(g, padding=pad(17, 0), **VC)
        t = await _add(bp, unreal.TextBlock, "DraftText", g, False)
        _text(t, "SLIPSTREAM", 27, INK)
        _slot(t, **VC)
        m = await _add(bp, cls("WBP_HudRing"), "DraftRing", g)
        _slot(m, padding=unreal.Margin(12, 0, 6, 0), **VC)
    return dict(BoardMode=-1, Fit=1.0) if "Row6" not in have else dict(Fit=1.0)


NAMES = ("ring", "meter", "feed_line", "score_row", "frame")
ASSET = dict(zip(NAMES, ("WBP_HudRing", "WBP_HudMeter", "WBP_HudFeedLine", "WBP_HudScoreRow", "WBP_HudFrame")))


async def step(n):
    name = ASSET[n]
    empty = not unreal.EditorAssetLibrary.does_asset_exist(W + name)
    if MODE == "rebuild" and not empty and not FORCE:
        raise RuntimeError(name + " has a layout, which is the one to edit by hand. Rebuilding throws it away: add --force if you mean it.")
    if n == "ring" and (empty or MODE == "rebuild"):
        ring_material()
    bp = await make(name)
    defaults = {}
    if empty or MODE == "rebuild":
        defaults = await globals()["build_" + n]()
    defaults.update(await globals()["add_" + n](bp, await widgets(bp)) or {})
    return await finish(bp, name, defaults)


if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Stop Play In Editor first")
OUT = []
for n in ONLY or NAMES:
    try:
        OUT.append(await step(n))
    except Exception as e:
        OUT.append((n, "FAILED", str(e)[:1800]))
        break
OUT
