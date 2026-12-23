"""Lightning Rod's living storm cloud (22 December 2026). Run with the hills map open and no PIE:

    blender --background --python Tools/blender/build_kit.py -- storm_cloud
    python Tools/mp_test/run.py Tools/lightning_rod_storm.py

BP_LR_Storm (placed in LightningRod.umap instead of the old SM_Storm_Thunderhead) turns SM_Storm_Cloud slowly and feeds
M_LR_StormCloud from the storm times BP_LR_GS already replicates, on each machine: nothing new goes over the network.
Cloud custom primitive data: 0 charge 0..1, 1 seconds since the strike (below 0 before it), 2 and 3 where the highest ball
is (cm, world), 4 strike power, 5 last strike (pink).
"""
R = '/Game/BallMania/Minigames/LightningRod/'
KIT = '/Game/BallMania/Art/Stylised/Kit'
FBX = 'G:/Documents/Projects/BallMania/Imports/Meshes/Kit/SM_Storm_Cloud.fbx'
lib, E, M = u.BlueprintEditorLibrary, u.EditorAssetLibrary, u.MaterialEditingLibrary
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
assert not L.is_in_play_in_editor(), 'stop PIE first'
level = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert level.get_path_name().startswith(R + 'LightningRod.'), 'open the hills map first'

NOISE = """
struct Cl {
    static float h(int3 c) {
        uint n = uint(c.x)*73856093u ^ uint(c.y)*19349663u ^ uint(c.z)*83492791u;
        n = n*747796405u + 2891336453u; n = ((n >> ((n >> 28u) + 4u)) ^ n)*277803737u;
        return float(((n >> 22u) ^ n) & 0xFFFFu)/65535.0;
    }
    static float n3(float3 p) {
        float3 b = floor(p), f = p - b; f = f*f*(3.0 - 2.0*f); int3 c = int3(b);
        return lerp(lerp(lerp(h(c), h(c + int3(1,0,0)), f.x), lerp(h(c + int3(0,1,0)), h(c + int3(1,1,0)), f.x), f.y),
                    lerp(lerp(h(c + int3(0,0,1)), h(c + int3(1,0,1)), f.x), lerp(h(c + int3(0,1,1)), h(c + int3(1,1,1)), f.x), f.y), f.z);
    }
};
"""
WPO = NOISE + """
// slow billowing, wider than it is tall
float a = Cl::n3(Here*0.0011 + float3(0, 0, Time*0.10)) - 0.5, b = Cl::n3(Here*0.0032 + float3(Time*0.13, 0, 9.0)) - 0.5;
return normalize(N)*(a*170.0 + b*70.0);
"""
LOOK = NOISE + """
float3 n = normalize(N);
float soft = Cl::n3(Here*0.0045 + float3(0, 0, Time*0.09)) - 0.5;
float l = dot(n, normalize(float3(0.45, -0.62, 0.64)))*0.5 + 0.5 + soft*0.22;
float e = max(fwidth(l), 0.004);
float3 col = lerp(Dark.rgb, Mid.rgb, smoothstep(-e, e, l - 0.36));
col = lerp(col, Lit.rgb, smoothstep(-e, e, l - 0.70));

float3 glow = lerp(float3(0.24, 0.05, 0.95), float3(0.95, 0.04, 0.36), Last), hot = lerp(float3(0.62, 0.42, 1.0), float3(1.0, 0.45, 0.7), Last);
float under = 0.55 + 0.45*saturate(0.4 - n.z);        // light inside the cloud shows most from below
float away = length(Here.xy - float2(HitX, HitY))/100.0;
float g = 0.0;
// the charge gathers over the highest ball, tighter and brighter until it lands
if (Charge > 0.0 && Dt < 0.0) {
    float beat = 0.9 + 0.1*sin(Time*lerp(5.0, 22.0, Charge));
    g = Charge*beat*saturate(1.25 - away/lerp(9.0, 15.0, Charge));
}
// flickers wander about inside it, more often as it charges
[unroll] for (int i = 0; i < 2; ++i) {
    float t = Time*(1.7 + 0.6*i) + i*4.7, k = floor(t), f = t - k;
    float2 at = (float2(Cl::h(int3(k, i, 3)), Cl::h(int3(k, i, 8))) - 0.5)*7000.0;
    float on = step(Cl::h(int3(k, i, 5)), 0.35 + 0.5*Charge);
    float blink = f < 0.10 ? 1.0 : (f < 0.17 ? 0.25 : saturate(1.0 - (f - 0.17)*3.0)*0.8);
    g = max(g, 0.62*on*blink*saturate(1.2 - length(Here.xy - at)/1100.0));
}
// the strike lights the whole cloud from where it leaves, with the same second flicker as the bolt
if (Dt >= 0.0 && Dt < 0.6) {
    float s = Dt < 0.08 ? 1.0 : (Dt < 0.11 ? 0.35 : saturate(1.0 - (Dt - 0.11)/0.49));
    g = max(g, s*Power*(1.35 - away/38.0));
}
g = g*under + soft*0.30*saturate(g*4.0);
float w = max(fwidth(g), 0.004);
col = lerp(col, lerp(col, glow, 0.62), smoothstep(-w, w, g - 0.24));
col = lerp(col, glow, smoothstep(-w, w, g - 0.44));
col = lerp(col, hot, smoothstep(-w, w, g - 0.72));
col = lerp(col, float3(1.3, 1.25, 1.4), smoothstep(-w, w, g - 1.05));
return col;
"""


def material():
    name = 'M_LR_StormCloud'
    mat = u.load_asset(R + name) if E.does_asset_exist(R + name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name, R[:-1], u.Material, u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    mat.set_editor_property('shading_model', u.MaterialShadingModel.MSM_UNLIT)

    def node(cls, x, y, **attrs):
        e = M.create_material_expression(mat, getattr(u, 'MaterialExpression' + cls), x, y)
        for k, v in attrs.items(): e.set_editor_property(k, v)
        return e

    def custom(code, srcs, y, desc):
        ins = []
        for k in srcs:
            i = u.CustomInput(); i.set_editor_property('input_name', k); ins.append(i)
        c = node('Custom', -500, y, inputs=ins, code=code, output_type=u.CustomMaterialOutputType.CMOT_FLOAT3, description=desc)
        for k, e in srcs.items(): assert M.connect_material_expressions(e, '', c, k), k
        return c
    base = dict(Here=node('WorldPosition', -1000, 0, world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),
                N=node('VertexNormalWS', -1000, 120), Time=node('Time', -1000, 240))
    cpd = {k: node('ScalarParameter', -1000, 360 + 100*i, parameter_name=k, use_custom_primitive_data=True, primitive_data_index=i, default_value=v)
           for i, (k, v) in enumerate((('Charge', 0.0), ('Dt', 9.0), ('HitX', 0.0), ('HitY', 0.0), ('Power', 1.0), ('Last', 0.0)))}
    cols = {k: node('VectorParameter', -1300, 220*i, parameter_name=k, default_value=u.LinearColor(*c, 1))
            for i, (k, c) in enumerate(dict(Dark=(0.045, 0.026, 0.125), Mid=(0.105, 0.065, 0.25), Lit=(0.30, 0.22, 0.52)).items())}
    assert M.connect_material_property(custom(LOOK, dict(**base, **cpd, **cols), 0, 'Storm cloud'), '', u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert M.connect_material_property(custom(WPO, base, 600, 'Billow'), '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    M.recompile_material(mat); E.save_loaded_asset(mat, False)
    return mat


mat = material()
await call_tool('EditorToolset.StaticMeshToolset.ImportFile', folderPath=KIT, assetName='SM_Storm_Cloud', sourceFile=FBX, bImportMaterials=False,
                bImportTextures=False, bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
mesh = u.load_asset(KIT + '/SM_Storm_Cloud')
assert mesh.get_num_sections(0) == 1
mesh.set_material(0, mat)
sm = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
nan = sm.get_nanite_settings(mesh); nan.enabled = False; sm.set_nanite_settings(mesh, nan, True)
sm.remove_collisions(mesh); E.save_loaded_asset(mesh, False)

path = R + 'BP_LR_Storm'
if not E.does_asset_exist(path):
    f = u.BlueprintFactory(); f.set_editor_property('parent_class', u.Actor)
    u.AssetToolsHelpers.get_asset_tools().create_asset('BP_LR_Storm', R[:-1], u.Blueprint, f)
bp = u.load_asset(path)
sub, sl = u.get_engine_subsystem(u.SubobjectDataSubsystem), u.SubobjectDataBlueprintFunctionLibrary


def names():
    d = {}
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = sl.get_object(sub.k2_find_subobject_data_from_handle(h))
        if o: d[o.get_name().replace('_GEN_VARIABLE', '')] = (h, o)
    return d


if 'Cloud' not in names():
    h, fail = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=names()['DefaultSceneRoot'][0], new_class=u.StaticMeshComponent, blueprint_context=bp))
    sub.rename_subobject(h, u.Text('Cloud'))
o = names()['Cloud'][1]
o.set_static_mesh(mesh); o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
for k, v in dict(cast_shadow=False, receives_decals=False, mobility=u.ComponentMobility.MOVABLE).items(): o.set_editor_property(k, v)
names()['DefaultSceneRoot'][1].set_editor_property('mobility', u.ComponentMobility.MOVABLE)
lib.add_member_variable(bp, 'Over', lib.get_struct_type(u.Vector.static_struct()))
lib.compile_blueprint(bp)
P, G, K = '`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Cloud`)', '`' + R + 'BP_LR_GS.', '`KismetMathLibrary.'
await call_tool('BlueprintToolsets.BlueprintDslToolset.Write', assetPath=path, dsl=('''(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  ; each machine draws the cloud from the host's replicated storm times; nothing here replicates
  (`SceneComponent.K2_AddLocalRotation` (`self.Cloud`) (%(K)sMakeRotator` 0.0 0.0 (* DeltaSeconds 0.9)) false false)
  (bind (_gs _ok) (cast `%(R)sBP_LR_GS` (`GameplayStatics.GetGameState`) :!pure true))
  (if _ok
    (bind _dt (- (`GameStateBase.GetServerWorldTimeSeconds` _gs) (%(G)sStrikeAt` _gs)))
    ; the glow sits over the highest ball and glides to a new one; once the bolt has left it stays put
    (if (< _dt 0.0)
      (for _rod (%(G)sRods` _gs)
        (if (`KismetSystemLibrary.IsValid` _rod)
          (if (`KismetSystemLibrary.IsValid` (`PlayerState.GetPawn` _rod))
            (set `self.Over` (%(K)sVInterpTo` (`self.Over`) (`self.K2_GetActorLocation` (`PlayerState.GetPawn` _rod)) DeltaSeconds 6.0))))))
    (%(P)s 0 (%(G)sLocalCharge` _gs))
    (%(P)s 1 _dt)
    (%(P)s 2 (.x (`self.Over`)))
    (%(P)s 3 (.y (`self.Over`)))
    (%(P)s 4 (%(K)sSelectFloat` 1.35 1.0 (%(G)sbLastStrike` _gs)))
    (%(P)s 5 (%(K)sSelectFloat` 1.0 0.0 (%(G)sbLastStrike` _gs)))))''' % dict(R=R, P=P, G=G, K=K)))
lib.compile_blueprint(bp); saved = E.save_loaded_asset(bp, False)

gone = [a for a in actors.get_all_level_actors() if a.get_actor_label() in ('Thunderhead', 'StormCloud')]
folder = 'Olympus/Scenery'
for a in gone: actors.destroy_actor(a)
a = actors.spawn_actor_from_class(u.load_class(None, path + '.BP_LR_Storm_C'), u.Vector(0, 0, 5750))
a.set_actor_label('StormCloud'); a.set_folder_path(folder)
dict(bp=saved, replaced=len(gone), tris=mesh.get_num_triangles(0), map=L.save_current_level())
