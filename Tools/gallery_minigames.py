"""Add the six minigame art sets of 20 December 2026 to KitGallery: Beach (with Telegraph), Desk, Garden, Balloon,
Bazaar and Foundry. Each group is the game's floor at full size with its pieces standing on it, assembled where
that shows how they fit (the mole, the balloons, the tower and ramp, the foundry funnel and wall ring).

Run with KitGallery open in the editor (not playing):

    python Tools/board/mcp.py py Tools/gallery_minigames.py

Safe to run again: it deletes the actors in its own outliner folders first. Saves the level.
View a group from the +Y side, e.g. camera at (group x, 12500, 4500) looking at (group x, 7500, 1500).
"""
import math
import unreal

if unreal.EditorLevelLibrary.get_pie_worlds(False) or unreal.get_editor_subsystem(
        unreal.UnrealEditorSubsystem).get_editor_world().get_name() != "KitGallery":
    raise RuntimeError("Stop PIE and open KitGallery first")

KIT = "/Game/BallMania/Art/Stylised/Kit/"
PROPS = "/Game/BallMania/Art/Stylised/Props/"
X0, STEP, FRONT_Y, Z = 120000.0, 7000.0, 9500.0, 1500.0   # first group's x, spacing, front edge, floor height
FOLDERS = ["Beach", "Telegraph", "Desk", "Garden", "Balloon", "Bazaar", "Foundry"]
FOLDERS.append("Stampede")
# Set only_stampede in the editor script to refresh just this group in an existing gallery.
only_stampede = globals().get("only_stampede", False)
only_bazaar_trim = globals().get("only_bazaar_trim", False)
only_foundry_trim = globals().get("only_foundry_trim", False)
only_balloon_trim = globals().get("only_balloon_trim", False)
if only_balloon_trim:
    assert not (only_bazaar_trim or only_foundry_trim or only_stampede or unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    for name in ("RampFoot", "RampTop", "Released", "Pad", "Surround"):
        assert unreal.load_asset(KIT + "SM_Balloon_" + name)
if only_foundry_trim:
    assert not (only_bazaar_trim or only_stampede or unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    for mesh in ("Foundry_Apron", "Foundry_TapPool", "Foundry_DriveBase", "Foundry_Trunnion",
                 "Magma_Gantry", "Magma_Crucible", "Magma_Gear_Large", "Magma_Gear_Small"):
        assert unreal.load_asset(KIT + "SM_" + mesh)
if only_bazaar_trim:
    assert not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    for suffix in ("ArcadePier", "CableTurn", "Curb"):
        assert unreal.load_asset(KIT + "SM_Bazaar_" + suffix)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if only_balloon_trim:
        if str(a.get_folder_path()) == "Gallery/Balloon" and a.get_actor_label().startswith("Balloon_UA_"):
            assert eas.destroy_actor(a)
        continue
    if only_foundry_trim:
        if str(a.get_folder_path()) == "Gallery/Foundry" and a.get_actor_label().startswith("Foundry_MD_"):
            assert eas.destroy_actor(a)
        continue
    if only_bazaar_trim:
        if str(a.get_folder_path()) == "Gallery/Bazaar" and a.get_actor_label().startswith("Bazaar_Trim_"):
            eas.destroy_actor(a)
        continue
    if str(a.get_folder_path()) in ["Gallery/" + f for f in (["Stampede"] if only_stampede else FOLDERS)]:
        eas.destroy_actor(a)

count = {}


def mat(name):
    return unreal.load_asset(KIT + "MI_Kit_" + name)


def put(group, origin, mesh, at, yaw=0.0, pitch=0.0, scale=1.0, mats=None, label=None):
    """Spawn `mesh` at origin + at (cm). scale is a number or (x, y, z). mats: slot name -> material name."""
    if only_balloon_trim and not (label or "").startswith("UA_"):
        return
    if only_foundry_trim and not (label or "").startswith("MD_"):
        return
    if only_bazaar_trim and not (label or "").startswith("Trim_"):
        return
    if only_stampede and group != "Stampede":
        return
    path = mesh if mesh.startswith("/") else KIT + mesh
    sm = unreal.load_asset(path)
    if sm is None:
        raise RuntimeError("no mesh " + path)
    loc = unreal.Vector(origin[0] + at[0], origin[1] + at[1], origin[2] + (at[2] if len(at) > 2 else 0.0))
    actor = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc, unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    comp = actor.static_mesh_component
    comp.set_static_mesh(sm)
    s = scale if isinstance(scale, tuple) else (scale, scale, scale)
    actor.set_actor_scale3d(unreal.Vector(*s))
    for slot, name in (mats or {}).items():
        idx = sm.get_material_index(slot)
        if idx < 0:
            raise RuntimeError("%s has no slot %s" % (mesh, slot))
        comp.set_material(idx, mat(name))
    n = count[group] = count.get(group, 0) + 1
    actor.set_actor_label("%s_%s" % (group, label or mesh.rsplit("/", 1)[-1].replace("SM_", "")) + ("" if label else "_%d" % n))
    actor.set_folder_path("Gallery/" + group)
    return actor


def text(group, origin, words, at, size=260.0):
    if only_balloon_trim or only_bazaar_trim or only_foundry_trim:
        return
    if only_stampede and group != "Stampede":
        return
    actor = eas.spawn_actor_from_class(unreal.TextRenderActor,
                                       unreal.Vector(origin[0] + at[0], origin[1] + at[1], origin[2] + at[2]),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0))
    t = actor.text_render
    t.set_text(words)
    t.set_world_size(size)
    t.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    actor.set_actor_label(group + "_Label")
    actor.set_folder_path("Gallery/" + group)


def turned(offset, yaw):
    """An offset in a part's parent space, after the parent is yawed."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return (offset[0] * c - offset[1] * s, offset[0] * s + offset[1] * c, offset[2])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], (a[2] if len(a) > 2 else 0.0) + (b[2] if len(b) > 2 else 0.0))


def origin_for(index, depth):
    return (X0 + STEP * index, FRONT_Y - depth / 2.0, Z)


# ---------------------------------------------------------------- Beach (High and Dry) and the telegraph shapes
O = origin_for(0, 4500)
G = "Beach"
put(G, O, "SM_Beach_Flats", (0, 0))
put(G, O, "SM_Beach_WaveCrest", (-2100, 0))
put(G, O, "SM_Beach_Headland", (-300, -2150))
put(G, O, "SM_Beach_Tower", (600, 300))
put(G, O, "SM_Beach_TowerRamp", (600, 300 - 1590))            # unrotated, its top meets the tower's open side
put(G, O, "SM_Beach_RopeBarrier", (600, 300 - 1700))
put(G, O, "SM_Beach_Post", (-1300, 1500))
put(G, O, "SM_Beach_Mound", (-900, 1500))
put(G, O, "SM_Beach_Castle", (-400, 1500))
put(G, O, "SM_Beach_Castle", (100, 1500), mats={"Edge": "BeachDoomed"}, label="Castle_Doomed")
put(G, O, "SM_Beach_Bucket", (500, 1500))
put(G, O, PROPS + "props_beach/SM_Beach_Starfish", (800, 1500, 30), scale=1.1,
    mats={"Body": "BeachStar", "Dots": "BeachStar"}, label="Starfish_Gold")
text(G, O, "BEACH  (High and Dry)", (0, 2550, 30))
G = "Telegraph"
for i, m in enumerate(["SM_Telegraph_Disc", "SM_Telegraph_Square", "SM_Telegraph_SquareStriped", "SM_Telegraph_Ring"]):
    put(G, O, m, (1300 + 300 * i, 1500, 1))
text(G, O, "TELEGRAPH", (1750, 1850, 30), 80.0)

# ---------------------------------------------------------------- Desk (Rock Paper Stampede)
O = origin_for(1, 3200)
G = "Desk"
put(G, O, "SM_Desk_Top", (0, 0))
for sx in (-1, 1):
    for sy in (-1, 1):
        put(G, O, "SM_Desk_Leg", (sx * 1900, sy * 1300, -100))
put(G, O, "SM_Desk_Lamp", (-1500, -900), yaw=45)
put(G, O, "SM_Desk_BookRow", (-1500, 900))
put(G, O, PROPS + "props_giant/SM_Giant_BookStack", (-900, 900), scale=1.15, label="Books_GiantBookStack")
put(G, O, "SM_Desk_PencilPot", (-450, 900))
put(G, O, "SM_Desk_Case", (0, 900))
put(G, O, "SM_Desk_Pencil", (500, 900))
put(G, O, "SM_Desk_Eraser", (900, 900))
put(G, O, "SM_Desk_NoteRock", (-600, 0))
put(G, O, "SM_Desk_NotePaper", (-100, 0))
put(G, O, "SM_Desk_NoteScissors", (400, 0))
put(G, O, "SM_Desk_Ruler", (1300, 300, 60), yaw=90)
for end in (-500, 500):
    put(G, O, "SM_Desk_Clip", (1300, 300 + end, 60), yaw=90)
for i, kind in enumerate(["Rock", "Paper", "Scissors"]):
    x = -300 + 300 * i
    ball = put(G, O, "/Engine/BasicShapes/Sphere", (x, 1300, 25), scale=0.5, label="Ball_" + kind)
    if ball:
        ball.static_mesh_component.set_material(0, mat("DeskType" + kind))
    put(G, O, "SM_Desk_Cap" + kind, (x, 1300, 25), yaw=90)
    put(G, O, "SM_Desk_Icon" + kind, (x, 1300, 130), yaw=90)
text(G, O, "DESK  (Rock Paper Stampede)", (0, 1900, 30))

# ---------------------------------------------------------------- Garden (Mole in One)
O = origin_for(2, 3000)
G = "Garden"
put(G, O, "SM_Garden_Lawn", (0, 0))
put(G, O, "SM_Garden_Pond", (-1430, 1155, -60))               # POND_C in garden.py, with Y negated


def mole(at, yaw, hat=False):
    put(G, O, "SM_Garden_Molehill", at, yaw=yaw)
    body = add(at, (0, 0, -15))
    put(G, O, "SM_Garden_MoleBody", body, yaw=yaw)
    put(G, O, "SM_Garden_MoleNose", add(body, turned((47.5, 0, 66.5), yaw)), yaw=yaw, pitch=25)
    put(G, O, "SM_Garden_MolePaw", add(body, turned((20, -37, 42), yaw)), yaw=yaw)
    put(G, O, "SM_Garden_MolePaw", add(body, turned((20, 37, 42), yaw)), yaw=yaw, scale=(1, -1, 1))
    if hat:
        put(G, O, "SM_Garden_MoleHat", add(body, turned((5, 0, 80), yaw)), yaw=yaw, pitch=10)


mole((-300, 1100), 90)
mole((100, 1100), 60, hat=True)
put(G, O, "SM_Garden_Molehill", (500, 1100))
put(G, O, "SM_Garden_ClosedHill", (-700, 1100), label="ClosedHill")
for i in range(3):
    put(G, O, "SM_Garden_Ridge", (800 + 115 * i, 1100))
put(G, O, "SM_Garden_Clod", (1250, 1100, 8))
put(G, O, "SM_Garden_Bed", (1500, 800))
text(G, O, "GARDEN  (Mole in One)", (0, 1800, 30))

# ---------------------------------------------------------------- Balloon (Up and Away)
O = origin_for(3, 5400)
G = "Balloon"
put(G, O, "SM_Balloon_Meadow", (0, 0))
put(G, O, "SM_Balloon_Tier1", (0, 0, 0))
put(G, O, "SM_Balloon_Tier2", (0, 0, 300))
put(G, O, "SM_Balloon_Summit", (0, 0, 600))


def balloon(at, seats, panel_a, panel_b="BalloonCream", tether=True):
    put(G, O, "SM_Balloon_Basket%d" % seats, at)
    put(G, O, "SM_Balloon_Rigging%d" % seats, add(at, (0, 0, 90)))
    put(G, O, "SM_Balloon_Flame", add(at, (0, 0, 280)))
    put(G, O, "SM_Balloon_Envelope", add(at, (0, 0, 340)), mats={"PanelA": panel_a, "PanelB": panel_b})
    if tether:
        put(G, O, "SM_Balloon_Tether", add(at, (-(45 + 20 * seats + 200), 0, 0)))


balloon((-1300, 2000), 3, "BalloonRed")
balloon((-400, 2250), 2, "BalloonBlue")
balloon((500, 2250), 1, "BalloonMint")
balloon((0, 0, 900), 1, "BalloonGold", "BalloonRed", tether=False)
put(G, O, "SM_Balloon_Ramp", (1500, 1100))
put(G, O, "SM_Balloon_Step", (2000, 1300))
put(G, O, "SM_Balloon_RampFoot", (-2100, 0), yaw=-90, label="UA_Foot")
put(G, O, "SM_Balloon_RampTop", (0, 880, 600), yaw=180, label="UA_Top")
put(G, O, "SM_Balloon_Released", (1440, 1980), label="UA_Released")
put(G, O, "SM_Balloon_Pad", (1690, 1880), label="UA_Pad")
put(G, O, "SM_Balloon_Surround", (0, -2200, 15), scale=.045, label="UA_Surround")
put(G, O, "SM_Balloon_Sandbag", (1000, 2350, 25))
put(G, O, "SM_Balloon_PipEmpty", (1150, 2350, 5))
put(G, O, "SM_Balloon_PipFull", (1190, 2350, 5))
for x in (-1900, -1500):
    put(G, O, "SM_Balloon_FencePost", (x, 1650))
put(G, O, PROPS + "props_carnival/SM_Carnival_Bunting", (-1900, 1650, 140), label="Bunting_Carnival")
text(G, O, "BALLOON  (Up and Away)", (0, 3000, 30))

# ---------------------------------------------------------------- Bazaar (Shade Parade)
O = origin_for(4, 4600)
G = "Bazaar"
put(G, O, "SM_Bazaar_Floor", (0, 0))
for x in (-900, 900):
    put(G, O, "SM_Bazaar_Planter", (x, 800))
    put(G, O, "SM_Bazaar_PlanterPalm", (x, 800))
    put(G, O, "SM_Bazaar_Mast", (x, 800))
put(G, O, "SM_Bazaar_Cable", (-900, 800, 870), scale=(18, 1, 1))
put(G, O, "SM_Bazaar_Parasol", (0, 800, 870))
put(G, O, "SM_Bazaar_Shade", (0, 800, 1))
put(G, O, "SM_Bazaar_Shade", (-1500, 1500, 1), mats={"Eye": "Gold"}, label="Shade_Bullseye")
put(G, O, "SM_Bazaar_Shade", (1500, 1500, 1), mats={"Rim": "CandyRed"}, label="Shade_Folding")
put(G, O, "SM_Bazaar_Devil", (600, 1800))
put(G, O, "SM_Bazaar_Star", (900, 1800, 60), yaw=90)
for i in range(7):
    put(G, O, "SM_Bazaar_Arcade", (-1200 + 400 * i, -2340), yaw=90)
for x in (-1400, 1400):
    put(G, O, "SM_Bazaar_ArcadePier", (x, -2340), label="Trim_Pier%d" % x)
put(G, O, "SM_Bazaar_CableTurn", (900, 200, 870), label="Trim_Turn")
put(G, O, "SM_Bazaar_Curb", (0, 2200), yaw=90, label="Trim_Curb")
text(G, O, "BAZAAR  (Shade Parade)", (0, 2600, 30))

# ---------------------------------------------------------------- Foundry (Meltdown)
O = origin_for(5, 4400)
G = "Foundry"
put(G, O, "SM_Foundry_Floor", (0, 0))
put(G, O, "SM_Foundry_Collar", (0, 0))
put(G, O, "SM_Foundry_Shaft", (0, 0, -43.68))                  # COLLAR_DROP in foundry.py
put(G, O, "SM_Foundry_Swirl", (0, 0, 0))
for i in range(12):
    put(G, O, "SM_Foundry_Wall", (0, 0), yaw=30.0 * i)
put(G, O, "SM_Foundry_Chimney", (-2000, -2000), yaw=45)
put(G, O, "SM_Foundry_Ember", (0, 1500, 40))
put(G, O, "SM_Foundry_LipWide", (3200, 0, 0))                  # the overlay shown from 50 s, laid beside the arena
put(G, O, "SM_Foundry_Apron", (0, 0), label="MD_Apron")
put(G, O, "SM_Foundry_TapPool", (0, 0, -643.68), label="MD_TapPool")
for mesh, z in (("Magma_Gantry", 0), ("Magma_Crucible", 542.4), ("Foundry_Trunnion", 542.4)):
    put(G, O, "SM_" + mesh, turned((2950, 0, z), 163), yaw=343, scale=1.13, label="MD_" + mesh)
for mesh, x, z in (("Foundry_DriveBase", 0, 0), ("Magma_Gear_Large", 0, 262), ("Magma_Gear_Small", 386, 177)):
    put(G, O, "SM_" + mesh, (x, -2890, z), scale=1.28 if z else 1, label="MD_" + mesh)
text(G, O, "FOUNDRY  (Meltdown)", (0, 2550, 30))

G = "Stampede"
O = origin_for(7, 3200)
put(G, O, "SM_Desk_Top", (0, 0))
put(G, O, "SM_Classroom_Floor", (0, 0, -1250), scale=.45)
put(G, O, "SM_Classroom_Window", (0, -2000), scale=.46)
put(G, O, "SM_Classroom_Wall", (2650, 0), yaw=90, scale=.46)
put(G, O, "SM_Classroom_Chair", (0, -1740), scale=.46)
put(G, O, "SM_Stampede_Case", (0, 100))
for i, kind in enumerate(("Rock", "Paper", "Scissors")):
    if only_balloon_trim or only_bazaar_trim or only_foundry_trim:
        break
    x = (i-1)*640
    put(G, O, "SM_Stampede_Note"+kind, (x, 750), yaw=-90)
    ball = put(G, O, "/Engine/BasicShapes/Sphere", (x, 1230, 75), scale=1.5, label="Marble_"+kind)
    ball.static_mesh_component.set_material(0, mat("DeskType"+kind))
    put(G, O, "SM_Stampede_Cap"+kind, (x, 1230, 75), yaw=-90, scale=3)
    put(G, O, "SM_Stampede_Icon"+kind, (x, 1230, 420), scale=3)
text(G, O, "ROCK PAPER STAMPEDE", (0, 1890, 30))
if only_balloon_trim:
    package = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_outer()
    assert package.get_name() == KIT + "KitGallery" and count == {"Balloon": 5}
    assert unreal.EditorLoadingAndSavingUtils.save_packages([package], False)
else:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
str(count)
