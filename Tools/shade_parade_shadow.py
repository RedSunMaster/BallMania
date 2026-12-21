"""Generate Shade Parade's translucent canopy shadow in the open ShadeParade map.
Run make_shadow() for the ground, make_shadow(ball=True) for ball and hat overlays.
"""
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
return float4(0.014,0.016,0.052,Strength*mask);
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
    inputs=[]
    for k in sources:
        arg=u.CustomInput()
        arg.set_editor_property('input_name',k)
        inputs.append(arg)
    body=node(u.MaterialExpressionCustom,-570,0,inputs=inputs,code=BALL if ball else SHADOW,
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
