"""Cookie Crumble breakaway floors: pieces that really split into chunks, the warning, and per-flavour crumbs.

Run inside the Unreal Editor through its MCP server's Python, outside Play In Editor (pass the text):

    exec(open("G:/Documents/Projects/BallMania/Tools/cookie_crumble_rework.py", encoding="utf-8").read())
    await run_rework()          # everything, safe to run again
    await rebuild_cookie_material()      # or one step: tune the HLSL below and rerun just this

Before it: Tools/blender/cookie_split.py (cuts the 76 pieces) and Tools/cookie_split_import.py (imports them).

How it fits together:
  * Every SM_Piece*_Split mesh is one mesh whose body is cut into 3-5 chunks. Its three UV channels say for each vertex which
    chunk it is in (pivot, direction from the hub, index, cut-face flag). They are numbers, not texture
    coordinates. See cookie_split.py.
  * M_CookiePiece moves each chunk rigidly with world position offset, in the mesh's own space, from three
    scalars the floor sets: Split (seams open, chunks tip), Warn (rattle, pulse) and Fall (chunks fly apart).
    Nothing is drawn from UVs or world position, so it holds through any rotation. The material is shared
    with meshes that have ordinary UVs (cookie pickups, the discs in the milk, an unsplit piece), and a
    missing UV channel reads as a copy of the last one, not as zero. So the chunk numbers only count while
    SplitMesh is 1, which the floor sets when it starts to crack and only on a mesh it knows is split.
  * BP_BreakawayFloor shows the split mesh on its Floor component (looked up from PieceMesh), keeps the ball on
    the hidden flat SolidCollider, and ticks only while crumbling. Host and clients get the same look from the
    two replicated variables that were already there (currentFloorHealth, Falling).
  * PS_CookieBreak_System takes User.CrumbColor; the floor fires a dough-coloured and a topping-coloured burst,
    plus chips when it breaks.
"""
import asyncio
import json
import os
import unreal

PROJECT = "G:/Documents/Projects/BallMania/"
STYLISED = "/Game/BallMania/Art/Stylised/"
MAT_COOKIE_PIECE = STYLISED + "M_CookiePiece.M_CookiePiece"
BP_FLOOR_PATH = "/Game/BallMania/Placeables/BreakawayFloor/BP_BreakawayFloor"
BP_FLOOR_OBJ = BP_FLOOR_PATH + ".BP_BreakawayFloor"
FX_DIR = "/Game/BallMania/Effects/Cookie"
FX_SYSTEM = FX_DIR + "/PS_CookieBreak_System.PS_CookieBreak_System"
FX_EMITTER = "PS_CookieBreak"
CRUMB_MAT = FX_DIR + "/M_CookieCrumb"
PIECE_DIR = STYLISED + "Pieces"
SPLIT_DIR = STYLISED + "Pieces/Split"

# Biscuit colour shown on the cut faces (CrumbColor), and CrackScale: 1 on top and dough, 0 on chips so the
# warning pulse leaves the chips alone.
CRUMB_COLOURS = {
    STYLISED + "MI_CookieChoc_Top":    ((0.88, 0.58, 0.24, 1.0), 1.0),
    STYLISED + "MI_CookieChoc_Dough":  ((0.82, 0.52, 0.20, 1.0), 1.0),
    STYLISED + "MI_CookieChoc_Chip":   ((0.45, 0.28, 0.14, 1.0), 0.0),
    STYLISED + "MI_CookiePink_Top":    ((0.84, 0.54, 0.24, 1.0), 1.0),
    STYLISED + "MI_CookiePink_Dough":  ((0.86, 0.58, 0.26, 1.0), 1.0),
    STYLISED + "MI_CookiePink_Chip":   ((0.96, 0.90, 0.82, 1.0), 0.0),
    STYLISED + "MI_CookieMint_Top":    ((0.84, 0.54, 0.24, 1.0), 1.0),
    STYLISED + "MI_CookieMint_Dough":  ((0.86, 0.56, 0.24, 1.0), 1.0),
    STYLISED + "MI_CookieMint_Chip":   ((0.45, 0.28, 0.14, 1.0), 0.0),
    STYLISED + "MI_CookieDouble_Top":  ((0.62, 0.40, 0.20, 1.0), 1.0),
    STYLISED + "MI_CookieDouble_Dough": ((0.58, 0.36, 0.17, 1.0), 1.0),
    STYLISED + "MI_CookieDouble_Chip": ((0.94, 0.80, 0.54, 1.0), 0.0),
}

# ---------------------------------------------------------------------------------------------------------
# M_CookiePiece
# ---------------------------------------------------------------------------------------------------------
# Shared by the offset and the normal: how far this vertex's chunk has turned and moved, in mesh space.
# U1/U2/U3 are the data channels (UV0-2 of a split mesh), constant across a chunk, so every vertex of a chunk gets the same answer and
# the chunk stays rigid. TUNE the numbers here: distances are mesh centimetres (a piece is about 125 across
# before the spawner scales it roughly 2.5x), angles are degrees.
CHUNK_MOTION = r"""
float cid = U3.x;
float isSplit = Is;
float h1 = frac(sin(cid * 91.7 + Seed * 37.1) * 43758.5453);
float h2 = frac(sin(cid * 57.3 + Seed * 11.9) * 24634.6345);
float3 dirv = float3(U2.x, U2.y, 0.0);
float3 axis = float3(-dirv.y, dirv.x, 0.0);
float rattle = sin(T * (34.0 + 19.0 * h1) + h2 * 6.2832) * Warn;
// outer edge dips as the seams open; each chunk tips by its own amount
float tilt = radians(Split * (1.5 + 5.0 * h1) + rattle * 1.7 + Fall * (35.0 + 85.0 * h2));
float twist = radians(Split * (h2 - 0.5) * 6.0 + rattle * 0.8 + Fall * (h1 - 0.5) * 150.0);
float open = Split * 3.1 * (0.6 + 0.8 * h2) + Fall * 30.0 * (0.4 + h1);
float drop = -Split * 2.2 * h1 + rattle * 0.5 - Fall * 16.0 * h2;
float ct = cos(tilt); float st = sin(tilt);
float cw = cos(twist); float sw = sin(twist);
"""

# Turns a vector with the chunk: twist about Z, then tip about the horizontal axis across the chunk's direction.
CHUNK_TURN = r"""
V = float3(V.x * cw - V.y * sw, V.x * sw + V.y * cw, V.z);
V = V * ct + cross(axis, V) * st + axis * dot(axis, V) * (1.0 - ct);
"""

WPO_HLSL = CHUNK_MOTION + r"""
float3 pivot = float3(U1.x * 128.0, U1.y * 128.0, -2.0);
float3 V = P - pivot;
""" + CHUNK_TURN + r"""
float3 moved = pivot + V + dirv * open + float3(0.0, 0.0, drop);
return (moved - P) * isSplit;
"""

NORMAL_HLSL = CHUNK_MOTION + r"""
float3 V = normalize(N);
if (isSplit > 0.5)
{
""" + CHUNK_TURN + r"""
}
return V;
"""

# rgb = base colour, OutE = emissive. Cut faces show biscuit and glow with the warning; the rest of the piece
# pulses brighter in the last stage. Mask is CrackScale (0 on chips).
COLOUR_HLSL = r"""
float3 q0 = P / 20.0 + float3(Seed * 11.3, Seed * 7.1, Seed * 5.7);
float n0 = sin(q0.x + sin(q0.y * 1.8)) * sin(q0.y * 1.4 + sin(q0.x * 1.2));
float3 col = C * (0.94 + smoothstep(-0.08, 0.14, n0) * 0.13);
float pulse = 0.5 + 0.5 * sin(T * 13.0 + Seed * 6.2832);
OutE = float3(0.0, 0.0, 0.0);
if (U3.y > 0.5 && Is > 0.5)
{
    // a snapped biscuit face: coarse crumb, lighter than the crust
    float3 cell = floor(P * 0.30 + Seed * 3.0);
    float grain = 0.84 + 0.22 * frac(sin(dot(cell, float3(12.9898, 78.233, 37.719))) * 43758.5453);
    col = Crumb * grain;
    OutE = Crumb * (0.10 * Split + Warn * (0.30 + 0.75 * pulse));
}
else
{
    float flash = Warn * pulse * Mask;
    col = lerp(col, lerp(col, float3(1.0, 0.93, 0.78), 0.6), flash * 0.55);
    OutE = col * flash * 0.30;
}
return float4(col, 1.0);
"""


def _guard_not_pie():
    assert not unreal.EditorLevelLibrary.get_pie_worlds(False), "Stop PIE before running cookie_crumble_rework!"


async def rebuild_cookie_material():
    """Rebuilds M_CookiePiece's graph from the HLSL above and saves it."""
    _guard_not_pie()
    mat_ref = {"refPath": MAT_COOKIE_PIECE}
    mat = unreal.load_asset(STYLISED + "M_CookiePiece")
    assert mat is not None
    tool = "EditorToolset.MaterialToolset."

    for mp in ["MP_BaseColor", "MP_EmissiveColor", "MP_Roughness", "MP_Metallic", "MP_WorldPositionOffset", "MP_Normal"]:
        try:
            await call_tool(tool + "DisconnectFromOutput", material=mat_ref, materialProperty=mp)
        except Exception:
            pass
    for e in await call_tool(tool + "GetExpressions", materialOrFunction=mat_ref):
        await call_tool(tool + "DeleteExpression", materialOrFunction=mat_ref, expression=e)

    async def add(cls_name, x, y, props=None):
        e = await call_tool(tool + "AddExpression", materialOrFunction=mat_ref,
                            expressionClass={"refPath": "/Script/Engine.%s" % cls_name}, x=x, y=y)
        obj = unreal.load_object(None, e["refPath"])
        for k, v in (props or {}).items():
            obj.set_editor_property(k, v)
        return e

    async def link(src, out_pin, dst, in_pin=None):
        if in_pin is None:                              # single-input nodes: take whatever the pin is called
            pins = await call_tool(tool + "GetExpressionInputNames", expression=dst)
            in_pin = pins[0] if pins else ""
        await call_tool(tool + "ConnectExpressions", fromExpression=src, fromOutputName=out_pin,
                        toExpression=dst, toInputName=in_pin)

    async def custom(x, y, desc, code, out_type, inputs, extra=None):
        e = await add("MaterialExpressionCustom", x, y)
        obj = unreal.load_object(None, e["refPath"])
        obj.set_editor_property("output_type", out_type)
        obj.set_editor_property("description", desc)
        obj.set_editor_property("code", code)
        arr = []
        for name, _ in inputs:
            ci = unreal.CustomInput()
            ci.set_editor_property("input_name", name)
            arr.append(ci)
        obj.set_editor_property("inputs", arr)
        if extra:
            outs = []
            for name, t in extra:
                co = unreal.CustomOutput()
                co.set_editor_property("output_name", name)
                co.set_editor_property("output_type", t)
                outs.append(co)
            obj.set_editor_property("additional_outputs", outs)
        for name, (src, pin) in inputs:
            await link(src, pin, e, name)
        return e

    async def transform(x, y, src, dst):
        T = unreal.MaterialVectorCoordTransformSource
        D = unreal.MaterialVectorCoordTransform
        return await add("MaterialExpressionTransform", x, y, {
            "transform_source_type": getattr(T, "TRANSFORMSOURCE_" + src),
            "transform_type": getattr(D, "TRANSFORM_" + dst)})

    # the normal pin takes world space, so nothing needs tangents (or the UVs they are built from)
    mat.set_editor_property("tangent_space_normal", False)

    LC = unreal.LinearColor
    col = await add("MaterialExpressionVectorParameter", -1100, -420, {"parameter_name": "Color", "default_value": LC(0.72, 0.40, 0.12, 1)})
    crumb = await add("MaterialExpressionVectorParameter", -1100, -240, {"parameter_name": "CrumbColor", "default_value": LC(0.88, 0.58, 0.24, 1)})
    scalars = {}
    for i, (name, default) in enumerate([("Split", 0.0), ("Warn", 0.0), ("Fall", 0.0), ("CrackSeed", 0.0), ("CrackScale", 1.0), ("SplitMesh", 0.0)]):
        scalars[name] = await add("MaterialExpressionScalarParameter", -1100, -60 + 90 * i, {"parameter_name": name, "default_value": default})
    time = await add("MaterialExpressionTime", -1100, 400)
    uv = [None] + [await add("MaterialExpressionTextureCoordinate", -1100, 480 + 90 * i, {"coordinate_index": i}) for i in range(3)]
    pre = await add("MaterialExpressionPreSkinnedPosition", -1100, 780)
    interp = await add("MaterialExpressionVertexInterpolator", -860, 780)
    await link(pre, "", interp)
    vnorm = await add("MaterialExpressionVertexNormalWS", -1100, 880)
    nloc = await transform(-860, 880, "WORLD", "LOCAL")
    await link(vnorm, "", nloc)

    S = lambda n: (scalars[n], "")
    F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3
    F4 = unreal.CustomMaterialOutputType.CMOT_FLOAT4
    motion_in = [("U1", (uv[1], "")), ("U2", (uv[2], "")), ("U3", (uv[3], "")), ("Split", S("Split")),
                 ("Warn", S("Warn")), ("Fall", S("Fall")), ("T", (time, "")), ("Seed", S("CrackSeed")), ("Is", S("SplitMesh"))]

    wpo = await custom(-420, 300, "Chunk offset in mesh space", WPO_HLSL, F3, [("P", (pre, ""))] + motion_in)
    wpo_world = await transform(-120, 300, "LOCAL", "WORLD")
    await link(wpo, "", wpo_world)

    nrm = await custom(-420, 620, "Normal turned with its chunk", NORMAL_HLSL, F3, [("N", (nloc, ""))] + motion_in)
    nrm_world = await transform(-120, 620, "LOCAL", "WORLD")
    await link(nrm, "", nrm_world)
    nrm_unit = await add("MaterialExpressionNormalize", 80, 620)
    await link(nrm_world, "", nrm_unit)

    colour = await custom(-420, -200, "Biscuit, cut faces and warning pulse", COLOUR_HLSL, F4,
                          [("C", (col, "RGB")), ("Crumb", (crumb, "RGB")), ("P", (interp, "")), ("U3", (uv[3], "")),
                           ("Split", S("Split")), ("Warn", S("Warn")), ("Seed", S("CrackSeed")), ("T", (time, "")),
                           ("Mask", S("CrackScale")), ("Is", S("SplitMesh"))], extra=[("OutE", F3)])
    rgb = await add("MaterialExpressionComponentMask", -120, -200, {"r": True, "g": True, "b": True, "a": False})
    await link(colour, "", rgb)
    rough = await add("MaterialExpressionConstant", 80, 60, {"r": 1.0})
    metal = await add("MaterialExpressionConstant", 80, 140, {"r": 0.0})

    for e, out_pin, prop in [(rgb, "", "MP_BaseColor"), (colour, "OutE", "MP_EmissiveColor"),
                             (nrm_unit, "", "MP_Normal"), (wpo_world, "", "MP_WorldPositionOffset"),
                             (rough, "", "MP_Roughness"), (metal, "", "MP_Metallic")]:
        await call_tool(tool + "ConnectToOutput", expression=e, outputName=out_pin, materialProperty=prop)

    await call_tool(tool + "Recompile", materialOrFunction=mat_ref)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return "M_CookiePiece rebuilt & saved"


def update_crumb_colours():
    """Set CrumbColor and CrackScale on all 12 MI_Cookie* material instances."""
    _guard_not_pie()
    lib = unreal.MaterialEditingLibrary
    updated = []
    for path, (rgba, scale) in CRUMB_COLOURS.items():
        mi = unreal.load_asset(path)
        if not mi:
            raise RuntimeError(f"Missing material instance: {path}")
        lib.set_material_instance_vector_parameter_value(mi, "CrumbColor", unreal.LinearColor(*rgba))
        lib.set_material_instance_scalar_parameter_value(mi, "CrackScale", scale)
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
        updated.append(path.split("/")[-1])
    return updated


# ---------------------------------------------------------------------------------------------------------
# Crumb effect
# ---------------------------------------------------------------------------------------------------------
def make_crumb_material():
    """M_CookieCrumb: a crumb takes its colour from the particle, so one effect serves every flavour."""
    _guard_not_pie()
    lib = unreal.MaterialEditingLibrary
    if unreal.EditorAssetLibrary.does_asset_exist(CRUMB_MAT):
        mat = unreal.load_asset(CRUMB_MAT)
        lib.delete_all_material_expressions(mat)
    else:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_CookieCrumb", FX_DIR, unreal.Material, unreal.MaterialFactoryNew())
    pc = lib.create_material_expression(mat, unreal.MaterialExpressionParticleColor, -400, 0)
    rough = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 200)
    rough.set_editor_property("r", 1.0)
    lib.connect_material_property(pc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.set_material_usage(mat, unreal.MaterialUsage.MATUSAGE_NIAGARA_MESH_PARTICLES)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


async def update_crumb_effect():
    """Gives PS_CookieBreak_System a User.CrumbColor that colours its crumbs."""
    _guard_not_pie()
    make_crumb_material()
    tool = "NiagaraToolsets.NiagaraToolset_System."
    sys_ref = {"refPath": FX_SYSTEM}
    colour_type = {"classStructOrEnum": {"refPath": "/Script/CoreUObject.LinearColor"}}
    await call_tool(tool + "AddUserVariables", system=sys_ref, variablesToAdd=[{
        "name": "CrumbColor", "type": colour_type, "description": "Colour of this burst's crumbs",
        "defaultValue": {"struct": {"refPath": "/Script/CoreUObject.LinearColor"},
                         "value": {"r": 0.82, "g": 0.52, "b": 0.20, "a": 1.0}}}])
    await call_tool(tool + "SetStackInputData",
                    stackInputRef={"system": sys_ref, "emitterName": FX_EMITTER, "scriptName": "ParticleSpawnScript",
                                   "moduleName": "InitializeParticle", "inputNameStack": ["Color"]},
                    inputData={"struct": {"refPath": "/Script/NiagaraEditor.NiagaraExt_StackInputData_Linked"},
                               "value": {"linkedVariable": {"name": "User.CrumbColor", "type": colour_type}}})
    await call_tool(tool + "SetRendererData",
                    rendererRef={"system": sys_ref, "emitterName": FX_EMITTER, "rendererIndex": 0},
                    rendererData={"propertyValues": json.dumps({
                        "bOverrideMaterials": True,
                        "OverrideMaterials": [{"explicitMat": {"refPath": CRUMB_MAT + ".M_CookieCrumb"}}]})})
    state = await call_tool(tool + "GetSystemCompileState", system=sys_ref)
    fx = unreal.load_asset(FX_DIR + "/PS_CookieBreak_System")
    unreal.EditorAssetLibrary.save_loaded_asset(fx)
    return json.loads(json.dumps(state, default=str))


# ---------------------------------------------------------------------------------------------------------
# BP_BreakawayFloor
# ---------------------------------------------------------------------------------------------------------
# TUNE: the stage targets in ApplyCrackVisuals (Split, Warn) and the whole-piece tilt in ReceiveTick. The whole
# piece only tilts a little, because the ball stands on the flat collider and a big tilt shows as floating.
BP_FLOOR_DSL = r"""
(event `StartCrumbling`
  ; host only; safe to call every frame
  (if (and (`self.HasAuthority`) (not (`self.Crumbling`)))
    (set `self.Crumbling` true)
    (`self.CrumbleStep`)
    (`KismetSystemLibrary.K2_SetTimer` self "CrumbleStep" (`self.crumbleStepTime`) true)))

(event `self.ReceiveBeginPlay`
  (`self.SetActorTickEnabled` false)
  (set `self.CrackSeed` (`KismetMathLibrary.Fraction` (`KismetMathLibrary.Abs` (+ (* (.x (`self.K2_GetActorLocation`)) 0.0137) (* (.y (`self.K2_GetActorLocation`)) 0.0291)))))
  (set `self.TiltAxis` (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.Cos` (* (`self.CrackSeed`) 6.283185)) (`KismetMathLibrary.Sin` (* (`self.CrackSeed`) 6.283185)) 0.0))
  ; the piece shown is the pre-cut copy of PieceMesh when there is one; the ball stands on the original
  (set `self.SplitIndex` (`KismetArrayLibrary.Array_Find` (`self.SplitKeys`) (`self.PieceMesh`)))
  (if (>= (`self.SplitIndex`) 0)
    (`StaticMeshComponent.SetStaticMesh` (`self.Floor`) (`|GetArrayItem` (`self.SplitVals`) (`self.SplitIndex`)))
    (else
      (`StaticMeshComponent.SetStaticMesh` (`self.Floor`) (`self.PieceMesh`))))
  (`PrimitiveComponent.SetMaterial` (`self.Floor`) 0 (`|GetArrayItem` (`self.TopMats`) (`self.Flavour`)))
  (`PrimitiveComponent.SetMaterial` (`self.Floor`) 1 (`|GetArrayItem` (`self.DoughMats`) (`self.Flavour`)))
  (`PrimitiveComponent.SetMaterial` (`self.Floor`) 2 (`|GetArrayItem` (`self.ChipMats`) (`self.Flavour`)))
  (`PrimitiveComponent.SetCollisionEnabled` (`self.Floor`) "NoCollision")
  (`StaticMeshComponent.SetStaticMesh` (`self.SolidCollider`) (`self.PieceMesh`))
  (`PrimitiveComponent.SetMaterial` (`self.SolidCollider`) 0 (`|GetArrayItem` (`self.TopMats`) (`self.Flavour`)))
  (`PrimitiveComponent.SetCollisionEnabled` (`self.SolidCollider`) "QueryAndPhysics")
  (`StaticMeshComponent.SetStaticMesh` (`self.Collision`) (`self.PieceMesh`))
  (`SceneComponent.K2_SetRelativeLocation` (`self.Collision`) (`KismetMathLibrary.MakeVector` 0.0 0.0 10.0) false false)
  (`SceneComponent.SetRelativeScale3D` (`self.Collision`) (`KismetMathLibrary.MakeVector` 0.95 0.95 1.0))
  (if (`self.HasAuthority`)
    (set `self.currentFloorHealth` (`self.maxFloorHealth`))
    (else
      (if (< (`self.currentFloorHealth`) (`self.maxFloorHealth`))
        (`self.ApplyCrackVisuals`)))))

(event `self.Collision.OnComponentBeginOverlap`
  (params (OverlappedComponent :type "PrimitiveComponent Object Reference") (OtherActor :type "Actor Object Reference") (OtherComp :type "PrimitiveComponent Object Reference") (OtherBodyIndex :type Integer) (bFromSweep :type Boolean) (SweepResult :type "HitResult Structure (by ref)"))
  (cast `/Game/BallMania/Core/Characters/BP_Character` OtherActor)
  (`self.StartCrumbling`))

(event `CrumbleStep`
  (set `self.currentFloorHealth` (- (`self.currentFloorHealth`) 1.0))
  (if (< (`self.currentFloorHealth`) 0.0)
    (`KismetSystemLibrary.K2_ClearTimer` self "CrumbleStep")
    (set `self.Falling` true)
    (`self.SetLifeSpan` self 1.2)))

(event `Crumbs`
  (params (Size :type Float) (Chips :type Boolean))
  ; cosmetic, on every machine: biscuit and topping crumbs in this piece's flavour, chips too when it breaks
  (bind _dough (`NiagaraFunctionLibrary.SpawnSystemAtLocation` "/Game/BallMania/Effects/Cookie/PS_CookieBreak_System.PS_CookieBreak_System" (`self.K2_GetActorLocation`) (struct) (`KismetMathLibrary.MakeVector` Size Size Size)))
  (`NiagaraComponent.SetVariableLinearColor` _dough "User.CrumbColor" (`|GetArrayItem` (`self.DoughCols`) (`self.Flavour`)))
  (bind _top (`NiagaraFunctionLibrary.SpawnSystemAtLocation` "/Game/BallMania/Effects/Cookie/PS_CookieBreak_System.PS_CookieBreak_System" (`self.K2_GetActorLocation`) (struct) (`KismetMathLibrary.MakeVector` (* Size 0.8) (* Size 0.8) (* Size 0.8))))
  (`NiagaraComponent.SetVariableLinearColor` _top "User.CrumbColor" (`|GetArrayItem` (`self.TopCols`) (`self.Flavour`)))
  (if Chips
    (bind _chip (`NiagaraFunctionLibrary.SpawnSystemAtLocation` "/Game/BallMania/Effects/Cookie/PS_CookieBreak_System.PS_CookieBreak_System" (`self.K2_GetActorLocation`) (struct) (`KismetMathLibrary.MakeVector` (* Size 0.55) (* Size 0.55) (* Size 0.55))))
    (`NiagaraComponent.SetVariableLinearColor` _chip "User.CrumbColor" (`|GetArrayItem` (`self.ChipCols`) (`self.Flavour`)))))

(event `ApplyCrackVisuals`
  (set `self.CrackSeed` (`KismetMathLibrary.Fraction` (`KismetMathLibrary.Abs` (+ (* (.x (`self.K2_GetActorLocation`)) 0.0137) (* (.y (`self.K2_GetActorLocation`)) 0.0291)))))
  (set `self.TiltAxis` (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.Cos` (* (`self.CrackSeed`) 6.283185)) (`KismetMathLibrary.Sin` (* (`self.CrackSeed`) 6.283185)) 0.0))
  (set `self.StageAge` 0.0)
  (set `self.ShedAge` 0.0)
  (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Floor`) "CrackSeed" (`self.CrackSeed`))
  ; only a pre-cut mesh carries chunk numbers; on any other mesh the material must leave the UVs alone
  (if (>= (`self.SplitIndex`) 0)
    (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Floor`) "SplitMesh" 1.0))
  ; chunks move outside the piece's own bounds
  (`PrimitiveComponent.SetBoundsScale` (`self.Floor`) 2.5)
  (`self.SetActorTickEnabled` true)
  (if (== (`self.currentFloorHealth`) 1.0)
    (set `self.SplitTarget` 0.5)
    (set `self.WarnTarget` 0.3)
    (elif (== (`self.currentFloorHealth`) 0.0)
      (set `self.SplitTarget` 1.0)
      (set `self.WarnTarget` 1.0))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  ; runs only while crumbling or falling
  (if (`self.Falling`)
    (set `self.FallVal` (`KismetMathLibrary.FMin` (+ (`self.FallVal`) (* DeltaSeconds 1.1)) 1.0))
    (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Floor`) "Fall" (`self.FallVal`))
    (else
      (set `self.StageAge` (+ (`self.StageAge`) DeltaSeconds))
      (set `self.ShedAge` (+ (`self.ShedAge`) DeltaSeconds))
      (set `self.SplitVal` (`KismetMathLibrary.FInterpTo` (`self.SplitVal`) (`self.SplitTarget`) DeltaSeconds 16.0))
      (set `self.WarnVal` (`KismetMathLibrary.FInterpTo` (`self.WarnVal`) (`self.WarnTarget`) DeltaSeconds 12.0))
      (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Floor`) "Split" (`self.SplitVal`))
      (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Floor`) "Warn" (`self.WarnVal`))
      (bind _jolt (/ (`KismetMathLibrary.Sin` (* (`self.StageAge`) 38.0)) (+ 1.0 (* (`self.StageAge`) 9.0))))
      (bind _rock (* (`KismetMathLibrary.Sin` (* (`self.StageAge`) (+ 22.0 (* (`self.WarnVal`) 16.0)))) (+ (* (`self.SplitVal`) 0.6) (* (`self.WarnVal`) 1.4))))
      (bind _tilt (+ (+ (* (`self.SplitVal`) 2.5) (* (`self.WarnVal`) 2.5)) (+ (* _jolt 2.5) _rock)))
      (bind _shud (+ (* (`self.SplitVal`) 0.8) (* (`self.WarnVal`) 2.6)))
      (bind _sx (* (`KismetMathLibrary.Sin` (+ (* (`self.StageAge`) 52.0) (* (`self.CrackSeed`) 6.28318))) _shud))
      (bind _sy (* (`KismetMathLibrary.Cos` (- (* (`self.StageAge`) 47.0) (* (`self.CrackSeed`) 6.28318))) _shud))
      (bind _sz (+ (+ (* (`self.SplitVal`) -2.0) (* (`self.WarnVal`) -1.5)) (* _jolt -1.2)))
      (`SceneComponent.K2_SetRelativeLocationAndRotation` (`self.Floor`) (`KismetMathLibrary.MakeVector` _sx _sy _sz) (`KismetMathLibrary.MakeRotator` (* _tilt (.y (`self.TiltAxis`))) (* _tilt (.x (`self.TiltAxis`))) 0.0) false false)
      ; in the last stage the piece keeps shedding crumbs until it goes
      (if (and (>= (`self.WarnTarget`) 1.0) (> (`self.ShedAge`) 0.22))
        (set `self.ShedAge` 0.0)
        (`self.Crumbs` 0.3 false)))))

(fn `OnRep_currentFloorHealth`
  (if (== (`self.currentFloorHealth`) 1.0)
    (`GameplayStatics.PlaySoundAtLocation` (`KismetArrayLibrary.Array_Random` (`self.CrackSounds`)) (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeRotator` 0.0) (`KismetMathLibrary.RandomFloatInRange` 1.1 1.4) (`KismetMathLibrary.RandomFloatInRange` 0.9 1.1) 0.0 null (`self.CrumbleConcurrency`))
    (`self.Crumbs` 0.36 false)
    (`self.ApplyCrackVisuals`)
    (elif (== (`self.currentFloorHealth`) 0.0)
      (`self.Crumbs` 0.45 false)
      (`self.ApplyCrackVisuals`))))

(fn `OnRep_Falling`
  (`self.SetActorTickEnabled` true)
  (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Floor`) "Split" 1.0)
  (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Floor`) "Warn" 0.4)
  (`PrimitiveComponent.SetBoundsScale` (`self.Floor`) 4.0)
  (`GameplayStatics.PlaySoundAtLocation` (`KismetArrayLibrary.Array_Random` (`self.BreakSounds`)) (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeRotator` 0.0) (`KismetMathLibrary.RandomFloatInRange` 1.0 1.3) (`KismetMathLibrary.RandomFloatInRange` 0.9 1.1) 0.0 null (`self.CrumbleConcurrency`))
  (`PrimitiveComponent.SetCollisionEnabled` (`self.Collision`) "NoCollision")
  (`PrimitiveComponent.SetCollisionEnabled` (`self.SolidCollider`) "NoCollision")
  (`PrimitiveComponent.SetCollisionResponseToAllChannels` (`self.Floor`) "ECR_Ignore")
  (`PrimitiveComponent.SetCollisionEnabled` (`self.Floor`) "PhysicsOnly")
  (`PrimitiveComponent.SetSimulatePhysics` (`self.Floor`) true)
  (`PrimitiveComponent.AddAngularImpulseInDegrees` (`self.Floor`) (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.RandomFloatInRange` -60.0 60.0) (`KismetMathLibrary.RandomFloatInRange` -60.0 60.0) (`KismetMathLibrary.RandomFloatInRange` -25.0 25.0)) "None" true)
  (`self.Crumbs` 0.72 true))

(fn `UserConstructionScript`)
"""

NEW_VARS = [
    ("SplitKeys", "Array of StaticMesh Object Reference"),
    ("SplitVals", "Array of StaticMesh Object Reference"),
    ("SplitIndex", "Integer"),
    ("SplitVal", "Float"),
    ("SplitTarget", "Float"),
    ("FallVal", "Float"),
    ("ShedAge", "Float"),
    ("DoughCols", "Array of LinearColor Structure"),
    ("TopCols", "Array of LinearColor Structure"),
    ("ChipCols", "Array of LinearColor Structure"),
]
OLD_VARS = ["CrackVal", "CrackTarget"]


def _var_names(listed):
    listed = listed if isinstance(listed, list) else listed["variables"]
    return {v["name"] for v in listed}


def _split_pairs():
    """(original piece, its split copy) for every split mesh that has been imported."""
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    pairs = []
    for data in reg.get_assets_by_path(SPLIT_DIR, False):
        name = str(data.asset_name)
        if not name.endswith("_Split"):
            continue
        orig = unreal.load_asset("%s/%s" % (PIECE_DIR, name[:-6]))
        split = unreal.load_asset("%s/%s" % (SPLIT_DIR, name))
        if orig and split:
            pairs.append((orig, split))
    return sorted(pairs, key=lambda p: p[0].get_name())


def _colour(material):
    c = unreal.MaterialEditingLibrary.get_material_instance_vector_parameter_value(material, "Color")
    return unreal.LinearColor(c.r, c.g, c.b, 1.0)


async def update_bp_breakaway_floor():
    """Variables, graph and defaults of BP_BreakawayFloor."""
    _guard_not_pie()
    bp = unreal.load_asset(BP_FLOOR_PATH)
    assert bp is not None
    bp_ref = {"refPath": BP_FLOOR_OBJ}
    tool = "BlueprintToolsets.BlueprintToolset."

    existing = _var_names(await call_tool(tool + "ListVariables", blueprint=bp_ref, scope="Member"))
    for vname, vtype in NEW_VARS:
        if vname not in existing:
            await call_tool(tool + "AddVariable", blueprint=bp_ref, variableName=vname, typeName=vtype)

    path = PROJECT + "Saved/cookie_floor.dsl"          # long DSL goes by file, see docs/unreal/editor-scripting.md
    open(path, "w", encoding="utf-8").write(BP_FLOOR_DSL)
    res = await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=BP_FLOOR_OBJ, dsl=open(path, encoding="utf-8").read())
    await call_tool(tool + "CompileBlueprint", blueprint=bp_ref)

    existing = _var_names(await call_tool(tool + "ListVariables", blueprint=bp_ref, scope="Member"))
    for vname in OLD_VARS:                              # nothing reads these once the graph is rewritten
        if vname in existing:
            await call_tool(tool + "RemoveVariable", blueprint=bp_ref, variableName=vname)
    await call_tool(tool + "CompileBlueprint", blueprint=bp_ref)

    cdo = unreal.get_default_object(unreal.load_object(None, BP_FLOOR_PATH + ".BP_BreakawayFloor_C"))
    pairs = _split_pairs()
    cdo.set_editor_property("SplitKeys", [a for a, _ in pairs])
    cdo.set_editor_property("SplitVals", [b for _, b in pairs])
    cdo.set_editor_property("SplitIndex", -1)
    for var, mats in (("DoughCols", "DoughMats"), ("TopCols", "TopMats"), ("ChipCols", "ChipMats")):
        cdo.set_editor_property(var, [_colour(m) for m in cdo.get_editor_property(mats)])
    tick = cdo.get_editor_property("primary_actor_tick")
    tick.set_editor_property("start_with_tick_enabled", False)
    cdo.set_editor_property("primary_actor_tick", tick)
    cdo.set_editor_property("currentFloorHealth", cdo.get_editor_property("maxFloorHealth"))

    await call_tool(tool + "CompileBlueprint", blueprint=bp_ref)
    saved = unreal.EditorAssetLibrary.save_loaded_asset(bp)
    warnings = res["warnings"] if "warnings" in res else []
    return {"saved": saved, "split_meshes": len(pairs), "dsl_warnings": [str(w) for w in warnings][:20]}


async def run_rework():
    _guard_not_pie()
    out = {"material": await rebuild_cookie_material()}
    out["instances"] = len(update_crumb_colours())
    out["effect"] = await update_crumb_effect()
    out["floor"] = await update_bp_breakaway_floor()
    return out
