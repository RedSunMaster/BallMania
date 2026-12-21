"""Imports the split Cookie Crumble pieces made by Tools/blender/cookie_split.py and checks their chunk data.

Run in the editor through its MCP server's Python, outside Play In Editor (pass the text, don't import it):

    exec(open("G:/Documents/Projects/BallMania/Tools/cookie_split_import.py", encoding="utf-8").read())
    await import_split()                       # all 76
    await import_split(["SM_PieceS_00"])       # some
    check_split("SM_PieceS_00")                # read one back

Meshes go to /Game/BallMania/Art/Stylised/Pieces/Split/<name>_Split. They are only looked at (the floor's hidden
SolidCollider keeps the original piece's collision), so they get no collision, no Nanite and no generated
lightmap UVs: UV0-2 hold the chunk numbers M_CookiePiece moves the chunks with, and a generated lightmap would
overwrite UV1.
"""
import asyncio
import json
import unreal

PROJECT = "G:/Documents/Projects/BallMania/"
SPLIT_SRC = PROJECT + "Imports/Meshes/PiecesSplit/"
SPLIT_DIR = "/Game/BallMania/Art/Stylised/Pieces/Split"
PIECE_DIR = "/Game/BallMania/Art/Stylised/Pieces"
STYLISED = "/Game/BallMania/Art/Stylised/"


async def _wait_no_pie(limit=600.0):
    """The editor can be shared: another session may start Play In Editor at any moment. Wait for a gap."""
    waited = 0.0
    while unreal.EditorLevelLibrary.get_pie_worlds(False):
        if waited >= limit:
            raise RuntimeError("Play In Editor has been running for %d s" % limit)
        await asyncio.sleep(2.0)
        waited += 2.0


async def import_split(names=None, skip_done=False):
    """skip_done leaves alone a mesh that already imported whole, to carry on after an interrupted run."""
    manifest = json.load(open(SPLIT_SRC + "manifest.json"))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    mats = [unreal.load_asset(STYLISED + "MI_CookieChoc_" + s) for s in ("Top", "Dough", "Chip")]
    assert all(mats)
    done = []
    for name in sorted(manifest):
        if names and name not in names:
            continue
        asset = name + "_Split"
        path = "%s/%s" % (SPLIT_DIR, asset)
        if skip_done and unreal.EditorAssetLibrary.does_asset_exist(path) and unreal.load_asset(path).get_num_sections(0) == 3:
            continue
        # A play session starting during an import leaves a mesh with no sections and refuses the save, so
        # import in the gaps and import again when that happens.
        for attempt in range(6):
            await _wait_no_pie()
            await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=SPLIT_DIR, assetName=asset,
                            sourceFile=SPLIT_SRC + asset + ".fbx", bImportMaterials=False, bImportTextures=False,
                            bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
            mesh = unreal.load_asset(path)
            if mesh.get_num_sections(0) == 3 and not unreal.EditorLevelLibrary.get_pie_worlds(False):
                break
        else:
            raise RuntimeError("%s would not import whole (%d sections)" % (asset, mesh.get_num_sections(0)))
        build = meshes.get_lod_build_settings(mesh, 0)
        build.generate_lightmap_u_vs = False
        build.recompute_normals = False
        build.use_full_precision_u_vs = True
        meshes.set_lod_build_settings(mesh, 0, build)
        for i, mat in enumerate(mats):
            mesh.set_material(i, mat)
        nanite = meshes.get_nanite_settings(mesh)
        nanite.enabled = False
        meshes.set_nanite_settings(mesh, nanite, True)
        meshes.remove_collisions(mesh)
        await _wait_no_pie()                       # saving is refused during play
        if not unreal.EditorAssetLibrary.save_loaded_asset(mesh):
            raise RuntimeError("%s did not save" % asset)
        done.append(asset)
        await asyncio.sleep(0)
    return done


def check_split(name):
    """Reads a split mesh back: the size against its original, and whether UV0-2 decode to sensible chunk numbers.

    For every chunk the pivot in UV0 must sit at the middle of that chunk's own vertices (this is what proves
    the Y mirror and V flip were undone correctly), and UV1 must be a unit vector.

    Asking StaticMeshDescription for a UV channel the mesh doesn't have is a fatal assert that closes the
    editor (it did, on 21 December 2026), so the channel count is checked first."""
    mesh = unreal.load_asset("%s/%s_Split" % (SPLIT_DIR, name))
    orig = unreal.load_asset("%s/%s" % (PIECE_DIR, name))
    channels = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_num_uv_channels(mesh, 0)
    if channels != 3:
        return {"error": "%s has %d UV channels, not 3" % (name, channels)}
    d = mesh.get_static_mesh_description(0)
    chunks = {}
    cut = 0
    for i in range(d.get_vertex_instance_count()):
        vi = unreal.VertexInstanceID(i)
        p = d.get_vertex_position(d.get_vertex_instance_vertex(vi))
        uv1, uv2, uv3 = (d.get_vertex_instance_uv(vi, c) for c in (0, 1, 2))
        key = round(uv3.x * 8 - 0.5)
        c = chunks.setdefault(key, {"n": 0, "sx": 0.0, "sy": 0.0, "pivot": (uv1.x * 128, uv1.y * 128),
                                    "dir_len": (uv2.x ** 2 + uv2.y ** 2) ** 0.5, "v": set()})
        c["n"] += 1
        c["sx"] += p.x
        c["sy"] += p.y
        c["v"].add(round(uv3.y, 3))
        cut += uv3.y > 0.5
    out = {"extent": [round(v, 2) for v in mesh.get_bounds().box_extent.to_tuple()],
           "orig_extent": [round(v, 2) for v in orig.get_bounds().box_extent.to_tuple()],
           "cut_instances": int(cut), "chunks": []}
    for key in sorted(chunks):
        c = chunks[key]
        mean = (c["sx"] / c["n"], c["sy"] / c["n"])
        out["chunks"].append({"id": key, "pivot": [round(v, 1) for v in c["pivot"]], "mean": [round(v, 1) for v in mean],
                              "off": round(((c["pivot"][0] - mean[0]) ** 2 + (c["pivot"][1] - mean[1]) ** 2) ** 0.5, 1),
                              "dir_len": round(c["dir_len"], 3), "cut_values": sorted(c["v"])})
    return out
