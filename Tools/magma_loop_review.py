"""Terminal Python. Generate shots, trace with magma_loop_verify in Blender, then capture via MCP."""

import json
import math
import sys
from pathlib import Path

import magma_loop_layout as L
from magma_loop_verify import OUT


def plan():
    eyes = json.loads((OUT / "scene.json").read_text())[2]
    shots = {}

    def add(group, name, eye, target, fov=65):
        shots[group + "_" + name + "_v3"] = eye, target, fov

    add("A", "Overview", (-52, -185, 145), (0, 0, 6), 71)
    add("A", "Top", (0, -0.01, 275), (0, 0, 0), 67)
    add("A", "Tiers", (160, -75, 45), (0, 0, 12), 67)
    for name, eye, target in [
        ("Start", (-33, -69, 12), (-21, -51, 3)),
        ("Vents", (36, -65, 17), (22, -45, 4)),
        ("Grotto", (-83, -21, 22), (-61, -8, 10)),
        ("Rim", (4, -40, 42), (3, -3, 10)),
        ("Foundry", (37, 20, 37), (51, 38, 23)),
        ("Slag", (78, -14, 25), (47, -5, 12)),
        ("Lookout", (-34, 73, 46), (-24, 48, 32)),
        ("Underpass", (-17, 4, 14.5), (-5.8, 4.7, 15.6)),
        ("Overpass", (-8, 11, 24), (-5, 2, 19)),
    ]:
        add("A", name, eye, target, 92 if name=="Underpass" else 65)

    def along(group, name, a, b, back=6, up=5, forward=6):
        dx, dy = ((v - u) / math.dist(a[:2], b[:2]) for u, v in zip(a[:2], b[:2]))
        add(
            group,
            name,
            (a[0] - dx * back, a[1] - dy * back, a[2] + up),
            (
                a[0] + dx * forward,
                a[1] + dy * forward,
                a[2] + 1 + (b[2] - a[2]) * forward / math.dist(a[:2], b[:2]),
            ),
            76,
        )

    for s in L.SPACES:
        if s["labels"]:
            for j, label in zip(L.exits(s), s["labels"]):
                along(
                    "B",
                    str(s["id"]).zfill(2) + "_" + label.replace(" ", "-"),
                    s["position"],
                    L.SPACES[j]["position"],
                    5,
                    7,
                    2.45,
                )
    for k, a, b in L.BRIDGES:
        along("C", k + str(a[0]), a, b, 4, 7, 8)
    for i, (a, b) in enumerate([L.TUNNEL, L.TUNNEL[::-1]]):
        along("C", "Tunnel" + str(i), a, b, 1, 2.5, 7)
    for k, (a, b) in L.DROPS.items():
        along("C", k + "_top", a, b, 3, 6, 6)
        along("C", k + "_bottom", b, a, 4, 4, 10)
        x,y,z=L.mix(a,b,.5)
        sign=1 if k=="DC" else -1
        add("C",k+"_side",(x-sign*(b[1]-a[1]),y+sign*(b[0]-a[0]),z+12),(x,y,z),70)
    for i, (a, b) in enumerate(L.STAIRS + [L.segment("CJ", 2)]):
        x, y, z = L.mix(a, b, 0.5)
        add(
            "C",
            (f"Stairs{i:02d}" if i < 10 else "Ramp"),
            (x + (b[1] - a[1]) * (1 if i < 9 else -1), y - (b[0] - a[0]) * (1 if i < 9 else -1), z + (25 if i==10 else 13)),
            (x, y, z + 1),
            68,
        )
    for i in (0, 9, 16, 21, 31, 36, 37, 48, 54, 59, 81, 87):
        add("D", f"Turn{i:02d}", *eyes[str(i)][:2], 90)
    (OUT / "shots.json").write_text(json.dumps(shots, indent=1))


def capture(shots):
    sys.path.insert(0, str(Path(__file__).parent / "board"))
    import mcp

    # Pin the capture to this world even if another session changes maps.
    mcp._editor_world = lambda: "/Game/BallMania/Board/Maps/Board_MagmaLoop.Board_MagmaLoop"
    guard = """import unreal as u
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert w and w.get_path_name()=='/Game/BallMania/Board/Maps/Board_MagmaLoop.Board_MagmaLoop'
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
"""
    for name, (e, t, fov) in shots.items():
        if len(sys.argv) > 2 and not any(name.startswith(prefix) for prefix in sys.argv[2:]):
            continue
        ball = name.startswith("D_")
        code = guard
        if ball:
            code += f"""
a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*{L.to_ue(t[0], t[1], t[2] - 0.8)}),transient=True)
a.set_actor_label("CraterReviewProxy")
a.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Sphere'))
a.set_actor_scale3d(u.Vector(.9,.9,.9))
a.static_mesh_component.set_material(0,u.load_asset('/Game/BallMania/Art/Stylised/Kit/MI_Kit_Gold'))
"""
        result = mcp.py(code + "'ready'")
        assert result == "ready", result
        try:
            out = str(OUT / (name + ".png"))
            assert mcp.look(out, L.to_ue(*e), L.to_ue(*t), fov, 1280, 720) == out, name
            print(name, flush=True)
        finally:
            if ball:
                assert (
                    mcp.py(
                        guard
                        + """a=next(a for a in u.GameplayStatics.get_all_actors_of_class(w,u.StaticMeshActor) if a.get_actor_label()=="CraterReviewProxy")
assert actors.destroy_actor(a)
'done'"""
                    )
                    == "done"
                )


def sheets(shots):
    from PIL import Image, ImageDraw, ImageFont

    for group in "ABCD":
        names = [n for n in shots if n.startswith(group)]
        cols = 4 if len(names) <= 12 else 5
        result = Image.new("RGB", (cols * 400, math.ceil(len(names) / cols) * 253), "#182132")
        draw = ImageDraw.Draw(result)
        for i, n in enumerate(names):
            tile = Image.open(OUT / (n + ".png"))
            assert tile.size == (1280, 720)
            x, y = i % cols * 400, i // cols * 253
            result.paste(tile.resize((398, 224)), (x, y))
            draw.text((x + 7, y + 226), n[2:].replace("_", " "), "white", font=ImageFont.truetype("arial.ttf", 19))
        result.save(OUT / ("Sheet" + group + "_v3.jpg"), quality=94)


if __name__ == "__main__":
    if sys.argv[1] == "plan":
        plan()
    else:
        (capture if sys.argv[1] == "capture" else sheets)(json.loads((OUT / "shots.json").read_text()))
