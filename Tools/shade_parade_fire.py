"""Shade Parade's burning ball: cel-shaded fire on the edge of a ball, and whatever it wears, out in the sun.

One camera-facing card per ball (M_SP_BallFire on BP_SP_Ball.FireCard) draws the flames, licks and sparks in a single
unlit translucent pass. The card stands through the ball's centre, so the ball itself hides the middle and its own
colours stay clear. The thin burning rim on the ball's and the hat's surface is part of their overlay
(M_SP_BallShade, shade_parade_shadow.make_shadow(ball=True)).

Nothing here knows any hat. A burning ball's hat is drawn into the custom stencil buffer with that ball's own number,
and every flame pixel searches that live outline for the nearest edge, each frame. The licks grow from moving noise
along the edge it finds. A new, changed, moving or leaning hat needs no baking and no numbers. Needs r.CustomDepth=3
(Config/DefaultEngine.ini).

    exec this file in the editor's Python with ShadeParade open and no PIE, then: build()

Custom primitive data (BP_SP_Ball.FireLook): 5 = fire 0..1, 6 = a seed so two balls never burn in step, 7 = above 0
while a hat shows, 8..10 = the hat's up axis for the ball, which rolls, 14 = the ball's stencil number, 15 and 16 = how
high and how wide the hat is, in ball radii, read from its mesh's own bounds, 17..19 = the wind the ball feels: against its
velocity, 1 at about rolling speed, on a spring, so flames trail, whip round on a bump and settle.
"""
FOLDER = '/Game/BallMania/Minigames/ShadeParade'
RADIUS = 25.0       # the ball
CARD = 4.2          # card size in ball radii
LIFT = 0.55         # card centre above the ball's centre, in radii

# Shared by the card and the overlays: a flat picture plane through the ball's centre, in ball radii, and what the
# stencil buffer holds at any point of it. PixelStencil and PixelCustomZ are wired in only so the buffers are bound.
OUTLINE = """
struct Outline {
    float4 c0, cx, cy;      // clip position of the plane's origin, and of a step along each axis
    float id;
    float2 flow;            // which way the flames stream, and how strongly: length 1 is a ball at rest
    void init(float3 fromCam, float3 ax, float3 ay, float number) {
        c0 = mul(float4(ResolvedView.TranslatedWorldCameraOrigin + fromCam, 1), ResolvedView.TranslatedWorldToClip);
        cx = mul(float4(ax, 0), ResolvedView.TranslatedWorldToClip);
        cy = mul(float4(ay, 0), ResolvedView.TranslatedWorldToClip);
        id = number;
    }
    // a direction by its angle from straight upstream, where the root of a flame is
    float2 dir(float a) {
        float2 f = flow/max(length(flow), 0.001);
        return sin(a)*float2(f.y, -f.x) - cos(a)*f;
    }
    float2 where(float2 p) {
        float4 c = c0 + cx*p.x + cy*p.y;
        return c.xy/c.w*float2(0.5, -0.5) + 0.5;
    }
    float look(float2 uv, int which) {
        return SceneTextureLookup(ViewportUVToSceneTextureUV(clamp(uv, 0.0005, 0.9995), which), which, false).r;
    }
    bool on(float2 p) {
        return abs(look(where(p), PPI_CustomStencil) - id) < 0.5;
    }
    // clear of the shape, and not just hidden there by another ball's hat in front of it
    bool clear(float2 p, float z) {
        float2 uv = where(p);
        float s = look(uv, PPI_CustomStencil);
        return abs(s - id) > 0.5 && (s < 0.5 || look(uv, PPI_CustomDepth) > z - 5.0);
    }
    // The nearest point of the shape to p, no further than most. Flames stream one way, so an edge upstream of p is
    // looked for a long way off and one downstream only close by.
    float nearest(float2 p, float most, float px, out float2 root) {
        float best = most, ang = 0.0;
        root = p;
        if (on(p)) return 0.0;
        [loop] for (int i = 0; i < 26; ++i) {
            float s = (i & 1 ? -1.0 : 1.0)*(i + 0.5)/26.0;          // straight upstream first, then out to both sides
            float a = 3.14159*(0.65*s + 0.35*s*s*s);
            float2 w = dir(a);
            float reach = min(best, 0.34 + 1.05*max(length(flow), 1.0)*pow(saturate(0.5 - 0.5*dot(w, flow)), 1.8));
            float t0 = 0.0, t = min(0.05, reach);
            [loop] for (int k = 0; k < 11; ++k) {
                if (on(p + w*t)) {
                    [unroll] for (int j = 0; j < 4; ++j) {
                        float m = 0.5*(t0 + t);
                        if (on(p + w*m)) t = m; else t0 = m;
                    }
                    if (t < best) { best = t; ang = a; }
                    break;
                }
                if (t >= reach) break;
                t0 = t;
                t = min(t + max(0.05, 0.17*t), reach);
            }
        }
        if (best >= most) return most;
        // the closest direction is between two of those: close in on it
        float turn = 0.09;
        [unroll] for (int n = 0; n < 5; ++n) {
            float r = best - max(0.35*best*turn, 0.3*px);
            [unroll] for (int side = -1; side <= 1; ++side) {
                float a2 = ang + side*turn;
                if (r > 0.0 && on(p + dir(a2)*r)) { best = r; ang = a2; break; }
            }
            turn *= 0.6;
        }
        // Along an edge many pixels are all but equally near, and the winner jumps about. The middle of the whole arc that
        // is nearly as near does not.
        float wide = best*1.1 + 2.0*px;
        float2 ends = 0.0;
        [unroll] for (int e = 0; e < 2; ++e) {
            float far = 0.6, step = 0.6;
            [unroll] for (int q = 0; q < 8; ++q) {
                float a3 = ang + (e == 0 ? -far : far);
                step *= 0.5;
                far += on(p + dir(a3)*wide) ? step : -step;
            }
            ends[e] = far;
        }
        ang += 0.5*(ends.y - ends.x);
        root = p + dir(ang)*best;
        return best;
    }
    // how much of a small disc round p the shape covers
    float cover(float2 p, float r) {
        float n = 0.0;
        [unroll] for (int i = 0; i < 16; ++i) {
            float a = i*2.39996;
            n += on(p + float2(sin(a), cos(a))*r*sqrt((i + 0.5)/16.0)) ? 1.0 : 0.0;
        }
        return n/16.0;
    }
};
"""


# The card's corners: room for the ball's own ring, and for the hat wherever it leans.
BOX = """
float2 lo = float2(-0.5*Card, Lift - 0.5*Card), hi = lo + Card;
bool hat = HatOn > 0.5;
float2 tip = 0;
if (hat) {
    tip = float2(dot(HatUp, r), dot(HatUp, up));
    float2 edge = tip*HatTop;
    lo = min(lo, edge - float2(HatWide + 0.6, 0.6));
    hi = max(hi, edge + float2(HatWide + 0.6, 1.5));
}
// the wind on the picture plane, stronger sideways, where it reads best. Flames always keep most of their climb: a
// player mostly sees their own ball roll away, and it should still burn high then
float2 wind = float2(dot(Wind, r), dot(Wind, up));
wind.x *= 1.7;
wind.y = clamp(wind.y, -0.2, 0.5);
lo += min(wind, 0.0)*0.9;
hi += max(wind, 0.0)*0.9;
float2 p = lerp(float2(lo.x, hi.y), float2(hi.x, lo.y), UV);
"""
# This view's upright frame round the ball.
FRAME = """
float3 f = Cam - Centre;
float dist = max(length(f), 1.0);
f /= dist;
float3 r = cross(float3(0,0,1), f);
r = dot(r,r) < 0.0004 ? float3(0,1,0) : normalize(r);
float3 up = cross(f, r);
// a sphere's outline is a little wider than its radius up close
float grow = dist / sqrt(max(dist*dist - Radius*Radius, 1.0));
"""
# Stand the card up facing this view's camera, upright on the screen whatever the ball does.
WPO = FRAME + BOX + """
return Centre + (r*p.x + up*p.y) * Radius * grow - Here;
"""

# p is in ball radii from the ball's centre, +y up the screen. d is the distance outside the edge of ball and hat.
FIRE = """
struct F {
    static float h1(float n) { return frac(sin(n*127.1 + 11.7)*43758.5453); }
    static float h2(float2 c) { return frac(sin(dot(c, float2(127.1, 311.7)) + 11.7)*43758.5453); }
};
""" + FRAME + BOX + """
float px = max(length(ddx(p)), length(ddy(p)));
float t = Time + Seed*17.0;
float away = length(p);
float d = away - 1.0;
float2 nrm = p/max(away, 0.0001), root = nrm;
float shut = 1.0;
float2 flow = float2(0, 1) + wind;
float pull = length(flow);
float2 stream = flow/max(pull, 0.001);
if (hat) {
    Outline o;
    o.init(Centre - Cam, r*Radius*grow, up*Radius*grow, StencilId);
    o.flow = flow;
    float soft = 0.25*Fire + 0.001;
    // only where the hat can be in reach, and nearer than the ball's own edge
    float2 mid = tip*(0.5*HatTop + 0.25);
    float most = min(d + soft, 1.6*max(pull, 1.0));
    float dh = 9.0;
    float2 at = p;
    if (d > -0.3 && length(p - mid) < length(float2(HatWide, 0.5*HatTop)) + 1.45*max(pull, 1.0)) dh = o.nearest(p, max(most, 0.05), px, at);
    if (dh <= 0.0) shut = 0.0;              // the hat itself, also where it is behind the card
    if (dh < most) {
        // ball and hat in one outline, the corner between them filled in
        float h = saturate(0.5 + 0.5*(d - dh)/soft);
        d = lerp(d, dh, h) - soft*h*(1.0 - h);
        root = lerp(root, at, h);
        nrm = lerp(nrm, (p - at)/max(dh, 0.0001), h);
        nrm /= max(length(nrm), 0.0001);
    }
    // the leader's crown over a hat: anything solid just behind the card and closer than the ground
    float3 w = Centre + (r*p.x + up*p.y)*Radius*grow;
    float drop = max(w.z - Centre.z + Radius, 0.0) / max(-normalize(w - Cam).z, 0.001);
    float gap = SceneZ - CardZ;
    if (dh < 0.15 && gap > 0.0 && gap < min(Radius*1.7, 0.6*drop)) shut = 0.0;
}
float dd = max(d, 0.0);
// licks bend downstream (up the screen on a ball at rest) as they leave the edge: look back down to where this pixel's lick is rooted
float2 lean = nrm*(1.0 + dd) - flow*0.85*dd;
float upness = saturate(dot(lean/max(length(lean), 0.0001), stream)*min(pull, 1.0)*0.5 + 0.5);
float stretch = clamp(pull, 0.8, 1.7);         // faster, longer
float2 along = float2(nrm.y, -nrm.x);
float2 key = root + nrm*0.35 - along*dot(along, flow)*0.85*dd;       // a little outside the edge, so licks fan out at a point
float height = 0.0;
[unroll] for (int layer = 0; layer < 2; ++layer) {
    float cell = layer == 0 ? 0.86 : 0.54;
    float2 s = key/cell + layer*7.3 + Seed*float2(31.0, 17.0);
    s += along*min(dd, 0.45)*0.55*sin(dd*7.0 - t*8.0 + dot(root, float2(2.3, 3.1)) + layer*2.0);
    float2 base = floor(s);
    [unroll] for (int j = 0; j < 9; ++j) {
        float2 c = base + float2(j % 3 - 1, j / 3 - 1);
        float id = F::h2(c + layer*37.0)*91.0;
        float life = t*(0.9 + 0.7*F::h1(id)) + F::h1(id + 5.3)*7.0;
        float k = floor(life), ph = life - k;
        float rnd = F::h1(id*3.1 + k*1.7), rnd2 = F::h1(id*5.7 + k*2.9);
        float env = pow(sin(3.14159*ph), 0.7);
        float tall = lerp(0.05, (layer == 0 ? 1.15 : 0.6)*stretch, pow(upness, 1.8)) * (0.38 + 0.62*pow(rnd, 1.3)) * env;
        float2 q = s - c - 0.5 - (float2(rnd2, F::h1(id*7.9 + k*4.3)) - 0.5)*0.5;
        float x = saturate(1.0 - abs(dot(q, along)) / (0.52 + 0.35*rnd2));
        tall *= 1.0 - smoothstep(0.35, 0.85, abs(dot(q, nrm)));     // a lick belongs to the edge that passes near it
        height = max(height, tall*pow(x, 2.2));
    }
}
float rimw = lerp(0.03, 0.07, smoothstep(-1.0, 0.6, dot(p, stream)));
height = (height + rimw) * Fire;
float v = height - d;
float alpha = smoothstep(-0.5*px, 0.5*px, v);
float heat = saturate(d / max(height, 0.001));
float3 col = heat < 0.3 ? Hot.rgb : (heat < 0.68 ? Mid.rgb : Deep.rgb);
[unroll] for (int i = 0; i < 6; ++i) {
    float life = t*(0.55 + 0.35*F::h1(i + 70.0)) + F::h1(i + 80.0)*5.0;
    float k = floor(life), ph = life - k;
    float ang = (F::h1(i*2.3 + k*1.3) - 0.5)*2.6;
    float2 sp = float2(sin(ang), cos(ang))*1.12;
    if (hat) sp = tip*HatTop + float2(sin(ang)*min(HatWide, 0.7), 0.15*cos(ang));
    sp += float2(0.12*sin(ph*9.0 + i*2.0), 1.15*ph) + wind*1.3*ph;
    float size = (0.045 + 0.04*F::h1(i + k*3.7)) * (1.0 - ph) * step(0.08, ph) * Fire;
    float2 q = abs(p - sp);
    float sa = smoothstep(-0.5*px, 0.5*px, size - (q.x + q.y*0.75));
    col = lerp(col, ph < 0.45 ? Hot.rgb : Mid.rgb, sa*(1.0 - alpha));
    alpha = max(alpha, sa*step(0.001, size));
}
return float4(col, alpha*shut);
"""
HOT, MID, DEEP = (1.0, .62, .06), (1.0, .22, .012), (.72, .045, .006)


def fire_material():
    import unreal as u
    E, lib = u.EditorAssetLibrary, u.MaterialEditingLibrary
    path = FOLDER + '/M_SP_BallFire'
    mat = u.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(
        'M_SP_BallFire', FOLDER, u.Material, u.MaterialFactoryNew())
    mat.modify()
    for k, v in dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT, shading_model=u.MaterialShadingModel.MSM_UNLIT,
                     two_sided=True, translucency_pass=u.MaterialTranslucencyPass.MTP_AFTER_DOF).items():
        mat.set_editor_property(k, v)
    lib.delete_all_material_expressions(mat)

    def node(cls, x, y, **attrs):
        e = lib.create_material_expression(mat, cls, x, y)
        for k, v in attrs.items():
            e.set_editor_property(k, v)
        return e
    uv = node(u.MaterialExpressionTextureCoordinate, -1100, -300)
    origin = node(u.MaterialExpressionConstant3Vector, -1300, 700)
    centre = node(u.MaterialExpressionTransformPosition, -1100, 700,
                  transform_source_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL,
                  transform_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    lib.connect_material_expressions(origin, '', centre, '')
    here = node(u.MaterialExpressionWorldPosition, -1100, 850,
                world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    cam = node(u.MaterialExpressionCameraPositionWS, -1100, 1000)
    size = {k: node(u.MaterialExpressionScalarParameter, -1100, 1150 + 110*i, parameter_name=k, default_value=v)
            for i, (k, v) in enumerate((('Card', CARD), ('Lift', LIFT), ('Radius', RADIUS)))}
    cpd = {k: node(u.MaterialExpressionScalarParameter, -1100, 0 + 110*i, parameter_name=k,
                   use_custom_primitive_data=True, primitive_data_index=n) for i, (k, n) in enumerate(
               (('Fire', 5), ('Seed', 6), ('HatOn', 7), ('StencilId', 14), ('HatTop', 15), ('HatWide', 16)))}
    cols = {k: node(u.MaterialExpressionVectorParameter, -1500, -300 + 220*i, parameter_name=k,
                    default_value=u.LinearColor(*c, 1)) for i, (k, c) in
            enumerate((('Hot', HOT), ('Mid', MID), ('Deep', DEEP)))}
    time = node(u.MaterialExpressionTime, -1100, 250)

    axis = node(u.MaterialExpressionConstant3Vector, -1700, 700, constant=u.LinearColor(0, 0, 1, 1))
    turned = node(u.MaterialExpressionTransform, -1500, 700,
                  transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
                  transform_type=u.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    hat_up = node(u.MaterialExpressionNormalize, -1300, 850)
    lib.connect_material_expressions(axis, '', turned, '')
    lib.connect_material_expressions(turned, '', hat_up, 'VectorInput')
    parts = [node(u.MaterialExpressionScalarParameter, -2100, 0 + 110*i, parameter_name='Wind' + 'XYZ'[i],
                  use_custom_primitive_data=True, primitive_data_index=17 + i) for i in range(3)]
    xy, wind = node(u.MaterialExpressionAppendVector, -1900, 0), node(u.MaterialExpressionAppendVector, -1750, 0)
    for a, b, pin in ((parts[0], xy, 'A'), (parts[1], xy, 'B'), (xy, wind, 'A'), (parts[2], wind, 'B')):
        lib.connect_material_expressions(a, '', b, pin)
    buffers = {k: node(u.MaterialExpressionSceneTexture, -1500, 300 + 100*i, scene_texture_id=v) for i, (k, v) in enumerate(
        (('PixelStencil', u.SceneTextureId.PPI_CUSTOM_STENCIL), ('PixelCustomZ', u.SceneTextureId.PPI_CUSTOM_DEPTH)))}
    scene_z, card_z = node(u.MaterialExpressionSceneDepth, -1500, 500), node(u.MaterialExpressionPixelDepth, -1500, 600)

    def custom(code, out, srcs, x, y, desc):
        ins = []
        for k in srcs:
            i = u.CustomInput()
            i.set_editor_property('input_name', k)
            ins.append(i)
        c = node(u.MaterialExpressionCustom, x, y, inputs=ins, code=code, output_type=out, description=desc)
        for k, e in srcs.items():
            if not lib.connect_material_expressions(e, '', c, k):
                raise RuntimeError(k)
        return c
    body = custom(OUTLINE + FIRE, u.CustomMaterialOutputType.CMOT_FLOAT4,
                  dict(UV=uv, Time=time, Centre=centre, Cam=cam, HatUp=hat_up, Wind=wind, SceneZ=scene_z, CardZ=card_z, **buffers, **size, **cpd, **cols), -600, 0, 'Fire ring')
    wpo = custom(WPO, u.CustomMaterialOutputType.CMOT_FLOAT3,
                 dict(UV=uv, Centre=centre, Here=here, Cam=cam, HatUp=hat_up, Wind=wind, **size, **{k: cpd[k] for k in ('HatOn', 'HatTop', 'HatWide')}), -600, 800, 'Face the camera, upright')
    for rgb, pin in ((True, u.MaterialProperty.MP_EMISSIVE_COLOR), (False, u.MaterialProperty.MP_OPACITY)):
        m = node(u.MaterialExpressionComponentMask, -300, 0 if rgb else 200, r=rgb, g=rgb, b=rgb, a=not rgb)
        lib.connect_material_expressions(body, '', m, '')
        if not lib.connect_material_property(m, '', pin):
            raise RuntimeError(pin)
    if not lib.connect_material_property(wpo, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET):
        raise RuntimeError('WPO')
    lib.recompile_material(mat)
    E.save_loaded_asset(mat, False)
    return mat


def components():
    """FireCard, on HatPivot so its transform is the hat's (and clears out the first version's flame meshes)."""
    import unreal as u
    bp = u.load_asset(FOLDER + '/BP_SP_Ball')
    sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
    lib = u.SubobjectDataBlueprintFunctionLibrary

    def names():
        d = {}
        for h in sub.k2_gather_subobject_data_for_blueprint(bp):
            o = lib.get_object(sub.k2_find_subobject_data_from_handle(h))
            if o:
                d[o.get_name().replace('_GEN_VARIABLE', '')] = h
        return d
    have = names()
    old = [have[n] for n in ('Flame0', 'Flame1', 'Flame2', 'Ember0', 'Ember1', 'FireRoot') if n in have]
    if old:
        sub.delete_subobjects(have['CollisionCylinder'], old, bp)
        have = names()
    if 'FireCard' in have and lib.get_object(sub.k2_find_subobject_data_from_handle(have['FireCard'])).static_mesh.get_name() == 'Plane':
        sub.delete_subobject(have['CollisionCylinder'], have['FireCard'], bp)     # the first card hung on the capsule
        have = names()
    if 'FireCard' not in have:
        h, fail = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=have['HatPivot'],
                                                               new_class=u.StaticMeshComponent, blueprint_context=bp))
        sub.rename_subobject(h, u.Text('FireCard'))
        have = names()
    o = lib.get_object(sub.k2_find_subobject_data_from_handle(have['FireCard']))
    path = FOLDER + '/SM_SP_FireCard'
    if not u.EditorAssetLibrary.does_asset_exist(path):
        u.EditorAssetLibrary.duplicate_asset('/Engine/BasicShapes/Plane', path)
    card = u.load_asset(path)
    # the shader places the card, so its bounds are stretched to hold ball, hat and flames whichever way they lean
    for k in ('positive_bounds_extension', 'negative_bounds_extension'):
        card.set_editor_property(k, u.Vector(50, 50, 100))
    u.EditorAssetLibrary.save_loaded_asset(card, False)
    o.set_static_mesh(card)
    o.set_material(0, u.load_asset(FOLDER + '/M_SP_BallFire'))
    o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    for k, v in dict(cast_shadow=False, visible=False, use_attach_parent_bound=False, receives_decals=False).items():
        o.set_editor_property(k, v)
    return sorted(names())


def build():
    fire_material()
    return components()
