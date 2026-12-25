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
  BP_BoardForkArrows  the two arrows lying on the ground at a fork, the chosen one sliding and yellow; local
  BP_BoardRoute   the gold glints along the turn player's shortest route to the jar (or the temple); local
  BP_BoardShardBurst  shards flying into a piece's ball (gained) or thrown out of it (lost); local, one per change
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
FORKARROWS = CORE + "/BP_BoardForkArrows"
ROUTE = CORE + "/BP_BoardRoute"
SHARDS = CORE + "/BP_BoardShardBurst"
LIFE = CORE + "/BP_BoardLife"
RULES = MG + "/BP_MatchRules"
HUD = UI + "/WBP_BoardHUD"
CRATER = "/Game/BallMania/Board/DA_Board_MagmaLoop"
DEFINITION = "/Game/BallMania/Board/DA_Board_MagmaFoundry"

# (blueprint, parent class path)
CLASSES = [
    (SPACE, "/Script/Engine.Actor"),
    (DIE, "/Script/Engine.Actor"),
    (JAR, "/Script/Engine.Actor"),
    (CART, "/Script/Engine.Actor"),
    (FORKARROWS, "/Script/Engine.Actor"),
    (ROUTE, "/Script/Engine.Actor"),
    (SHARDS, "/Script/Engine.Actor"),
    (LIFE, "/Script/Engine.Actor"),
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
        ("Painted", "Boolean", False, False, None),       # unused since 25 December 2026
        ("FaceKey", "Integer", False, False, "0"),        # the six faces of the player die as one number (0: number die)
        ("PaintedKey", "Integer", False, False, "0"),     # the FaceKey last painted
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
    FORKARROWS: [
        ("Grow", "Float", False, False, "0"),
        ("ShownPick", "Integer", False, False, "-1"),     # the highlighted way as this machine shows it
        ("ShownFork", SPACE_REF, False, False, None),
        ("LocalFork", SPACE_REF, False, False, None),     # the fork this machine's chooser is hovering on (BP_Board_PC)
        ("LocalPick", "Integer", False, False, "-1"),     # and their highlight, shown with no network delay
        ("Size0", "Float", False, False, "0"),
        ("Size1", "Float", False, False, "0"),
        ("Body0", "MaterialInstanceDynamic Object Reference", False, False, None),
        ("Body1", "MaterialInstanceDynamic Object Reference", False, False, None),
        ("Spark0", "MaterialInstanceDynamic Object Reference", False, False, None),
        ("Spark1", "MaterialInstanceDynamic Object Reference", False, False, None),
    ],
    ROUTE: [
        ("Key", "String", False, False, None),            # what the trail was built for; a change rebuilds it
        ("Points", "Array of Vector Structure", False, False, None),
        ("Cur", SPACE_REF, False, False, None),
        ("Done", "Boolean", False, False, None),
        ("Total", "Float", False, False, "0"),
        ("NextAt", "Float", False, False, "0"),
        ("SegStart", "Float", False, False, "0"),
        ("Skip", "Float", False, False, "130"),
        ("StartLoc", "Vector", False, False, None),
        ("GlintMat", "MaterialInstanceDynamic Object Reference", False, False, None),
        ("Built", "String", False, False, None),          # the Key the glints were last built for
        ("JarIndex", "Integer", False, False, "-1"),
        ("Here", SPACE_REF, False, False, None),
        ("Way", "Integer", False, False, "0"),
        ("At", "Float", False, False, "0"),
    ],
    SHARDS: [
        ("Piece", "/Game/BallMania/Core/Characters/BP_Character Object Reference", False, False, None),
        ("Count", "Integer", False, False, "0"),          # shards shown, 1 to 10
        ("Gain", "Boolean", False, False, None),          # in to the ball; else out of it
        ("Born", "Float", False, False, "0"),
        ("Seed", "Float", False, False, "0"),             # a random turn for the golden-angle spread
        ("Origin", "Vector", False, False, None),         # the ball's middle when it began (a loss throws from here)
        ("Floor", "Float", False, False, "0"),            # ground height under the ball (a loss's shards lie here)
        ("Played", "Boolean", False, False, None),
        ("GainCue", "SoundBase Object Reference", False, False, None),
        ("LossCue", "SoundBase Object Reference", False, False, None),
    ],
    RULES: [
        ("RankedCount", "Integer", False, False, "0"),    # ApplyBoardResults: players the minigame ranked
    ],
    PS: [
        ("Trail", "Array of Integer", False, False, None),
        ("ToJar", "Integer", True, False, "0"),

        ("OpeningFace", "Integer", True, False, None),
        ("OpeningReady", "Boolean", True, False, None),   # pressed {jump} on the opening screen (stage 12)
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
        # shard bursts (BP_Board_GS.WatchShards): the minigame's payout on arrival (server), and per machine what was
        # last shown and when the player was first seen (-1 not yet)
        ("ShardPayout", "Integer", True, False, "0"),
        ("ShardSeen", "Integer", False, False, "0"),
        ("ShardSince", "Float", False, False, "-1"),
        ("Piece", "/Game/BallMania/Core/Characters/BP_Character Object Reference", True, False, None),
    ],
    LIFE: [        # one piece's look, moods and hops (Saved/playtest25/board-life/plan.md); all local
        ("State", "/Game/BallMania/Board/Core/BP_Board_GS Object Reference", False, False, None),
        ("Who", "/Game/BallMania/Board/Core/BP_Board_PS Object Reference", False, False, None),
        ("Piece", "/Game/BallMania/Core/Characters/BP_Character Object Reference", False, False, None),
        ("LookAct", "/Game/BallMania/Board/Core/BP_Board_PS Object Reference", False, False, None),
        ("ActSeen", "/Game/BallMania/Board/Core/BP_Board_PS Object Reference", False, False, None),
        ("Picked", "/Game/BallMania/Board/Core/BP_Board_PS Object Reference", False, False, None),
        ("Mate", "/Game/BallMania/Board/Core/BP_BoardLife Object Reference", False, False, None),
        ("Cam", "Vector", False, False, None),
        ("MyPos", "Vector", False, False, None),
        ("ActPos", "Vector", False, False, None),
        ("Step", "Vector", False, False, None),
        ("ActStep", "Vector", False, False, None),
        ("Ahead", "Vector", False, False, None),
        ("Lean", "Vector", False, False, None),
        ("Spot", "Vector", False, False, None),
        ("View", "Vector", False, False, None),
        ("Gaze", "Vector", False, False, None),
        ("Flat", "Vector", False, False, None),
        ("bReady", "Boolean", False, False, None),
        ("bFocus", "Boolean", False, False, None),
        ("bSwap", "Boolean", False, False, None),
        ("bMine", "Boolean", False, False, None),
        ("bDie", "Boolean", False, False, None),
        ("bCookie", "Boolean", False, False, None),
        ("bBounce", "Boolean", False, False, None),
        ("bLook", "Boolean", False, False, None),
        ("bThrower", "Boolean", False, False, None),
        ("bOverhead", "Boolean", False, False, None),
        ("bBusy", "Boolean", False, False, None),
        ("bRated", "Boolean", False, False, None),
        ("bMore", "Boolean", False, False, None),
        ("bPassed", "Boolean", False, False, None),
        ("bQuick", "Boolean", False, False, None),
        ("bFree", "Boolean", False, False, None),
        ("Stage", "Integer", False, False, "0"),
        ("SeenStage", "Integer", False, False, "0"),
        ("SeenPick", "Integer", False, False, "0"),
        ("SeenShard", "Integer", False, False, "0"),
        ("SeenJars", "Integer", False, False, "0"),
        ("Topic", "Integer", False, False, "0"),
        ("Want", "Integer", False, False, "0"),
        ("WantSeen", "Integer", False, False, "0"),
        ("ReHops", "Integer", False, False, "0"),
        ("Change", "Integer", False, False, "0"),
        ("HopsLeft", "Integer", False, False, "0"),
        ("GlanceKind", "Integer", False, False, "0"),
        ("Shown", "Integer", False, False, "0"),
        ("Fork", "Integer", False, False, "0"),
        ("ReKind", "Integer", False, False, "-1"),
        ("EndAt", "Float", False, False, "-1"),
        ("WiggleAt", "Float", False, False, "-10"),
        ("MateGap", "Float", False, False, "100000"),
        ("Players", "Float", False, False, "1"),
        ("Lag", "Float", False, False, "0.3"),
        ("Seed", "Float", False, False, "0"),
        ("Dt", "Float", False, False, "0"),
        ("Now", "Float", False, False, "0"),
        ("Born", "Float", False, False, "0"),
        ("MySpeed", "Float", False, False, "0"),
        ("ActSpeed", "Float", False, False, "0"),
        ("ActGap", "Float", False, False, "0"),
        ("ThrowT", "Float", False, False, "0"),
        ("CamYaw", "Float", False, False, "0"),
        ("RelNow", "Float", False, False, "0"),
        ("PitchNow", "Float", False, False, "0"),
        ("RelWant", "Float", False, False, "0"),
        ("PitchWant", "Float", False, False, "0"),
        ("Turn", "Float", False, False, "0"),
        ("Toward", "Float", False, False, "0"),
        ("Rate", "Float", False, False, "0"),
        ("Roll", "Float", False, False, "0"),
        ("ReFor", "Float", False, False, "0"),
        ("ReAt", "Float", False, False, "0"),
        ("ReHigh", "Float", False, False, "0"),
        ("DizzyUntil", "Float", False, False, "0"),
        ("Flown", "Float", False, False, "0"),
        ("NextCheer", "Float", False, False, "0"),
        ("NextMate", "Float", False, False, "0"),
        ("WantAt", "Float", False, False, "0"),
        ("GlanceUntil", "Float", False, False, "0"),
        ("NextGlance", "Float", False, False, "0"),
        ("SpotYaw", "Float", False, False, "0"),
        ("SpotPitch", "Float", False, False, "0"),
        ("NextFidget", "Float", False, False, "0"),
        ("HopAt", "Float", False, False, "0"),
        ("HopAsked", "Float", False, False, "0"),
        ("HopTop", "Float", False, False, "0"),
        ("HopT", "Float", False, False, "0"),
        ("Lift", "Float", False, False, "0"),
        ("Squash", "Float", False, False, "0"),
        ("LookRate", "Float", False, False, "6.0"),
        ("FollowRate", "Float", False, False, "11.0"),
        ("TurnMost", "Float", False, False, "420.0"),
        ("BackShare", "Float", False, False, "0.3"),
        ("UpMost", "Float", False, False, "50.0"),
        ("DownMost", "Float", False, False, "-25.0"),
        ("LagLeast", "Float", False, False, "0.1"),
        ("LagMost", "Float", False, False, "0.6"),
        ("GlanceLeast", "Float", False, False, "2.5"),
        ("GlanceMost", "Float", False, False, "6.0"),
        ("WaitGlance", "Float", False, False, "3.5"),
        ("FidgetLeast", "Float", False, False, "14.0"),
        ("FidgetMost", "Float", False, False, "30.0"),
        ("PassReach", "Float", False, False, "320.0"),
        ("JumpReach", "Float", False, False, "190.0"),
        ("StartleShare", "Float", False, False, "0.6"),
        ("LeanMost", "Float", False, False, "14.0"),
        ("HopTime", "Float", False, False, "0.34"),
        ("PassHop", "Float", False, False, "20.0"),
        ("IdleHop", "Float", False, False, "12.0"),
        ("JoyHop", "Float", False, False, "28.0"),
        ("DizzyAfter", "Float", False, False, "250.0"),
        ("DizzyFor", "Float", False, False, "2.0"),
        ("CheerFor", "Float", False, False, "8.0"),
    ],
    GS: [
        ("LifeWho", "Array of PlayerState Object Reference", False, False, None),
        ("Lives", "Array of /Game/BallMania/Board/Core/BP_BoardLife Object Reference", False, False, None),
        ("LifeRow", "Integer", False, False, "0"),
        ("Distances", "Array of Integer", True, False, None),
        ("EdgeType", "Integer", True, False, None),
        ("EdgeStart", "Vector", True, False, None),
        ("EdgeEnd", "Vector", True, False, None),
        ("Price", "Integer", True, False, "15"),          # the turn player's jar price (JarPrice), set before stage 9
        ("JarBase", "Integer", True, False, "15"),        # GM JarCost and JarStep, for every machine's HUD
        ("JarStep", "Integer", True, False, "0"),
        ("ForkPick", "Integer", True, False, "-1"),       # the highlighted arrow at a fork (0 Next, 1 AltNext)
        ("bRouteGuide", "Boolean", True, False, "true"),  # draw the gold route glints (BP_BoardRoute)
        ("ForkArrows", FORKARROWS + " Object Reference", False, False, None),
        ("Route", ROUTE + " Object Reference", False, False, None),
        ("ViewPC", "PlayerController Object Reference", False, False, None),   # whose camera the pucks face

        ("EventDie", "Integer", True, False, "0"),        # which die waits at stage 14: 7 the player die, 8 the number die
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
        ("Stage", "Integer", True, False, "0"),          # 0 between turns, 1 roll, 2 reveal, 3 move, 4 fork, 5 land, 6 goal, 7 pick, 8 amount, 9 jar, 10 forced, 11 throw, 12 tour, 13 opening rolls, 14 an event's die waits for the press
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
        # the opening fly-through (GM StartIntro, PC IntroPose), in server time and degrees round MapCentre
        ("IntroAt", "Float", True, False, "0"),
        ("IntroEnd", "Float", True, False, "0"),          # 0: not started yet (the camera waits at its first pose)
        ("IntroStartYaw", "Float", True, False, "147"),
        ("IntroSweep", "Float", True, False, "0"),
        ("IntroOrbit", "Float", True, False, "0"),
        ("IntroGlide", "Float", True, False, "0"),
        ("IntroHold", "Float", True, False, "0"),
        ("IntroFocus", "Vector", True, False, None),       # the jar, or the temple when racing
        ("MapCentre", "Vector", False, False, None),       # MeasureMap: from the spaces, on every machine
        ("MapMin", "Vector", False, False, None),
        ("MapMax", "Vector", False, False, None),
        ("MapRadius", "Float", False, False, "0"),
    ],
    GM: [
        ("RoutePoints", "Array of Vector Structure", False, False, None),
        ("SearchQueue", "Array of " + SPACE_REF, False, False, None),
        ("Depths", "Array of Integer", False, False, None),
        # effects that chain with cookie jars, and the jar's fair-race draw (24 December 2026)
        ("ChainSeen", "Array of Integer", False, False, None),       # spaces that have gone off this turn, by Index
        ("ChainLinks", "Integer", False, False, "0"),
        ("ChainMax", "Integer", False, True, "6"),                    # safety cap: links in one turn
        ("JarBuyer", PS + " Object Reference", False, False, None),   # who just bought, while the new jar is placed
        ("JarSeats", "Array of " + PS + " Object Reference", False, False, None),
        ("JarRanks", "Array of Integer", False, False, None),
        ("JarCosts", "Array of Integer", False, False, None),         # moves to every space, one row per JarSeats entry
        ("JarSites", "Array of " + SPACE_REF, False, False, None),
        ("JarScores", "Array of Float", False, False, None),
        ("JarBest", "Float", False, False, "0"),
        ("JarCut", "Float", False, False, "0"),
        ("JarNear", "Integer", False, False, "0"),
        ("RowWait", "Integer", False, False, "0"),
        ("RowLeft", "Integer", False, False, "0"),
        ("SiteSeat", "Integer", False, False, "0"),
        ("SiteTaken", "Boolean", False, False, None),
        ("SiteCost", "Integer", False, False, "0"),
        ("SiteFirst", "Integer", False, False, "0"),
        ("SiteNext", "Integer", False, False, "0"),
        ("SiteOther", "Integer", False, False, "0"),
        ("SiteBuyer", "Integer", False, False, "0"),
        ("SiteSum", "Integer", False, False, "0"),
        ("SiteFront", "Integer", False, False, "0"),
        ("SiteBack", "Integer", False, False, "0"),
        ("SiteScore", "Float", False, False, "0"),
        ("BestJarScore", "Integer", False, False, None),    # unused since 24 December 2026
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
        ("PoseCount", "Integer", False, False, "0"),      # balls on the winner's space at the end of a match (PoseWinner)
        ("PoseNext", "Integer", False, False, "0"),
        ("HopPS", PS + " Object Reference", False, False, None),
        ("HopSpace", SPACE_REF, False, False, None),
        ("HopFrom", "Vector", False, False, None),
        ("HopTo", "Vector", False, False, None),
        ("HopStart", "Float", False, False, "0"),
        ("EndWait", "Float", False, False, "0"),
        ("Better", "Integer", False, False, "0"),
        ("TmpOrder", "Array of PlayerState Object Reference", False, False, None),
        ("MaxRounds", "Integer", False, True, "9"),
        ("StartTokens", "Integer", False, True, "5"),    # cookie shards each player starts a cookie jar game with
        # 0: no time limit (21 Dec 2026). Above 0 only for test scripts: the game then acts for an idle player
        ("RollWait", "Float", False, True, "0"),
        ("ForkWait", "Float", False, True, "0"),
        ("EventWait", "Float", False, True, "0"),         # the same for an event's die (stage 14); 0: RollWait counts there too
        ("HopTime", "Float", False, False, "0.47"),  # legacy, speed now controls travel
        ("HopHeight", "Float", False, True, "0"),
        ("bMinigames", "Boolean", False, True, "true"),   # a minigame after each round sets the next turn order
        ("SpaceList", "Array of " + SPACE_REF, False, False, None),   # the board's spaces by Index
        ("bResume", "Boolean", False, False, None),       # back from a minigame: pieces and order come from the game instance
        ("JarCost", "Integer", False, True, "15"),        # cookie shards to open your first jar (Tools/board_economy_sim.py)
        ("JarStep", "Integer", False, True, "0"),         # added to the price for each jar the buyer already has (0: flat)
        ("JarWait", "Float", False, True, "0"),           # 0: no time limit at the jar (test scripts may set one)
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
        ("IntroTarget", "Vector", False, False, None),
        ("IntroTurn", "Float", False, False, "0"),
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
        ("LastGoal", "Vector", False, False, None),
        ("IntroEye", "Vector", False, False, None),
        ("IntroLook", "Vector", False, False, None),
        ("bInIntro", "Boolean", False, False, None),
        ("AutoStage", "Integer", False, False, "-1"),     # DevBoard: a test player's last seen stage, and when it acts
        ("AutoAt", "Float", False, False, "0"),
        ("ViewClock", "Float", False, False, "0"),       # TickClock: server time as this camera plays it, smoothed
        # the fork arrows (ForkInput): the local highlight, what was last sent, the stick edge and the mouse
        ("ForkSeen", SPACE_REF, False, False, None),
        ("ForkHover", "Integer", False, False, "-1"),
        ("ForkSent", "Integer", False, False, "-1"),
        ("StickHeld", "Boolean", False, False, None),
        ("LastMouse", "Vector2D", False, False, None),
        ("bMouseMoved", "Boolean", False, False, None),   # ForkMouse: the mouse moved this frame (delta or position)
        ("bForkMouse", "Boolean", False, False, None),
        ("MouseOver", "Integer", False, False, "-1"),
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
        ("Missing", "Integer", False, False, "0"),        # players not yet ready on the opening screen
        ("bMeReady", "Boolean", False, False, None),
    ],
}
# pure functions, made before the graphs are written: blueprint -> [names]
FUNCTIONS = {GM: ["SpotFor", "RouteAngle", "LaneSlot", "ToGoalOf", "RankOf", "ShardsOf", "SpaceZ", "IsAhead", "FwdChance", "FarFromAll", "JarLine", "GoalSpot", "JarPrice"],
             DIE: ["Tumbles", "FaceValue"], HUD: ["RoundLine", "PopFace"],
             SPACE: ["ExitCost", "BestExit", "ExitDir", "ArrowDir"], RULES: ["BoardShards"]}

# Run on Server events: (blueprint, event name)
SERVER_EVENTS = [(PC, "Server_Tour"), (PC, "Server_Roll"), (PC, "Server_Fork"), (PC, "Server_ForkHover"), (PC, "Server_Jar")]
# graph files, in the order they can be written (a graph may only name classes that exist)
GRAPHS = [SPACE, DIE, JAR, CART, FORKARROWS, ROUTE, SHARDS, LIFE, GS, GM, HUD, PC]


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
    log += _components(FORKARROWS, [("Arrow0", unreal.StaticMeshComponent), ("Arrow1", unreal.StaticMeshComponent)])
    log += _components(ROUTE, [("Glints", unreal.InstancedStaticMeshComponent)])
    log += _components(SHARDS, [("Shard%d" % i, unreal.StaticMeshComponent) for i in range(10)]
                       + [("Crumb%d" % i, unreal.StaticMeshComponent) for i in range(4)])
    for path in VARIABLES:
        log += await _variables(path)
    for path, names in FUNCTIONS.items():
        for name in names:
            await call_tool(BT + ".AddFunctionGraph", blueprint=_ref(path), graphName=name, flags={"bIsPure": True})
    for path, _ in CLASSES:
        await _compile(path)
    await _compile(HUD)
    await _compile(GI)
    await _compile(RULES)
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


GLINT_MAT = "/Game/BallMania/Board/Materials/M_Board_RouteGlint"


def route_material():
    """M_Board_RouteGlint: unlit additive gold for the route glints (BP_BoardRoute's instanced mesh). Per-instance
    custom data 0 is metres along the route from the turn player's space. A soft pulse rolls toward the jar (one every
    6 m at 3.5 m/s), glints past 40 m fade to 35%, each bobs 4 cm, and those behind the rolling piece (scalar Cut, m)
    are dark. Strength scales it all (kept low: art direction, effects subtle). Safe to run again: it rebuilds."""
    lib = unreal.MaterialEditingLibrary
    folder, name = GLINT_MAT.rsplit("/", 1)
    if unreal.EditorAssetLibrary.does_asset_exist(GLINT_MAT):
        mat = unreal.load_asset(GLINT_MAT)
        lib.delete_all_material_expressions(mat)
    else:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    data = lib.create_material_expression(mat, unreal.MaterialExpressionPerInstanceCustomData, -900, 0)
    data.set_editor_property("data_index", 0)
    time = lib.create_material_expression(mat, unreal.MaterialExpressionTime, -900, 150)
    params = {}
    for i, (pname, value) in enumerate((("Cut", 0.0), ("Strength", 1.0))):
        node = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, 300 + 120 * i)
        node.set_editor_property("parameter_name", pname)
        node.set_editor_property("default_value", value)
        params[pname] = node
    glow = lib.create_material_expression(mat, unreal.MaterialExpressionCustom, -450, 0)
    bob = lib.create_material_expression(mat, unreal.MaterialExpressionCustom, -450, 350)
    for node, ins, code, out in (
            (glow, ("D", "T", "Cut", "Strength"), """
float pulse = saturate(1 - abs(frac((D - T * 3.5) / 6) - 0.5) * 6);
float fade = lerp(1, 0.35, saturate((D - 40) / 20));
return float3(1.0, 0.72, 0.25) * (0.35 + 0.9 * pulse) * fade * step(Cut, D) * Strength;
""", unreal.MaterialProperty.MP_EMISSIVE_COLOR),
            (bob, ("D", "T"), "return float3(0, 0, 4 * sin(T * 3 + D * 1.7));", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)):
        pins = []
        for n in ins:
            pin = unreal.CustomInput()
            pin.set_editor_property("input_name", n)
            pins.append(pin)
        node.set_editor_property("inputs", pins)
        node.set_editor_property("code", code)
        node.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        src = {"D": data, "T": time, "Cut": params["Cut"], "Strength": params["Strength"]}
        for n in ins:
            assert lib.connect_material_expressions(src[n], "", node, n), n
        assert lib.connect_material_property(node, "", out)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat, False)
    return mat


def wayfinding():
    """Component defaults for the fork arrows and the route glints (meshes from Tools/blender/assets/board_wayfinding.py,
    imported with kit_import.import_kit("board_wayfinding")): no collision, no shadows, hidden until used."""
    kit = "/Game/BallMania/Art/Stylised/Kit/"
    for name in ("Arrow0", "Arrow1"):
        c = _template(FORKARROWS, name)
        c.set_static_mesh(unreal.load_asset(kit + "SM_Board_ForkArrow"))
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("generate_overlap_events", False)
        c.set_editor_property("cast_shadow", False)
        c.set_editor_property("visible", False)
        c.set_absolute(True, True, True)
    g = _template(ROUTE, "Glints")
    g.set_static_mesh(unreal.load_asset(kit + "SM_Board_RouteGlint"))
    g.set_material(0, route_material())
    g.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    g.set_editor_property("generate_overlap_events", False)
    g.set_editor_property("cast_shadow", False)
    g.set_editor_property("num_custom_data_floats", 1)
    g.set_absolute(True, True, True)
    for path in (FORKARROWS, ROUTE):
        unreal.EditorAssetLibrary.save_asset(path, False)


def shard_burst():
    """BP_BoardShardBurst's ten flying crumbs (the player-facing name for shards since 22 December 2026): mostly
    SM_Board_CookieShard_Crumb, with every fourth a small chipped wedge (A/B/C, drawn at 0.4 of a crumb's size by the
    graph) so the pile reads as cookie, plus four smaller crumbs for a loss's debris. Their own MI_Kit_CookieShard_*
    slot materials (any saved override cleared), no collision, no shadows, hidden until flown; the burst itself isn't
    replicated (each machine spawns its own from MatchPoints)."""
    kit = "/Game/BallMania/Art/Stylised/Kit/"
    names = [("Shard%d" % i, "SM_Board_CookieShard_" + ("ABC"[(i // 4) % 3] if i % 4 == 3 else "Crumb"))
             for i in range(10)]
    names += [("Crumb%d" % i, "SM_Board_CookieShard_Crumb") for i in range(4)]
    for name, mesh in names:
        c = _template(SHARDS, name)
        c.set_static_mesh(unreal.load_asset(kit + mesh))
        c.set_editor_property("override_materials", [])
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("generate_overlap_events", False)
        c.set_editor_property("cast_shadow", False)
        c.set_editor_property("visible", False)
        c.set_absolute(True, True, True)
    d = unreal.get_default_object(_cls(SHARDS))
    d.set_editor_property("replicates", False)
    d.set_editor_property("GainCue", unreal.load_asset("/Game/BallMania/Audio/S_Garden_Gold"))
    d.set_editor_property("LossCue", unreal.load_asset("/Game/BallMania/Audio/S_CookieCrack_01"))
    unreal.EditorAssetLibrary.save_asset(SHARDS, False)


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
    for path in (JAR, CART, FORKARROWS, ROUTE):
        unreal.get_default_object(_cls(path)).set_editor_property("replicates", False)
    wayfinding()
    shard_burst()
    d = unreal.get_default_object(_cls(DIE))
    d.set_editor_property("replicates", False)
    # value N's face to +X (die faces in Unreal axes: +X 1, -Y 2, +Z 3, -Z 4, +Y 5, -X 6)
    d.set_editor_property("FaceRots", [unreal.Rotator(), unreal.Rotator(), unreal.Rotator(yaw=90),
                                       unreal.Rotator(pitch=-90), unreal.Rotator(pitch=90), unreal.Rotator(yaw=-90),
                                       unreal.Rotator(yaw=180)])
    gm = unreal.get_default_object(_cls(GM))
    gm.set_editor_property("JarCost", 15)
    gm.set_editor_property("JarStep", 0)
    gm.set_editor_property("StartTokens", 5)
    gm.set_editor_property("PickTime", 2.1)
    gm.set_editor_property("RollDuration", 2.1)
    gm.set_editor_property("MaxRounds", 9)
    gm.set_editor_property("HopTime", 0.47)
    gm.set_editor_property("HopHeight", 0)
    for wait in ("RollWait", "EventWait", "ForkWait", "JarWait"):    # no time limits on decisions
        gm.set_editor_property(wait, 0.0)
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
                       ("HowToPlay", "Race to the temple, or collect the most cookies!"),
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
                      ("HowToPlay","Win minigames to earn crumbs. Spend 15 crumbs at the cookie jar for a cookie. Spaces can chain!"),
                      ("MapPath","/Game/BallMania/Board/Maps/Board_MagmaLoop")]:
        da.set_editor_property(key,value)
    lib.save_asset(CRATER,False)


async def crater_schema():
    _not_playing()
    crater_definition()
    log = {}
    for path in [SPACE, PS, GS, GI, GM, PC, RULES]:
        log[path] = await _variables(path)
        await _compile(path)
        obj = unreal.get_default_object(_cls(path))
        if path == GI:
            obj.set_editor_property("RaceDef",unreal.load_asset(DEFINITION))
            obj.set_editor_property("CraterDef",unreal.load_asset(CRATER))
        if path == GM:
            obj.set_editor_property("StartTokens", 5)
            obj.set_editor_property("JarCost", 15)
            obj.set_editor_property("JarStep", 0)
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
