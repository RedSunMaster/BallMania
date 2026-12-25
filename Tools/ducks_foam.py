"""Ducks in a Row: the foam round a ball that floats half under the bath water.

    python Tools/ducks_foam.py check       compiles the shader as real HLSL with the Windows SDK (dxc and fxc), with instruction counts
    python Tools/ducks_foam.py preview     draws it at rest, rolling, boosting, turning and stopping: Saved/playtest25b/ducks/preview/
    in the editor, Play stopped:  import ducks_foam; ducks_foam.material(); ducks_foam.card()

One flat card per ball (BP_DR_Ball.FoamCard) lies LIFT cm above the water and is drawn by M_DR_BallFoam, one unlit translucent pass. The scene's
depth cuts it, so ball, hat, ducks and soap are always in front. Nothing is networked: BP_DR_Ball.FxDust (in place of the dust other games have)
feeds it from the ball this machine sees. The foam is made of round bubbles that keep their place on the water: a bubble grows when the ball's
bow wave or wake reaches it and shrinks when it has passed. Two flat bands, white and a pale water blue.

Custom primitive data: 0 how wet (0 while the ball is out of the water), 1 and 2 the bow wave (1 = 700 cm/s, on a spring), 3 to 6 the ball's own
path half way down the wake and at its end (world x and y), 7 the wake's strength, 8 a plop (1 just after falling in).
"""
import math
import os
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
FOLDER = "/Game/BallMania/Minigames/DucksInARow"
MAT, CARD = "M_DR_BallFoam", "SM_DR_FoamCard"
SIZE, LIFT = 560.0, 3.2                                      # the card's side; above the drain's rim (2.5) and the scum (0.6)
FOAM, SHADE = (1.5, 1.55, 1.6), (.56, .80, .87)              # above 1 so that it is still white after the game's tone curve: .95 came out grey (25 December 2026)
DATA = ("Wet", "BowX", "BowY", "MidX", "MidY", "EndX", "EndY", "Wake", "Plop")

# How the ball's movement drives it. BP_DR_Ball's variables of the same names; step() below is the same sum as the graph's
TUNE = dict(FoamSpring=80.0, FoamDamp=10.5, WakeRoll=120.0, WakeBoost=120.0, WakeRise=9.0, WakeFall=1.5, WakeFull=600.0)

# Written so that a few word swaps make it GLSL for the preview. Everything in cm
CODE = """
struct Fm {
    static float h(float2 c) { return frac(sin(dot(c, float2(127.1, 311.7)) + 11.7)*43758.5453); }
    // x: how foamy the water is at c, 0 to 1. y: how much of that is white crest and not shaded churn. z: cm from here to where there could be any.
    // c, m and e are measured from the ball's middle
    static float3 foamy(float2 c, float2 bow, float2 m, float2 e, float wake, float plop) {
        float r = max(length(c), 0.01), d = r - 24.5, b = min(length(bow), 1.9);
        float front = dot(c/r, bow)/max(b, 0.05);
        // the bow wave: a crest pushed ahead of the ball that thins out round both sides
        float reach = 3.0 + b*(3.5 + 18.0*smoothstep(-0.1, 1.0, front)) + 20.0*plop;
        float f = saturate(1.2 - d/reach)*max(smoothstep(0.12, 0.6, b)*smoothstep(-0.8, 0.0, front), plop);
        float crest = smoothstep(0.0, 0.45, d/reach);
        // the wake: two arms that open along the way the ball came, and churned water between them close behind it
        float2 k = 2.0*m - 0.5*e, was = float2(0.0, 0.0);
        float best = 100000.0, s = 0.0;
        [unroll] for (int i = 1; i <= 5; ++i) {
            float t = float(i)/5.0;
            float2 at = 2.0*t*(1.0 - t)*k + t*t*e, go = at - was;
            float u = saturate(dot(c - was, go)/max(dot(go, go), 0.01));
            float n = length(c - was - go*u);
            if (n < best) { best = n; s = (float(i) - 1.0 + u)/5.0; }
            was = at;
        }
        float open = 21.0 + 27.0*s*min(wake, 1.4), w = lerp(7.0, 4.5, s);
        float live = saturate(wake*1.4)*saturate(1.5*(1.0 - s))*step(s, 0.999);
        float arm = saturate(1.25 - abs(best - open)/w)*live, churn = saturate(1.25 - best/open)*saturate(1.0 - 2.4*s)*live;
        if (arm > f) { f = arm; crest = 1.0; }
        if (churn > f) { f = churn; crest = 0.35; }
        return float3(f, crest, min(d - 1.3*reach, best - open - 1.3*w));
    }
};
float2 p = At.xy - Centre.xy;
float px = max(length(ddx(p)), length(ddy(p)));
float r = length(p);
if (Wet < 0.01 || r < 18.0) return float4(0.0, 0.0, 0.0, 0.0);
float2 bow = float2(BowX, BowY), m = float2(MidX, MidY) - Centre.xy, e = float2(EndX, EndY) - Centre.xy;
float2 lit = float2(-0.50, -0.86);                            // the bath's sun comes from here
float d = 1000.0, top = 1000.0;
// at rest: a thin ring of small suds where the ball meets the water, slowly breathing
if (r < 40.0) {
    float turn = atan2(p.y, p.x)*2.864789 + Time*0.05, lobe = floor(turn);  // 18 lobes round
    [unroll] for (int j = -1; j <= 1; ++j) {
        float q = lobe + float(j) + 0.5, id = q - 18.0*floor(q/18.0);
        float a = (q - Time*0.05)/2.864789, size = (5.0 + 1.6*Fm::h(float2(id, 3.0)) + 0.5*sin(Time*1.7 + id*2.4))*Wet;
        float2 c = 25.4*float2(cos(a), sin(a));
        d = min(d, length(p - c) - size);
        top = min(top, length(p - c - lit) - size + 1.4);
    }
}
// moving: bubbles that stay where they are on the water, in two sizes
if (length(bow) + Wake + Plop > 0.03 && Fm::foamy(p, bow, m, e, Wake, Plop).z < 24.0) {
    [loop] for (int i = 0; i < 18; ++i) {
        bool big = i > 8;
        float cell = big ? 14.0 : 9.0, off = big ? 7.31 : 0.0;
        float2 n = floor(At.xy/cell + off) + float2(float(i % 3) - 1.0, float((i % 9)/3) - 1.0);
        float h1 = Fm::h(n), h2 = Fm::h(n + 53.7);
        float2 c = (n + 0.5 + 0.55*float2(h1 - 0.5, h2 - 0.5) - off)*cell - Centre.xy;
        float3 f = Fm::foamy(c, bow, m, e, Wake, Plop);
        float size = cell*0.80*sqrt(f.x*Wet)*(0.74 + 0.38*Fm::h(n + 17.3)) + 0.25*sin(Time*3.0 + h1*40.0);
        if (size > 2.6) {
            d = min(d, length(p - c) - size);
            top = min(top, length(p - c - lit*size*0.24) - size*(1.25*f.y - 0.43));
        }
    }
}
float a = smoothstep(0.5*px, -0.5*px, d);
return float4(lerp(Shade.rgb, Foam.rgb, smoothstep(0.5*px, -0.5*px, top)), a*0.94);
"""


def step(s, x, v, trail, boost, dt):
    """One frame of BP_DR_Ball.FxDust, for the preview. s: the state; x, v: place and velocity; trail(d): the path d cm back."""
    T = TUNE
    speed = math.hypot(*v)
    for i in (0, 1):
        s["bowv"][i] += dt * (T["FoamSpring"] * (v[i] / 700 - s["bow"][i]) - T["FoamDamp"] * s["bowv"][i])
        s["bow"][i] += dt * s["bowv"][i]
    go = min(max((speed - 60) / T["WakeFull"], 0), 1)
    want = go * (T["WakeRoll"] + T["WakeBoost"] * boost)
    ease = lambda a, b, k: a + (b - a) * min(dt * k, 1)
    s["len"] = ease(s["len"], want, T["WakeRise"] if want > s["len"] else T["WakeFall"])
    want = go * (1 + .5 * boost)
    s["wake"] = ease(s["wake"], want, T["WakeRise"] if want > s["wake"] else T["WakeFall"])
    s["plop"] = ease(s["plop"], 0, 4)
    s["mid"], s["end"] = trail(s["len"] * .5 + 1), trail(s["len"] + 2)


# ---- the editor half ------------------------------------------------------------------------------------------------------------------------
def material():
    """M_DR_BallFoam, made or made again. Compiled and saved."""
    import unreal as u
    E, M = u.EditorAssetLibrary, u.MaterialEditingLibrary
    path = FOLDER + "/" + MAT
    mat = u.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(MAT, FOLDER, u.Material, u.MaterialFactoryNew())
    for k, v in dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT, shading_model=u.MaterialShadingModel.MSM_UNLIT, two_sided=True,
                     translucency_pass=u.MaterialTranslucencyPass.MTP_AFTER_DOF).items():
        mat.set_editor_property(k, v)
    M.delete_all_material_expressions(mat)

    def node(cls, x, y, **attrs):
        e = M.create_material_expression(mat, getattr(u, "MaterialExpression" + cls), x, y)
        for k, v in attrs.items():
            e.set_editor_property(k, v)
        return e
    PS = u.MaterialPositionTransformSource
    centre = node("TransformPosition", -1100, 700, transform_source_type=PS.TRANSFORMPOSSOURCE_LOCAL, transform_type=PS.TRANSFORMPOSSOURCE_WORLD)
    assert M.connect_material_expressions(node("Constant3Vector", -1300, 700), "", centre, "")
    src = dict(At=node("WorldPosition", -1100, 850), Centre=centre, Time=node("Time", -1100, -150),
               Foam=node("VectorParameter", -1100, 1000, parameter_name="Foam", default_value=u.LinearColor(*FOAM, 1)),
               Shade=node("VectorParameter", -1100, 1220, parameter_name="Shade", default_value=u.LinearColor(*SHADE, 1)))
    for i, k in enumerate(DATA):
        src[k] = node("ScalarParameter", -1500, 110 * i, parameter_name=k, default_value=0.0, use_custom_primitive_data=True, primitive_data_index=i)
    ins = []
    for k in src:
        i = u.CustomInput()
        i.set_editor_property("input_name", k)
        ins.append(i)
    body = node("Custom", -600, 0, inputs=ins, code=CODE, output_type=u.CustomMaterialOutputType.CMOT_FLOAT4, description="Foam round a floating ball")
    for k, e in src.items():
        assert M.connect_material_expressions(e, "", body, k), k
    for rgb, pin in ((True, u.MaterialProperty.MP_EMISSIVE_COLOR), (False, u.MaterialProperty.MP_OPACITY)):
        c = node("ComponentMask", -300, 0 if rgb else 200, r=rgb, g=rgb, b=rgb, a=not rgb)
        assert M.connect_material_expressions(body, "", c, "") and M.connect_material_property(c, "", pin)
    M.recompile_material(mat)
    n = M.get_statistics(mat).num_pixel_shader_instructions
    assert n > 100, ("the foam shader did not compile", n)
    assert E.save_loaded_asset(mat, False)
    return n


def card():
    """SM_DR_FoamCard: the engine's 1 m plane, kept as our own asset."""
    import unreal as u
    E, path = u.EditorAssetLibrary, FOLDER + "/" + CARD
    if not E.does_asset_exist(path):
        assert E.duplicate_asset("/Engine/BasicShapes/Plane", path)
    mesh = u.load_asset(path)
    box = mesh.get_bounding_box()
    assert abs(box.max.x - box.min.x - 100) < .1 and abs(box.max.z - box.min.z) < .1, box
    mesh.set_material(0, u.load_asset(FOLDER + "/" + MAT))
    assert E.save_loaded_asset(mesh, False)
    return path


if __name__ == "__main__" and "unreal" not in sys.modules:
    sys.dont_write_bytecode = True
    sys.path.insert(0, ROOT + "/Saved/playtest25b/ducks/preview")
    import draw_foam
    getattr(draw_foam, sys.argv[1] if len(sys.argv) > 1 else "check")()
