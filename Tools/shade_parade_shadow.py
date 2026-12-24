"""Generate Shade Parade's translucent canopy shadow in the open ShadeParade map.
Run make_shadow() for the ground, make_shadow(ball=True) for ball and hat overlays.
"""
import importlib
import sys
FOLDER = '/Game/BallMania/Minigames/ShadeParade'
# The authored mesh clips every fragment to the actual scoring polygon.
# CPD 0..4 = intense, fold pulse, outer radius, eye radius, canopy yaw in degrees.
SHADOW = """
float2 xy = Offset.xy;
float angle = atan2(xy.y, xy.x + 0.00001);
float sector = 0.1308996939;
float d = length(xy)*cos((frac(angle/sector)-0.5)*sector)/0.99785892324;
float edge = (Outer > 0.0 ? Outer : 450.0)-d;
float eye = (Eye > 0.0 ? Eye : 150.0)-d;
float panel = (angle-radians(FabricYaw))*1.273239545;
float hem = 4.0*frac(panel)*(1.0-frac(panel));
float cover = smoothstep(-0.1,1.2,edge-2.1*hem);
float central = smoothstep(-3.0,3.0,eye);
float rib = 1.0-smoothstep(0.0,6.0,abs(sin(panel*3.14159265))*d*0.25);
float canvas = smoothstep(-0.08,0.08,sin(panel*3.14159265));
float opacity = Density + 0.030*canvas + 0.043*rib + 0.045*smoothstep(0.0,240.0,edge)
    + 0.085*central + 0.040*(1.0-smoothstep(0.0,6.0,abs(eye)));
float3 ink = ShadeTint.rgb;
float glint = smoothstep(-1.0,1.0,eye)*(1.0-smoothstep(8.0,19.0,eye));
ink += Intense*Amber.rgb*(0.19*central + 0.81*glint);
ink += Pulse*Ember.rgb*(1.0-smoothstep(13.0,35.0,edge));
return float4(ink,cover*min(opacity,0.94));
"""


# Test the visible surface, so a ball can straddle a chord. Use the same support
# function as GS.InsidePaint. A second overlapping shadow never double-tints a ball.
BALL = """
float3 rigs[4] = {Loop0.xyz,Loop1.xyz,Loop2.xyz,Loop3.xyz};
float mask = 0.0;
[unroll] for(int i=0;i<4;++i) {
    float2 p = Surface.xy-rigs[i].xy;
    float r = rigs[i].z;
    if (r>0.0 && dot(p,p)<=r*r) {
        float a = atan2(p.y,p.x+0.00001);
        float projected = length(p)*cos((frac(a/0.1308996939)-0.5)*0.1308996939);
        mask = max(mask,step(projected,r*0.99785892324));
    }
}
float4 result = float4(0.014,0.016,0.052,Strength*mask);
// The burning rim of a ball in the sun (BP_SP_Ball.FireLook, shade_parade_fire.py): the flame card's hottest band
// carried on to the ball's own edge, uneven and moving, thin underneath. Custom primitive data 5 = fire, 6 = seed.
// With a hat on, ball and hat share one rim: the hat's own overlay draws it along the hat's live outline in the stencil
// buffer, and the ball's stops where the hat covers its edge. Only the ball is told the hat's up axis (data 8 to 10).
bool hat = HatOn > 0.5;
bool isHat = hat && dot(AxisUp,AxisUp) < 0.5;
float3 toCam = Cam-Centre;
float far = max(length(toCam),1.0);
float3 v = toCam/far;
float3 side = normalize(cross(float3(0,0,1),v)+float3(0,0.0001,0));
float3 rise = cross(v,side);
float3 eye = normalize(Surface-Cam);
float3 flat = Cam+eye*(far/max(dot(eye,-v),0.05))-Centre;
float2 p2 = float2(dot(flat,side),dot(flat,rise))/25.0;
if (Fire > 0.01) {
    float t = Time+Seed*17.0;
    Outline o;
    o.init(-toCam,side*25.0,rise*25.0,StencilId);
    if (isHat) {
        float wave = 0.5+0.25*sin(p2.x*5.0+p2.y*6.0+t*5.0)+0.25*sin(p2.y*11.0-p2.x*7.0+t*7.5);
        float width = lerp(0.015,0.02+0.04*wave,smoothstep(-1.0,0.7,p2.y))*Fire;   // thinner than the ball's: hats have thin parts
        // look just outside this pixel: off the hat and off the ball means the outline is that close
        float z = dot(Surface-Cam,ResolvedView.ViewForward);
        float rim = 0.0, hot = 0.0;
        [unroll] for (int i=0;i<12;++i) {
            float a = i*0.5235988;
            float2 w = float2(sin(a),cos(a))*width;
            [unroll] for (int k=1;k<=2;++k) {
                float2 near = p2+w*0.2*k, wide = p2+w*0.5*k;
                if (length(near) > 1.0 && o.clear(near,z)) hot = 1.0;
                if (length(wide) > 1.0 && o.clear(wide,z)) rim = 1.0;
            }
        }
        rim = max(rim,hot);
        result = lerp(result,float4(lerp(Mid.rgb,Hot.rgb,hot),1.0),rim);
    } else {
        float3 n = normalize(Surface-Centre);
        float facing = dot(n,normalize(Cam-Surface));
        float r = sqrt(saturate(1.0-facing*facing));
        float2 q = float2(dot(n,side),dot(n,rise));
        float a = atan2(q.x,q.y);
        float wave = 0.5+0.25*sin(abs(a)*6.0+t*5.0+q.x*3.0)+0.25*sin(abs(a)*11.0+t*7.5-q.x*4.0);
        float width = lerp(0.02,0.03+0.09*wave,smoothstep(-1.0,0.7,q.y))*Fire;
        float px = clamp(fwidth(r),0.0005,0.03);
        if (hat && r > 0.85) width *= 1.0-smoothstep(0.0,0.4,o.cover(p2,0.13));
        float rim = max(smoothstep(-0.5*px,0.5*px,r-(1.0-width)),step(1.0-0.6*width,r)*step(0.002,width));
        float hot = smoothstep(-0.5*px,0.5*px,r-(1.0-0.4*width));
        result = lerp(result,float4(lerp(Mid.rgb,Hot.rgb,hot),1.0),rim);
    }
}
return result;
"""


def make_shadow(ball=False):
    import unreal as u
    E, lib = u.EditorAssetLibrary, u.MaterialEditingLibrary
    def guard():
        world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
        if not world or world.get_path_name()!=FOLDER+'/ShadeParade.ShadeParade' or u.EditorLevelLibrary.get_pie_worlds(False):
            raise RuntimeError('Open ShadeParade and end PIE first')
    def asset(name, cls, factory):
        guard()
        path = FOLDER+'/'+name
        a = u.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,FOLDER,cls,factory())
        if not isinstance(a,cls): raise RuntimeError(path)
        a.modify()
        return a
    label = 'SP_BallShade' if ball else 'SP_CanopyShadow'
    mat = asset('M_'+label,u.Material,u.MaterialFactoryNew)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_AFTER_DOF)
    lib.delete_all_material_expressions(mat)
    def node(cls,x,y,**attrs):
        expr=lib.create_material_expression(mat,cls,x,y)
        for name,value in attrs.items(): expr.set_editor_property(name,value)
        return expr
    def wire(src,dst,pin):
        if not lib.connect_material_expressions(src,'',dst,pin):
            raise RuntimeError((src,dst,pin))
    if ball:
        # Each PIE world has a separate collection instance. The local pose, including
        # the fold cutoff, feeds the two meshes once per parasol, independent of seats.
        mpc=asset('MPC_SP_Shade',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew)
        names=['Loop'+str(i) for i in range(4)]
        if not mpc.get_vector_parameter_names():
            vectors=[]
            for name in names:
                v=u.CollectionVectorParameter()
                v.set_editor_property('parameter_name',name)
                v.set_editor_property('default_value',u.LinearColor(0,0,0,0))
                vectors.append(v)
            mpc.set_editor_property('vector_parameters',vectors)
        guard()
        if list(map(str,mpc.get_vector_parameter_names()))!=names or not E.save_loaded_asset(mpc,False):
            raise RuntimeError(mpc)
        sources={'Surface':node(u.MaterialExpressionWorldPosition,-950,-250)}
        for i,name in enumerate(names):
            sources[name]=node(u.MaterialExpressionCollectionParameter,-950,-60+170*i,collection=mpc,parameter_name=name)
        sources['Strength']=node(u.MaterialExpressionScalarParameter,-950,700,parameter_name='Strength',default_value=.45)
        for i,(k,n) in enumerate((('Fire',5),('Seed',6),('HatOn',7),('StencilId',14))):
            sources[k]=node(u.MaterialExpressionScalarParameter,-950,820+60*i,parameter_name=k,
                            use_custom_primitive_data=True,primitive_data_index=n)
        # the hat's up axis: only the ball is told it
        parts=[node(u.MaterialExpressionScalarParameter,-1700,1900+110*j,parameter_name='AxisUp'+'XYZ'[j],
                    use_custom_primitive_data=True,primitive_data_index=8+j) for j in range(3)]
        xy=node(u.MaterialExpressionAppendVector,-1450,1900); wire(parts[0],xy,'A'); wire(parts[1],xy,'B')
        sources['AxisUp']=node(u.MaterialExpressionAppendVector,-1250,1900); wire(xy,sources['AxisUp'],'A'); wire(parts[2],sources['AxisUp'],'B')
        # wired in only so the buffers are bound (shade_parade_fire.OUTLINE reads them)
        for i,(k,n) in enumerate((('PixelStencil',u.SceneTextureId.PPI_CUSTOM_STENCIL),('PixelCustomZ',u.SceneTextureId.PPI_CUSTOM_DEPTH))):
            sources[k]=node(u.MaterialExpressionSceneTexture,-950,2000+150*i,scene_texture_id=n)
        # same hot colours as shade_parade_fire.py
        for i,(k,c) in enumerate((('Hot',(1.0,.62,.06)),('Mid',(1.0,.22,.012)))):
            sources[k]=node(u.MaterialExpressionVectorParameter,-950,1060+220*i,parameter_name=k,default_value=u.LinearColor(*c,1))
        origin=node(u.MaterialExpressionConstant3Vector,-1250,1500)
        sources['Centre']=node(u.MaterialExpressionTransformPosition,-950,1500,
                               transform_source_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL,
                               transform_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
        wire(origin,sources['Centre'],'')
        # a moving hat part's origin is its pivot: BP_BallWear.TellCentre says how far off the ball's centre is
        off=[node(u.MaterialExpressionScalarParameter,-1700,2300+110*j,parameter_name='Off'+'XYZ'[j],
                  use_custom_primitive_data=True,primitive_data_index=11+j) for j in range(3)]
        oxy=node(u.MaterialExpressionAppendVector,-1450,2300); wire(off[0],oxy,'A'); wire(off[1],oxy,'B')
        oxyz=node(u.MaterialExpressionAppendVector,-1250,2300); wire(oxy,oxyz,'A'); wire(off[2],oxyz,'B')
        centre=node(u.MaterialExpressionAdd,-750,1500); wire(sources['Centre'],centre,'A'); wire(oxyz,centre,'B')
        sources['Centre']=centre
        sources['Cam']=node(u.MaterialExpressionCameraPositionWS,-950,1650)
        sources['Time']=node(u.MaterialExpressionTime,-950,1780)
    else:
        offset=node(u.MaterialExpressionSubtract,-950,-330)
        wire(node(u.MaterialExpressionWorldPosition,-1330,-420),offset,'A')
        wire(node(u.MaterialExpressionObjectPositionWS,-1330,-200),offset,'B')
        sources={'Offset':offset}
        for i,k in enumerate(('Intense','Pulse','Outer','Eye','FabricYaw')):
            sources[k]=node(u.MaterialExpressionScalarParameter,-950,-120+150*i,parameter_name=k,
                            use_custom_primitive_data=True,primitive_data_index=i)
        sources['Density']=node(u.MaterialExpressionScalarParameter,-950,640,parameter_name='Density',default_value=.747)
        for j,(k,c) in enumerate([('ShadeTint',(.012,.019,.048)),('Amber',(1.8,.67,.03)),('Ember',(1.28,.012,.006))]):
            sources[k]=node(u.MaterialExpressionVectorParameter,-950,800+j*220,parameter_name=k,default_value=u.LinearColor(*c,1))
    code=SHADOW
    if ball:
        folder=u.Paths.convert_relative_path_to_full(u.Paths.project_dir())+'Tools'
        if folder not in sys.path: sys.path.insert(0,folder)
        fire=importlib.import_module('shade_parade_fire')
        code=importlib.reload(fire).OUTLINE+BALL
    inputs=[]
    for k in sources:
        arg=u.CustomInput()
        arg.set_editor_property('input_name',k)
        inputs.append(arg)
    body=node(u.MaterialExpressionCustom,-570,0,inputs=inputs,code=code,
              output_type=u.CustomMaterialOutputType.CMOT_FLOAT4,description='Cast on player' if ball else 'Eight canvas panels')
    for k,v in sources.items(): wire(v,body,k)
    for rgb,pin in [(True,u.MaterialProperty.MP_EMISSIVE_COLOR),(False,u.MaterialProperty.MP_OPACITY)]:
        mask=node(u.MaterialExpressionComponentMask,-280,0 if rgb else 250,r=rgb,g=rgb,b=rgb,a=not rgb)
        wire(body,mask,'')
        if not lib.connect_material_property(mask,'',pin): raise RuntimeError(pin)
    lib.recompile_material(mat)
    guard()
    if not E.save_loaded_asset(mat,False): raise RuntimeError(mat)
    mi=asset('MI_'+label,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
    lib.set_material_instance_parent(mi,mat)
    lib.update_material_instance(mi)
    guard()
    if not E.save_loaded_asset(mi,False): raise RuntimeError(mi)
    return mi
