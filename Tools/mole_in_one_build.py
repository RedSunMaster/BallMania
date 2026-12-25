"""Mole in One. Run build() in the open MoleInOne map. Run as plain Python to validate the layout."""
import itertools
import math
import random

ROOT = "/Game/BallMania/"
MG = ROOT + "Minigames/"
MO = MG + "MoleInOne/"
KIT = ROOT + "Art/Stylised/Kit/"
PROPS = ROOT + "Art/Stylised/Props/"
FLOOR = 2000
POND = (-1430, 1155)
MOUNDS = [(-500, 450), (750, -250)]
# A-E leave a full-length putt lane. Each gold path joins two clear, flat sites.
SPOTS = dict(zip("ABCDEFGHIJKLMNOP", [
    (-1350, -850), (-650, -850), (0, -850), (650, -900), (1350, -850),
    (-1350, -170), (-570, -240), (50, -170), (1400, -100),
    (-1340, 480), (100, 375), (820, 490), (1380, 490),
    (10, 1000), (650, 1000), (1350, 1000)]))
GOLD = ("AB", "FJ", "DE", "IM", "LO")
BEDS = [(-770, -1270, 0), (370, -1270, 0), (-580, 1150, 0), (-980, 100, 90)]
# prop pack, mesh, position, yaw, scale, conservative footprint radius
PROPS_IN_PLAY = [
    ("yard", "Yard_Gnome", -975, 715, 125, 1, 70),
    ("yard", "Yard_Birdbath", 600, 150, -140, 1, 40),
    ("yard", "Yard_WateringCan", -1580, -500, 45, 1.4, 70),
    ("farm", "Farm_Wheelbarrow", -278, -530, 8, .8, 90)]
STARTS = [(-1550, -1240), (-190, -1240), (1010, -1240), (1630, -1240),
          (1670, -500), (1710, 200), (1690, 760), (1010, 1230),
          (325, 1290), (-900, 1210), (-1630, 120), (-245, 150)]


def clearance(point):
    x, y = point
    def box(cx, cy, dx, dy):
        return math.hypot(max(abs(x-cx)-dx, 0), max(abs(y-cy)-dy, 0))
    return min(box(*POND, 350, 225),
               *(math.dist(point, m)-300 for m in MOUNDS),
               *(box(bx, by, 60, 150) if yaw else box(bx, by, 150, 60) for bx, by, yaw in BEDS),
               *(math.dist(point, (px, py))-r for _, _, px, py, _, _, r in PROPS_IN_PLAY))


def validate():
    assert len(SPOTS) == 16 and len(STARTS) == 12
    for k, p in SPOTS.items():
        assert abs(p[0]) <= 1400 and abs(p[1]) <= 1000 and clearance(p) >= 300, (k, clearance(p))
    for p in STARTS:
        gap = min(math.dist(p, q) for q in SPOTS.values())
        assert gap >= 400 and clearance(p) >= 50, (p, gap, clearance(p))
    assert min(math.dist(a, b) for a, b in itertools.combinations(STARTS, 2)) >= 200
    for a, b in itertools.permutations(SPOTS.values(), 2):
        if math.dist(a, b) < 800:
            continue
        for c in SPOTS.values():
            if c != b and min(math.dist(c, a), math.dist(c, b)) < 800:
                continue
            assert any(1200 <= math.dist(a, p) <= 2400 and min(math.dist(p, b), math.dist(p, c)) >= 800
                       for p in SPOTS.values()), (a, b, c)
    for route in GOLD:
        a, b = map(SPOTS.get, route)
        assert min(abs(a[0]), abs(b[0])) >= 400 and a[0]*b[0] > 0
        for t in range(101):
            p = tuple(x+(y-x)*t/100 for x, y in zip(a, b))
            assert clearance(p) > 100, (route, p, clearance(p))
            assert any(800 <= math.dist(p, SPOTS[k]) <= 1500 and SPOTS[k][0]*a[0] > 0
                       for k in "".join(GOLD)), (route, p)
    return "16 sites, 12 starts, normal hops and gold routes checked"


def garden_sky(u):
    """Warm horizon fading into clear blue, independent of the temple's storm sky."""
    name = "M_MO_SpringSky"
    if u.EditorAssetLibrary.does_asset_exist(MO+name):
        return u.load_asset(MO+name)
    material = u.AssetToolsHelpers.get_asset_tools().create_asset(name, MO.rstrip("/"), u.Material, u.MaterialFactoryNew())
    material.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
    material.set_editor_property("two_sided", True)
    lib = u.MaterialEditingLibrary

    def node(cls, x, y, **props):
        obj = lib.create_material_expression(material, cls, x, y)
        for k, v in props.items():
            obj.set_editor_property(k, v)
        return obj

    camera = node(u.MaterialExpressionCameraVectorWS, -1200, 300)
    z = node(u.MaterialExpressionComponentMask, -1000, 300, r=False, g=False, b=True, a=False)
    steepness = node(u.MaterialExpressionMultiply, -800, 300, const_b=-2.25)
    offset = node(u.MaterialExpressionAdd, -600, 300, const_b=.69)
    height = node(u.MaterialExpressionSaturate, -410, 300)
    blend = node(u.MaterialExpressionLinearInterpolate, -250, 0)
    horizon = node(u.MaterialExpressionConstant3Vector, -600, -200, constant=u.LinearColor(1, .8, .63, 1))
    blue = node(u.MaterialExpressionConstant3Vector, -600, 40, constant=u.LinearColor(.14, .51, .97, 1))
    for src, dest, pin in [(camera, z, ""), (z, steepness, "A"), (steepness, offset, "A"), (offset, height, ""),
                           (height, blend, "Alpha"), (horizon, blend, "A"), (blue, blend, "B")]:
        lib.connect_material_expressions(src, "", dest, pin)
    lib.connect_material_property(blend, "", u.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(material)
    u.EditorAssetLibrary.save_loaded_asset(material)
    return material


OWNER = "MIO_Generated_v2"
MAP = MO+"MoleInOne"
CHECK_MAP = MO+"MIO_RebuildCheck"


def layout(legacy=False):
    """A pure placement plan. Legacy coordinates are used only to adopt the original build."""
    rows = []
    def spawn(kind, label, folder, x, y, z=0, yaw=0, tags=(), **other):
        rows.append(dict(kind=kind, label=label, folder="Garden/"+folder,
                         pos=(x, y, FLOOR+z), yaw=yaw, tags=list(tags), **other))

    def place(name, x, y, z=0, yaw=0, scale=1, pack=None, folder="Borders", solid=False, mat=None):
        path = (name if name.startswith("/") else
                PROPS+"props_"+pack+"/SM_"+name if pack else KIT+"SM_"+name)
        bank = folder=="Limits" or solid and name!="Garden_Lawn"
        spawn("mesh", path.split("/")[-1], folder, x, y, z, yaw,
              tags=("MIO_Bank",) if bank else (), path=path, solid=solid,
              scale=scale if isinstance(scale,tuple) else (scale,)*3, mat=mat)

    place("Garden_Lawn", 0, 0, folder="Arena", solid=True)
    place("Garden_Pond", *POND, -60, folder="Arena")
    for bx, by, yaw in BEDS:
        place("Garden_Bed", bx, by, yaw=yaw, folder="Arena", solid=True)
    for pack, name, x, y, yaw, size, _ in PROPS_IN_PLAY:
        place(name, x, y, 0, yaw, size, pack, "Arena", True)
    spawn("zone", "PondReturn", "Arena", *POND, -325)
    for k, (x, y) in SPOTS.items():
        tags = ["CupSpot", "Site"+k]
        mate = next((r.replace(k, "") for r in GOLD if k in r), None)
        if mate:
            tags += ["WestLane" if x < 0 else "EastLane"]
        spawn("spot", "Cup_"+k, "Cups", x, y, tags=tags)
        rows[-1]["end"] = (*SPOTS[mate or k], FLOOR)
    for i, (x, y) in enumerate(STARTS):
        spawn("start", "Tee_%02d"%(i+1), "Starts", x, y, 92, math.degrees(math.atan2(-y, -x)))
        # a flat patch to look at; the peg belongs to the ball (BP_MO_Ball.TeePose)
        place("Garden_TeeMat", x, y, yaw=math.degrees(math.atan2(-y, -x)), folder="Starts")

    def wall(x, y, sx, sy):
        place("/Engine/BasicShapes/Cube", x, y, 200, scale=(sx, sy, 4), folder="Limits")

    rng = random.Random(410)
    for sign in (-1, 1):
        wall(sign*1825, 0, .5, 29)
        wall(0, sign*1425, 37, .5)
        for side, length, edge in [(False, 18, 1440), (True, 14, 1840)]:
            def xy(along, across):
                return (sign*across, along) if side else (along, sign*across)
            for j in range(length+1):
                d = (j-length/2)*200
                place("Shrub_Hedge_Straight", *xy(d, edge), yaw=90 if side else 0,
                      scale=(1, 1, .9+.07*(j%3)), pack="shrub", solid=True)
                if j%5 == 1:
                    place("Shrub_Flowering_A", *xy(d, edge+68), -5, j*73, 1.42, "shrub")
            for j in range(length+2):
                d = (j-(length+1)/2)*200
                if side and sign == 1 and 400 < d < 1100:
                    continue  # space for the shed
                place("Yard_Fence_Panel", *xy(d, edge+160), -18, 0 if side else 90,
                      (1, 1, 1.36), "yard")
            corner=(length*100+200)*(1 if legacy else (-sign if side else sign))
            place("Yard_Fence_Post", *xy(corner, edge+160), -18, scale=(1, 1, 1.36), pack="yard")
    # Four strips leave the pond opening clear all the way down to the water.
    for sign in (-1, 1):
        # End the lawn just behind the orchard so the sky reads above the fence.
        outer_x, outer_y = (13000,13000) if legacy else (2460,2200)
        place("/Engine/BasicShapes/Plane", (outer_x+1880)/2*sign, 0, -18,
              scale=((outer_x-1880)/100, outer_y/50, 1), mat="BurrowGrass", folder="Horizon")
        place("/Engine/BasicShapes/Plane", 0, (outer_y+1480)/2*sign, -18,
              scale=(37.6, (outer_y-1480)/100, 1), mat="BurrowGrass", folder="Horizon")
    place("Cottage_Shed", 2180, 750, -18, -164, 1.35, "cottage")
    orchard = [(-2350, -1560), (-2670, 0), (-2430, 1420), (-1510, 2170),
                                (-830, 2390), (480, 2310), (2420, 1940), (2530, -145),
                                (2740, -1350), (1610, -2270), (410, -2480), (-1060, -2350)]
    if not legacy:
        orchard = [(-2170,-1530), (-2230,-560), (-2170,1190), (-1570,1880),
                   (-840,1980), (635,1970), (1880,1810), (2200,-160),
                   (2170,-1240), (1880,-1860), (2250,-695), (-1820,-1850)]
    for i, (x, y) in enumerate(orchard):
        kind = ("Fruit_A", "Round_B", "Round_A", "Round_C")[i%4]
        place("Broadleaf_"+kind, x, y, -20, i*71, rng.uniform(.75, 1.08) if legacy else rng.uniform(.95, 1.23), "broadleaf", "Orchard")
    for yaw in range(0, 360, 90) if legacy else ():
        for layer in ("Near", "Far"):
            place("Vista_HillRing_"+layer, 0, 0, -110, yaw, .58, "vista", "Horizon")
    for i in range(16):
        t = i*math.pi/8
        z = rng.randrange(1250, 2900)
        size = rng.uniform(1.1, 2.0)
        if not legacy and i % 4 in (1,3):
            z, size = (530 if i%4 == 1 else 325), 2.85
        place("Vista_CloudPuff_"+("A" if i%2 else "B"), math.cos(t)*8200, math.sin(t)*8200,
              z, i*43, size, "vista", "Horizon")
    return rows


def _context(path, clean=True):
    import unreal as u
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    if (path not in (MAP,CHECK_MAP) or u.EditorLevelLibrary.get_pie_worlds(False)
            or not world or world.get_path_name()!=path+"."+path.split("/")[-1]):
        raise RuntimeError("Open the specified garden level with PIE stopped")
    if clean and any(p.get_name()==path for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()):
        raise RuntimeError("The open garden has unsaved edits")
    return u, world, u.get_editor_subsystem(u.EditorActorSubsystem)


def _save(path, world):
    u, current, _ = _context(path, False)
    if world!=current or not u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level():
        raise RuntimeError("Could not save the garden")


def _preflight(u, rows):
    validate()
    def asset(path):
        obj = u.load_asset(path)
        if not obj:
            raise RuntimeError("Missing "+path)
        return obj
    classes = {"start":asset(MG+"Core/BP_MinigameSpawn").generated_class(),
               "zone":asset(ROOT+"Placeables/BreakawayFloor/BP_BreakawayEliminationZone").generated_class(),
               "spot":asset(MO+"BP_MO_CupSpot").generated_class(),
               "mesh":u.StaticMeshActor.static_class()}
    assert all(classes.values())
    mats = {key:asset(KIT+"MI_Kit_Burrow"+key) for key in ("Grass","Oak")}
    for row in rows:
        if row["kind"]!="mesh":
            continue
        model = row["model"] = asset(row["path"])
        assert isinstance(model,u.StaticMesh) and model.get_num_sections(0)>0, row["path"]
        if row["solid"]:
            body = model.get_editor_property("body_setup")
            assert body.get_editor_property("collision_trace_flag")==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        if row["label"]=="SM_Garden_Lawn":
            assert model.get_material_index("Grass")>=0
        # Use imported mesh bounds, so library source changes preserve the intended sizes.
        name = row["label"]
        if name in ("SM_Yard_Gnome","SM_Yard_WateringCan","SM_Farm_Wheelbarrow","SM_Yard_Birdbath"):
            size = model.get_bounds().box_extent*2.0
            if name=="SM_Yard_Birdbath":
                row["scale"]=(80/size.x,80/size.y,100/size.z)
            else:
                factor={"SM_Yard_Gnome":60/size.z,"SM_Yard_WateringCan":50/size.z,
                        "SM_Farm_Wheelbarrow":140/max(size.x,size.y)}[name]
                row["scale"]=(factor,)*3
    return classes, mats


def build(path=MAP):
    """Requires the once-only adoption step for maps built before the ownership tag."""
    u,world,actors=_context(path)
    rows=layout()
    classes,mats=_preflight(u,rows)
    old=[]
    for a in actors.get_all_level_actors():
        if a.get_outer().get_outer()!=world or a.get_outer().get_name()!="PersistentLevel":
            continue
        if a.actor_has_tag(OWNER):
            old.append(a)
        elif a.get_class() in (classes["start"], classes["zone"], classes["spot"]) or a.actor_has_tag("CupSpot"):
            raise RuntimeError("Unowned gameplay marker, leaving map untouched: "+a.get_path_name())
    _context(path)
    staged=[]
    try:
        for row in rows:
            kind=row["kind"]
            pos=u.Vector(*row["pos"])
            a=actors.spawn_actor_from_class(classes[kind],pos,u.Rotator(0,0,row["yaw"]))
            if not a:
                raise RuntimeError("Could not create "+row["label"])
            staged.append(a)
            assert a.get_outer().get_outer()==world and a.get_outer().get_name()=="PersistentLevel"
            a.set_actor_label(row["label"])
            a.set_folder_path(row["folder"])
            a.set_editor_property("tags",[OWNER,*row["tags"]])
            if kind=="spot":
                a.set_editor_property("WanderEnd",u.Vector(*row["end"]))
            elif kind=="zone":
                box=a.get_component_by_class(u.BoxComponent)
                box.set_box_extent(u.Vector(430,310,175))
                a.set_actor_location(pos-(box.get_world_location()-a.get_actor_location()),False,True)
            elif kind=="mesh":
                a.set_actor_scale3d(u.Vector(*row["scale"]))
                c=a.static_mesh_component
                model=row["model"]
                c.set_static_mesh(model)
                assert c.static_mesh==model
                if row["label"]=="SM_Garden_Lawn":
                    c.set_material(model.get_material_index("Grass"),mats["Grass"])
                if row["mat"] or row["label"].startswith("SM_Yard_Fence_"):
                    for i in range(c.get_num_materials()):
                        c.set_material(i,mats["Grass" if row["mat"] else "Oak"])
                c.set_editor_property("use_default_collision",False)
                wall=row["folder"]=="Garden/Limits"
                c.set_collision_profile_name("BlockAll" if row["solid"] or wall else "NoCollision")
                c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA,u.CollisionResponseType.ECR_IGNORE)
                if wall:
                    a.set_actor_hidden_in_game(True)
                    c.set_editor_property("cast_shadow",False)
                    c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
                    c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)
        assert len(staged)==len(rows)
        _context(path,False)
    except Exception:
        for a in staged:
            actors.destroy_actor(a)
        raise
    # Only the captured previous generation can be removed. Never sweep a folder or label.
    for a in old:
        if not a.actor_has_tag(OWNER) or not actors.destroy_actor(a):
            raise RuntimeError("Could not retire previous garden, level not saved")
    _save(path,world)
    return len(staged)


if __name__ == "__main__":
    print(validate())
