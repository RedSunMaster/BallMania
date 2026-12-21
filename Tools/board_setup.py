"""Board game logic: makes the board Blueprints, their variables and components, and writes their graphs from the
Blueprint DSL files in Tools/board/. Run in the editor's execute_python, not while playing (see docs/board-game.md):

    exec(open("G:/Documents/Projects/BallMania/Tools/board_setup.py").read())
    await setup()            # assets, variables, components, defaults, the definition; safe to run again
    exec(open("G:/Documents/Projects/BallMania/Tools/board_hud.py").read()); await build_board_hud()
    await write_graphs()     # every graph from Tools/board/*.bp; alone after editing a .bp file

`call_tool` must be the script's own global (execute_python provides it).

Classes (all in Board/Core):
  BP_BoardSpace   a space on a board: Kind, Next, AltNext (a fork's second way), ToGoal, the fork's labels
  BP_BoardDie     the dice over the turn player's ball (the number die and the player die); every machine spawns its own
  BP_BoardJar     the cookie jar and its beam of light over the jar's space (cookie jar mode); local, like the die
  BP_BoardCart    the mine cart under a piece riding the track (cookie jar mode); local, like the die
  BP_Board_PS     child of BP_Minigame_PS: Space, Tokens, Piece (the player's ball, unpossessed)
  BP_Board_GS     child of BP_Minigame_GS: turn order, turn player, stage, dice, moves left, board round
  BP_Board_GM     child of BP_Minigame_GM: turns, dice, hopping along spaces, forks, space effects, the winner
  BP_Board_PC     child of BP_Minigame_PC: roll and fork keys, the board camera, the board HUD
"""
import os

import unreal

CORE = "/Game/BallMania/Board/Core"
UI = "/Game/BallMania/Board/UI"
MG = "/Game/BallMania/Minigames/Core"
DSL_DIR = "G:/Documents/Projects/BallMania/Tools/board"
BT = "BlueprintToolsets.BlueprintToolset"

SPACE = CORE + "/BP_BoardSpace"
DIE = CORE + "/BP_BoardDie"
PS = CORE + "/BP_Board_PS"
GS = CORE + "/BP_Board_GS"
GM = CORE + "/BP_Board_GM"
PC = CORE + "/BP_Board_PC"
JAR = CORE + "/BP_BoardJar"
CART = CORE + "/BP_BoardCart"
HUD = UI + "/WBP_BoardHUD"
CRATER = "/Game/BallMania/Board/DA_Board_MagmaLoop"
DEFINITION = "/Game/BallMania/Board/DA_Board_MagmaFoundry"

# (blueprint, parent class path)
CLASSES = [
    (SPACE, "/Script/Engine.Actor"),
    (DIE, "/Script/Engine.Actor"),
    (JAR, "/Script/Engine.Actor"),
    (CART, "/Script/Engine.Actor"),
    (PS, MG + "/BP_Minigame_PS.BP_Minigame_PS_C"),
    (GS, MG + "/BP_Minigame_GS.BP_Minigame_GS_C"),
    (GM, MG + "/BP_Minigame_GM.BP_Minigame_GM_C"),
    (PC, MG + "/BP_Minigame_PC.BP_Minigame_PC_C"),
]

SPACE_REF = SPACE + " Object Reference"
GI = MG + "/BP_BallMania_GI"
# blueprint -> [(name, type, replicated, instance editable, default)]
VARIABLES = {
    SPACE: [
        ("Zone", "String", False, True, None),
        ("JarOK", "Boolean", False, True, None),
        ("AllPrevs", "Array of " + SPACE_REF, False, True, None),
        ("NextType", "Integer", False, True, "0"),
        ("AltType", "Integer", False, True, "0"),
        ("NextPath", "Array of Vector Structure", False, True, None),
        ("AltPath", "Array of Vector Structure", False, True, None),

        *[(n, "StaticMesh Object Reference", False, False, None) for n in ("Blank", "Blue", "Red", "Loss", "Arch")],
        # 0 start, 1 blue, 2 red, 3 yellow, 4 purple (chance), 5 fork, 6 goal, 7 swap, 8 eruption, 9 geyser,
        # 10 lava chute, 11 rail (the mine cart's track: passed through without using a move)
        ("Kind", "Integer", False, True, "1"),
        ("Next", SPACE_REF, False, True, None),
        ("AltNext", SPACE_REF, False, True, None),        # a fork's second way
        ("Prev", SPACE_REF, False, True, None),           # back along the main way (moving back)
        ("ToGoal", "Integer", False, True, "0"),          # fewest spaces from here to the goal
        ("NextLabel", "String", False, True, None),       # a fork's two ways, as the turn player is asked
        ("AltLabel", "String", False, True, None),
        ("Index", "Integer", False, True, "0"),           # unique on the board: how a player's space is saved across a minigame
    ],
    DIE: [
        ("Opening", "Boolean", False, False, None),
        ("Flight", "Float", False, False, None),
        ("StartRot", "Rotator", False, False, None),
        ("Painted", "Boolean", False, False, None),
        ("Extra", "Boolean", False, False, None),
        ("Subject", "PlayerState Object Reference", False, False, None),
        ("Gold", "StaticMesh Object Reference", False, False, None),
        ("Silver", "StaticMesh Object Reference", False, False, None),
        ("WasAir", "Boolean", False, False, None),
        ("LandCue", "SoundBase Object Reference", False, True, None),
        ("ThrowCue", "SoundBase Object Reference", False, True, None),
        ("FaceRots", "Array of Rotator Structure", False, False, None),   # turns face N (index) to +X; set on the defaults
        ("Shown", "Boolean", False, False, None),
        ("LastDice", "Integer", False, False, "0"),
        ("Pop", "Float", False, False, "0"),
        ("Colours", "Array of LinearColor Structure", False, False, None),   # ball colours, for the player die
        ("DieMat", "MaterialInstanceDynamic Object Reference", False, False, None),
        ("ShownBall", "Integer", False, False, "-1"),
    ],
    JAR: [
        ("Popped", "Boolean", False, False, None),
        ("BurstCue", "SoundBase Object Reference", False, False, None),
        ("InFlight", "Boolean", False, False, None),
        ("CatchAt", "Float", False, False, "-1"),
        ("CatchCue", "SoundBase Object Reference", False, False, None),
        ("LastSpace", SPACE_REF, False, False, None),
        ("Pop", "Float", False, False, "0"),
    ],
    CART: [
        ("LastLoc", "Vector", False, False, None),
    ],
    PS: [
        ("Trail", "Array of Integer", False, False, None),
        ("ToJar", "Integer", True, False, "0"),

        ("OpeningFace", "Integer", True, False, None),
        ("OpeningKey", "Integer", False, False, None),
        ("OpeningClock", "Float", False, False, None),
        ("OpeningDie", "Actor Object Reference", False, False, None),
        ("Bonus", "Integer", True, False, "0"),
        ("RowY", "Float", False, False, "-1"),
        ("Standing", "Integer", True, False, "0"),
        ("DrawPos", "Vector", False, False, None),
        ("RollTo", "Vector", True, False, None),
        ("Cruise", "Float", True, False, "0"),
        ("LocalRate", "Float", False, False, "0"),
        ("Track", "Vector", True, False, None),
        ("Space", SPACE_REF, True, False, None),
        ("Tokens", "Integer", True, False, "10"),         # unused since 20 Dec 2026: cookie shards are MatchPoints
        ("Jars", "Integer", True, False, "0"),            # cookie jars opened
        ("Piece", "/Game/BallMania/Core/Characters/BP_Character Object Reference", True, False, None),
    ],
    GS: [
        ("Distances", "Array of Integer", True, False, None),
        ("EdgeType", "Integer", True, False, None),
        ("EdgeStart", "Vector", True, False, None),
        ("EdgeEnd", "Vector", True, False, None),
        ("Price", "Integer", True, False, "15"),

        ("TargetFace", "Integer", True, False, None),
        ("TieRound", "Integer", True, False, None),
        ("TourSpot", SPACE_REF, True, False, None),
        ("Pucks", "Array of " + SPACE_REF, False, False, None),
        ("AppliedMode", "Integer", False, False, "-1"),
        ("BonusFace", "Integer", True, False, "0"),
        ("BonusSides", "Integer", True, False, "0"),
        ("Destination", SPACE_REF, True, False, None),
        ("ThrowLength", "Float", True, False, "2.1"),
        ("ThrowAlpha", "Float", False, False, "0"),
        ("TurnPlayer", "PlayerState Object Reference", True, False, None),
        ("Stage", "Integer", True, False, "0"),          # 0 between turns, 1 roll, 2 reveal, 3 move, 4 fork, 5 land, 6 goal, 7 pick, 8 amount, 9 jar, 10 forced, 11 throw, 12 tour
        ("Dice", "Integer", True, False, "0"),
        ("MovesLeft", "Integer", True, False, "0"),
        ("BoardRound", "Integer", True, False, "0"),
        ("MaxRounds", "Integer", True, False, "12"),
        ("Order", "Array of PlayerState Object Reference", True, False, None),
        ("ForkSpace", SPACE_REF, True, False, None),
        ("StageDeadline", "Float", True, False, "0"),     # server time when the game acts for an idle player
        ("Die", DIE + " Object Reference", False, False, None),
        ("Jar", JAR + " Object Reference", False, False, None),
        ("Cart", CART + " Object Reference", False, False, None),
        ("Mode", "Integer", True, False, "0"),            # 0 race to the temple, 1 cookie jars
        ("JarTarget", "Integer", True, False, "3"),       # jars to win
        ("JarSpace", SPACE_REF, True, False, None),       # where the cookie jar is
        ("CookieUntil", "Float", True, False, "0"),
        ("JarShowUntil", "Float", True, False, "0"),      # server time: the cameras look at the jar until then
        ("PickBalls", "Array of Integer", True, False, None),   # the player die's faces (ball colours)
        ("PickResult", "Integer", True, False, "-1"),     # the face it stopped on; -1 while it spins
        ("EventText", "String", True, False, None),       # what an event is doing, for the prompt line
        ("bRiding", "Boolean", True, False, None),        # the turn player is in the mine cart
        ("FocusPS", "PlayerState Object Reference", True, False, None),   # the cameras watch this piece (an event's target)
    ],
    GM: [
        ("RoutePoints", "Array of Vector Structure", False, False, None),
        ("SearchQueue", "Array of " + SPACE_REF, False, False, None),
        ("Depths", "Array of Integer", False, False, None),
        ("BestJarScore", "Integer", False, False, None),
        ("OldZone", "String", False, False, None),
        ("TrailBuffer", "Array of Integer", False, False, None),

        ("Waiting", "Boolean", False, False, None),
        ("HasTie", "Boolean", False, False, None),
        ("TieCount", "Integer", False, False, None),
        ("BestWeight", "Float", False, False, None),
        ("BestIndex", "Integer", False, False, None),
        ("TourIndex", "Integer", False, False, "0"),
        ("TourOwner", "PlayerState Object Reference", False, False, None),
        ("Spent", "Array of Integer", False, False, None),
        ("PreviewSpace", SPACE_REF, False, False, None),
        ("LastStep", "Boolean", False, False, None),
        ("RollSpeed", "Float", False, True, "1250"),
        ("EventSpeed", "Float", False, True, "1600"),
        ("RollDuration", "Float", False, True, "2.1"),
        ("FirstStep", "Boolean", False, False, None),
        ("StartSpace", SPACE_REF, False, False, None),
        ("TurnIndex", "Integer", False, False, "0"),
        ("bTurnOK", "Boolean", False, False, None),
        ("ForkChoice", "Integer", False, False, "-1"),
        ("NextSpace", SPACE_REF, False, False, None),
        ("HopPS", PS + " Object Reference", False, False, None),
        ("HopSpace", SPACE_REF, False, False, None),
        ("HopFrom", "Vector", False, False, None),
        ("HopTo", "Vector", False, False, None),
        ("HopStart", "Float", False, False, "0"),
        ("EndWait", "Float", False, False, "0"),
        ("Better", "Integer", False, False, "0"),
        ("TmpOrder", "Array of PlayerState Object Reference", False, False, None),
        ("MaxRounds", "Integer", False, True, "9"),
        ("StartTokens", "Integer", False, True, "15"),   # cookie shards each player starts a cookie jar game with
        ("RollWait", "Float", False, True, "10"),        # seconds before the game rolls for an idle player
        ("ForkWait", "Float", False, True, "8"),
        ("HopTime", "Float", False, False, "0.47"),  # legacy, speed now controls travel
        ("HopHeight", "Float", False, True, "0"),
        ("bMinigames", "Boolean", False, True, "true"),   # a minigame after each round sets the next turn order
        ("SpaceList", "Array of " + SPACE_REF, False, False, None),   # the board's spaces by Index
        ("bResume", "Boolean", False, False, None),       # back from a minigame: pieces and order come from the game instance
        ("JarCost", "Integer", False, True, "15"),        # cookie shards to open a jar
        ("JarWait", "Float", False, True, "8"),           # seconds to choose at the jar before it opens for you
        ("PickTime", "Float", False, True, "2.1"),        # the player die's spin
        ("RideTime", "Float", False, True, "0.13"),       # one rail stop on the mine-cart ride
        ("HopMode", "Integer", False, False, "0"),        # what the hop under way is: 0 a move, 1 moving back, 2 a swap
        ("BackPS", PS + " Object Reference", False, False, None),
        ("BackLeft", "Integer", False, False, "0"),
        ("SwapPS", PS + " Object Reference", False, False, None),
        ("SwapSpace", SPACE_REF, False, False, None),
        ("FlyFrom", "Vector", False, False, None),
        ("FlyTo", "Vector", False, False, None),
        ("PickPS", PS + " Object Reference", False, False, None),
        ("PickKind", "Integer", False, False, "0"),       # the space kind the player die was rolled for
        ("Amount", "Integer", False, False, "0"),
        ("Cands", "Array of " + PS + " Object Reference", False, False, None),
        ("Weights", "Array of Float", False, False, None),
        ("WeightSum", "Float", False, False, "0"),
        ("JarCands", "Array of " + SPACE_REF, False, False, None),
        ("bEffectMove", "Boolean", False, False, None),   # the move under way is an effect's own (its landing has no effect)
        ("HopDur", "Float", False, False, "0.47"),        # the hop under way: seconds and arc height
        ("HopArc", "Float", False, False, "0"),
        ("TmpBalls", "Array of Integer", False, False, None),
        ("PickRoll", "Float", False, False, "0"),
        ("bLooking", "Boolean", False, False, None),
        ("bFwd", "Boolean", False, False, None),          # a chance space's luck: forward (or shards won)
        ("JarAway", "Float", False, True, "4000"),        # a new cookie jar is at least this far (cm) from every piece
    ],
    PC: [
        ("SkipJar", "Boolean", False, False, None),

        ("LastSubject", "PlayerState Object Reference", False, False, None),
        ("BlendAt", "Float", False, False, None),
        ("FromLook", "Vector", False, False, None),
        ("FromEye", "Vector", False, False, None),
        ("LookAt", "Vector", False, False, None),
        ("Eye", "Vector", False, False, None),
        ("BoardHUD", "UserWidget Object Reference", False, False, None),
        ("BoardFocus", "Vector", False, False, None),
    ],
    # the shared game instance keeps a board match across the minigames between rounds, by ball colour (BallIndex);
    # its graphs are edited in place (docs/board-game.md), not written from Tools/board
    GI: [
        ("BoardTrail", "Array of Integer", False, False, None),
        ("RaceDef", MG + "/BP_MinigameDefinition Object Reference", False, False, None),
        ("CraterDef", MG + "/BP_MinigameDefinition Object Reference", False, False, None),

        ("BoardActive", "Boolean", False, False, None),   # a board match is between rounds or in a round
        ("BoardMap", "String", False, False, None),       # the board to come back to
        ("BoardRound", "Integer", False, False, "0"),     # rounds finished
        ("RaceRounds", "Integer", False, False, "9"),
        ("JarRounds", "Integer", False, False, "12"),
        ("BoardRounds", "Integer", False, False, "9"),   # the lobby's setting
        ("BoardSpaces", "Array of Integer", False, False, None),   # by BallIndex: the space's Index + 1 (0 none)
        ("BoardTokens", "Array of Integer", False, False, None),
        ("BoardOrder", "Array of Integer", False, False, None),    # BallIndex in the last minigame's finishing order
        ("BoardDef", MG + "/BP_MinigameDefinition Object Reference", False, False, None),
        ("BoardMode", "Integer", False, False, "0"),      # 0 race to the temple, 1 cookie jars
        ("BoardJarTarget", "Integer", False, False, "3"), # the lobby's setting: jars to win
        ("BoardJars", "Array of Integer", False, False, None),     # by BallIndex
        ("BoardJarSpace", "Integer", False, False, "0"),  # the jar's space Index + 1
    ],
    HUD: [
        ("OrderScale", "Float", False, False, "1.0"),
        ("LastCount", "Integer", False, False, None),
        ("TurnUntil", "Float", False, False, None),
        ("PunchUntil", "Float", False, False, None),
        ("SeenStage", "Integer", False, False, None),
        ("Colours", "Array of LinearColor Structure", False, False, None),   # copied from WBP_MinigameHUD
        ("NL", "String", False, False, None),                                 # a newline (set on the defaults)
        ("Who", "String", False, False, None),
        ("Line", "String", False, False, None),
        ("Lines", "String", False, False, None),
        ("LastCallout", "Integer", False, False, "-1"),   # the game state's CalloutId last shown (-1: not yet read)
        ("CalloutUntil", "Float", False, False, "0"),
    ],
}
# pure functions, made before the graphs are written: blueprint -> [names]
FUNCTIONS = {GM: ["SpotFor", "RouteAngle", "LaneSlot", "ToGoalOf", "RankOf", "ShardsOf", "SpaceZ", "IsAhead", "FwdChance", "FarFromAll", "JarLine"],
             DIE: ["Tumbles", "FaceValue"], HUD: ["RoundLine", "PopFace"]}

# Run on Server events: (blueprint, event name)
SERVER_EVENTS = [(PC, "Server_Tour"), (PC, "Server_Roll"), (PC, "Server_Fork"), (PC, "Server_Jar")]
# graph files, in the order they can be written (a graph may only name classes that exist)
GRAPHS = [SPACE, DIE, JAR, CART, GS, GM, HUD, PC]


def _ref(path):
    return {"refPath": path + "." + path.rsplit("/", 1)[1]}


def _bp(path):
    return unreal.load_asset(path)


def _cls(path):
    return unreal.load_asset(path).generated_class()


async def _create(path, parent):
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return False
    folder, name = path.rsplit("/", 1)
    await call_tool(BT + ".Create", folderPath=folder, assetName=name, assetType={"refPath": parent})
    return True


async def _var_names(path):
    r = await call_tool(BT + ".ListVariables", blueprint=_ref(path))
    rows = r["returnValue"] if isinstance(r, dict) else r
    return [v["name"] for v in rows]


async def _variables(path):
    made = []
    have = await _var_names(path)
    for name, typ, rep, editable, default in VARIABLES[path]:
        if name not in have:
            opts = {}
            if default is not None:
                opts["defaultValue"] = default
            await call_tool(BT + ".AddVariable", blueprint=_ref(path), variableName=name, typeName=typ, options=opts)
            made.append(name)
        if rep:
            await call_tool(BT + ".SetVariableReplication", blueprint=_ref(path), variableName=name,
                            replication="Replicated")
        if editable:
            await call_tool(BT + ".SetVariableInstanceEditable", blueprint=_ref(path), variableName=name,
                            bInstanceEditable=True)
    return made


def _components(path, comps):
    """comps: [(name, class)]. Adds missing components under the root."""
    bp = _bp(path)
    subs = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = subs.k2_gather_subobject_data_for_blueprint(bp)
    have = [str(lib.get_variable_name(subs.k2_find_subobject_data_from_handle(h))) for h in handles]
    made = []
    for name, cls in comps:
        if name in have:
            continue
        params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=cls, blueprint_context=bp)
        handle, reason = subs.add_new_subobject(params)
        if not reason.is_empty():
            raise RuntimeError("could not add %s to %s: %s" % (name, path, reason))
        subs.rename_subobject(handle, unreal.Text(name))
        made.append(name)
    return made


def _template(path, name):
    """The component template a Blueprint made, to set its defaults."""
    bp = _bp(path)
    subs = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for h in subs.k2_gather_subobject_data_for_blueprint(bp):
        d = subs.k2_find_subobject_data_from_handle(h)
        if str(lib.get_variable_name(d)) == name:
            return lib.get_object(d)
    return None


async def _compile(path):
    await call_tool(BT + ".CompileBlueprint", blueprint=_ref(path))


def face_models():
    return _components(DIE, [("Mini" + str(i), unreal.StaticMeshComponent) for i in range(6)])


def dress_faces():
    # Reuse the studio's render target input on an unlit surface.
    path = "/Game/BallMania/Board/Materials/M_BoardPortrait"
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        mat = unreal.EditorAssetLibrary.duplicate_asset("/Game/BallMania/Lobby/M_UI_BallPortrait", path)
        mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_SURFACE)
        mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        prop = unreal.MaterialProperty
        lib = unreal.MaterialEditingLibrary
        alpha = lib.get_material_property_input_node(mat, prop.MP_OPACITY)
        mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        lib.connect_material_property(alpha, "", prop.MP_OPACITY_MASK)
    mat = unreal.load_asset(path)
    # Only the photographed silhouette and a white rim. No ready-card circle.
    ink = unreal.find_object(None, mat.get_path_name() + ":MaterialExpressionCustom_0")
    ink.set_editor_property("code", """
float3 color = Texture2DSample(Tex, TexSampler, UV).rgb;
float fill = step(0.0005, max(color.r, max(color.g, color.b)));
float edge = fill;
[unroll] for (int i = 0; i < 12; ++i) {
    float a = i * 0.52359878;
    float2 p = UV + float2(cos(a),sin(a)) * 5.0 / float2(120,150);
    float3 s = Texture2DSample(Tex,TexSampler,saturate(p)).rgb;
    edge = max(edge, step(0.0005, max(s.r, max(s.g,s.b))));
}
return float4(lerp(float3(1,1,1),color,fill),edge);
""")
    unreal.MaterialEditingLibrary.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat, False)
    plane = unreal.load_asset("/Engine/BasicShapes/Plane")
    # Looking toward -X, screen right is -Y and screen down is -Z.
    basis = unreal.Rotator(roll=90, yaw=-90)
    for i, (pitch, yaw) in enumerate([(0,0),(0,-90),(90,0),(-90,0),(0,90),(0,180)]):
        rot = unreal.Rotator(pitch=pitch, yaw=yaw)
        c = _template(DIE, "Mini" + str(i))
        c.set_editor_property("visible", False)
        c.set_editor_property("cast_shadow", False)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("relative_rotation", unreal.MathLibrary.compose_rotators(basis, rot))
        c.set_editor_property("relative_location", unreal.MathLibrary.greater_greater_vector_rotator(unreal.Vector(36.7, 0, 2), rot))
        c.set_editor_property("relative_scale3d", unreal.Vector(.51, .6375, 1))
        c.set_static_mesh(plane)
        c.set_material(0, mat)


async def assets():
    """Every board Blueprint, its variables and components, and the HUD widget (empty until board_hud.py)."""
    log = []
    for path, parent in CLASSES:
        if await _create(path, parent):
            log.append("made " + path)
    if not unreal.EditorAssetLibrary.does_asset_exist(HUD):
        f = unreal.WidgetBlueprintFactory()
        f.set_editor_property("parent_class", unreal.UserWidget)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("WBP_BoardHUD", UI, unreal.WidgetBlueprint, f)
        log.append("made " + HUD)
    log += _components(SPACE, [("Mesh", unreal.StaticMeshComponent)])
    log += face_models()
    log += _components(DIE, [("Mesh", unreal.StaticMeshComponent), ("PlayerDie", unreal.StaticMeshComponent), ("ActiveRing", unreal.StaticMeshComponent)])
    log += jar_parts()
    log += _components(CART, [("Mesh", unreal.StaticMeshComponent)])
    for path in VARIABLES:
        log += await _variables(path)
    for path, names in FUNCTIONS.items():
        for name in names:
            await call_tool(BT + ".AddFunctionGraph", blueprint=_ref(path), graphName=name, flags={"bIsPure": True})
    for path, _ in CLASSES:
        await _compile(path)
    await _compile(HUD)
    await _compile(GI)
    return log


def board_meshes():
    for path, prefix, names in [(SPACE, "Space_", ("Blank", "Blue", "Red", "Loss", "Arch")), (DIE, "Die", ("Gold", "Silver"))]:
        obj = unreal.get_default_object(_cls(path))
        for name in names:
            mesh = unreal.load_asset("/Game/BallMania/Art/Stylised/Kit/" + ("SM_Magma_StartArch" if name == "Arch" else "SM_Board_" + prefix + name))
            assert mesh, name
            obj.set_editor_property(name, mesh)
        unreal.EditorAssetLibrary.save_asset(path, False)


def jar_parts():
    parts = ["Mesh", "Beam", "Filling", "Aura", "Cookie", "Flash", "Lid", "Halo", "Flare"] + ["Crumb%d" % i for i in range(14)]
    return _components(JAR, [(n, unreal.StaticMeshComponent) for n in parts] + [("Rumble", unreal.AudioComponent)])


def cookie_meshes():
    parts = [("Filling", "SM_Board_BiscuitFill"), ("Cookie", "SM_Pickup_Cookie"), ("Flash", "SM_Blast_Ring"), ("Lid", "SM_Board_BiscuitLid"),
             ("Flare", "SM_Blast_Ring"), ("Halo", "SM_Board_CookieHalo")]
    for name, mesh in parts + [("Crumb%d" % i, "SM_Pickup_Cookie") for i in range(14)]:
        c = _template(JAR, name)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("generate_overlap_events", False)
        c.set_static_mesh(unreal.load_asset("/Game/BallMania/Art/Stylised/Kit/" + mesh))
        c.set_editor_property("visible", False)
        c.set_editor_property("cast_shadow", False)
    _template(JAR, "Mesh").set_static_mesh(unreal.load_asset("/Game/BallMania/Art/Stylised/Kit/SM_Board_BiscuitCrock"))
    aura = _template(JAR, "Aura")
    aura.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
    aura.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    aura.set_editor_property("generate_overlap_events", False)
    aura.set_editor_property("cast_shadow", False)
    aura.set_absolute(True, True, True)
    aura.set_material(0, unreal.load_asset("/Game/BallMania/Board/Materials/M_JarAura"))
    _template(JAR, "Beam").set_material(0, unreal.load_asset("/Game/BallMania/Board/Materials/M_JarShaft"))
    sound = _template(JAR, "Rumble")
    sound.set_editor_property("auto_activate", False)
    sound.set_sound(unreal.load_asset("/Game/BallMania/Audio/S_Roll_Loop"))
    unreal.get_default_object(_cls(JAR)).set_editor_property("BurstCue", unreal.load_asset("/Game/BallMania/Audio/S_Bomb_Boom"))
    _template(JAR, "Flash").set_absolute(True, True, True)
    unreal.get_default_object(_cls(JAR)).set_editor_property("CatchCue", unreal.load_asset("/Game/BallMania/Audio/S_Garden_Pop"))
    unreal.EditorAssetLibrary.save_asset(JAR, False)


def defaults():
    cookie_meshes()
    dress_faces()
    """Class defaults and component settings. Run after the Blueprints compile."""
    board_meshes()
    kit = "/Game/BallMania/Art/Stylised/Kit/"
    for path, name, mesh in ((SPACE, "Mesh", None), (DIE, "Mesh", "SM_Board_Die"), (DIE, "PlayerDie", "SM_Board_PlayerDie"),
                             (DIE, "ActiveRing", "SM_Blast_Ring"),
                             (JAR, "Mesh", "SM_Board_BiscuitCrock"), (JAR, "Beam", "SM_Board_JarBeam"),
                             (CART, "Mesh", "SM_Magma_MineCart")):
        c = _template(path, name)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("generate_overlap_events", False)
        if mesh:
            c.set_static_mesh(unreal.load_asset(kit + mesh))
            c.set_editor_property("cast_shadow", name != "Beam")
    _template(DIE, "ActiveRing").set_absolute(True, True, True)
    _template(DIE, "ActiveRing").set_editor_property("cast_shadow", False)
    _template(DIE, "PlayerDie").set_editor_property("visible", False)
    _template(JAR, "Mesh").set_editor_property("relative_location", unreal.Vector(0, 0, 260))
    for path in (JAR, CART):
        unreal.get_default_object(_cls(path)).set_editor_property("replicates", False)
    d = unreal.get_default_object(_cls(DIE))
    d.set_editor_property("replicates", False)
    # value N's face to +X (die faces in Unreal axes: +X 1, -Y 2, +Z 3, -Z 4, +Y 5, -X 6)
    d.set_editor_property("FaceRots", [unreal.Rotator(), unreal.Rotator(), unreal.Rotator(yaw=90),
                                       unreal.Rotator(pitch=-90), unreal.Rotator(pitch=90), unreal.Rotator(yaw=-90),
                                       unreal.Rotator(yaw=180)])
    gm = unreal.get_default_object(_cls(GM))
    gm.set_editor_property("JarCost",15)
    gm.set_editor_property("StartTokens",15)
    gm.set_editor_property("PickTime", 2.1)
    gm.set_editor_property("RollDuration", 2.1)
    gm.set_editor_property("MaxRounds", 9)
    gm.set_editor_property("HopTime", 0.47)
    gm.set_editor_property("HopHeight", 0)
    unreal.get_default_object(_cls(PS)).set_editor_property("net_update_frequency", 60)
    gm.set_editor_property("game_state_class", _cls(GS))
    gm.set_editor_property("player_state_class", _cls(PS))
    gm.set_editor_property("player_controller_class", _cls(PC))
    gm.set_editor_property("bRespawnOnFall", True)
    if unreal.EditorAssetLibrary.does_asset_exist(DEFINITION):
        gm.set_editor_property("Definition", unreal.load_asset(DEFINITION))
    # the island's middle (magma_layout ISLAND_C) at sea level: the overview camera circles it
    gm.set_editor_property("ArenaCentre", unreal.Vector(200.0, 200.0, 0.0))     # to_ue(2, -2)
    hud = unreal.get_default_object(_cls(HUD))
    hud.set_editor_property("NL", "\n")
    mg_hud = unreal.get_default_object(unreal.load_asset("/Game/BallMania/UI/WBP_MinigameHUD").generated_class())
    hud.set_editor_property("Colours", mg_hud.get_editor_property("Colours"))
    d.set_editor_property("Colours", mg_hud.get_editor_property("Colours"))
    gi = unreal.get_default_object(_cls(GI))
    if unreal.EditorAssetLibrary.does_asset_exist(DEFINITION):
        gi.set_editor_property("BoardDef", unreal.load_asset(DEFINITION))
        gi.set_editor_property("RaceDef", unreal.load_asset(DEFINITION))
        gi.set_editor_property("CraterDef", unreal.load_asset(CRATER))
    unreal.EditorAssetLibrary.save_asset(GI, False)
    pc = unreal.get_default_object(_cls(PC))
    pc.set_editor_property("bCanJump", False)
    pc.set_editor_property("bCanBoost", False)
    for path, _ in CLASSES:
        unreal.EditorAssetLibrary.save_asset(path, False)
    unreal.EditorAssetLibrary.save_asset(HUD, False)


def definition():
    """DA_Board_MagmaFoundry: the intro card's words. It lives outside Minigames/Definitions, so it is not a game in
    the minigame list."""
    if not unreal.EditorAssetLibrary.does_asset_exist(DEFINITION):
        cls = _cls(MG + "/BP_MinigameDefinition")
        f = unreal.DataAssetFactory()
        f.set_editor_property("data_asset_class", cls)
        folder, name = DEFINITION.rsplit("/", 1)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, cls, f)
    da = unreal.load_asset(DEFINITION)
    for key, value in [("DisplayName", "MAGMA FOUNDRY"), ("Tagline", "Climb the volcano"),
                       ("HowToPlay", "Race to the temple, or open the most cookie jars!"),
                       ("MapPath", "/Game/BallMania/Board/Maps/Board_MagmaFoundry"),
                       ("MinPlayers", 1), ("MaxPlayers", 12), ("Enabled", True),
                       ("AccentColour", unreal.LinearColor(1.0, 0.35, 0.05, 1.0))]:
        da.set_editor_property(key, value)
    unreal.EditorAssetLibrary.save_asset(DEFINITION, False)
    crater_definition()


def crater_definition():
    lib = unreal.EditorAssetLibrary
    if not lib.does_asset_exist(CRATER):
        assert lib.duplicate_asset(DEFINITION, CRATER)
    da = unreal.load_asset(CRATER)
    for key,value in [("DisplayName","THE CRATER"),("Tagline","Chase the jar"),
                      ("HowToPlay","Choose your route around the loop. Open jars for 15 shards or skip to keep moving."),
                      ("MapPath","/Game/BallMania/Board/Maps/Board_MagmaLoop")]:
        da.set_editor_property(key,value)
    lib.save_asset(CRATER,False)


async def crater_schema():
    _not_playing()
    crater_definition()
    log = {}
    for path in [SPACE, PS, GS, GI, GM, PC]:
        log[path] = await _variables(path)
        await _compile(path)
        obj = unreal.get_default_object(_cls(path))
        if path == GI:
            obj.set_editor_property("RaceDef",unreal.load_asset(DEFINITION))
            obj.set_editor_property("CraterDef",unreal.load_asset(CRATER))
        if path == GM:
            obj.set_editor_property("StartTokens",15)
            obj.set_editor_property("JarCost",15)
        unreal.EditorAssetLibrary.save_asset(path,False)
    return log


async def write_graph(path):
    name = path.rsplit("/", 1)[1]
    text = open(os.path.join(DSL_DIR, name + ".bp"), encoding="utf-8").read()
    await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=path + "." + name, dsl=text)
    return name


async def server_events():
    """Server RPCs: the DSL doesn't carry replication, so set it on each custom event node, found by its name."""
    out = []
    for path, event in SERVER_EVENTS:
        name = path.rsplit("/", 1)[1]
        for n in range(64):
            node = unreal.find_object(None, "%s.%s:EventGraph.K2Node_CustomEvent_%d" % (path, name, n))
            if node is None:
                continue
            info = await call_tool(BT + ".GetNodeInfos", nodes=[{"refPath": node.get_path_name()}])
            rows = info["returnValue"] if isinstance(info, dict) else info
            if rows and rows[0]["reference"] == "entry Custom|" + event:
                await call_tool(BT + ".SetEventReplication", eventNode={"refPath": node.get_path_name()},
                                replication="RunOnServer", bReliable=True)
                rep = await call_tool(BT + ".GetEventReplication", eventNode={"refPath": node.get_path_name()})
                out.append("%s %s" % (event, rep))
    return out


async def write_graphs(only=None):
    _not_playing()
    done = []
    for path in GRAPHS:
        if only and path.rsplit("/", 1)[1] not in only:
            continue
        done.append(await write_graph(path))
        if path == HUD:
            await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.CompileWidgetBlueprint",
                            widgetBlueprint=_ref(path))
        else:
            await _compile(path)
        unreal.EditorAssetLibrary.save_asset(path, False)
    if only and PC.rsplit("/", 1)[1] not in only:
        return done
    done += await server_events()
    for path, _ in CLASSES:
        if only and path != PC:
            continue
        await _compile(path)
        unreal.EditorAssetLibrary.save_asset(path, False)
    return done


def _not_playing():
    # during Play In Editor does_asset_exist says False for everything and compiling Blueprints crashed the editor
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop Play In Editor first")


async def setup():
    _not_playing()
    log = await assets()
    definition()
    defaults()
    return log
