"""The spotlight, drawn live on one flat 4 m card (BP_HP_Stage Spot0..10). Editor open, no PIE: python Tools/mp_test/run.py Tools/hey_presto_spot.py
Builds and saves Minigames/HeyPresto/M_HP_Spot. A preview sheet without the editor: Saved/playtest24/hey-presto/spot_hlsl.py.
Custom primitive data: 0 ring 0..1, 1 radius cm, 2 kind (0 flying, 1 open, 2 filling, 3 fought over, 4 taken), 3..5 the holder's colour, 6 my own ball is in it."""
SPOT = """
float2 q = (UV - 0.5)*400.0; float rad = length(q), e = max(fwidth(rad), 0.5);
// clear of the boards: no pool of light on the water or up the walls
float2 p = World.xy, ap = abs(p);
float front = ap.x <= 350.0 ? -650.0 : (ap.x <= 950.0 ? lerp(-650.0, -570.0, (ap.x - 350.0)/600.0) : -560.0);
float2 t = abs(float2(ap.x - 560.0, p.y - 90.0));
float hole = max(max(t.x, t.y), 0.7071*(t.x + t.y)) - 110.0;
float onBoards = smoothstep(0.0, 4.0, p.y - front)*smoothstep(0.0, 4.0, hole)*step(ap.x, 1000.0)*step(p.y, 650.0)*step(ap.x + p.y, 1262.0);
float turn = frac(atan2(-(p.x - Centre.x), p.y - Centre.y)/6.2832 + 1.0);         // clockwise from the top, as the house sees it
float fly = step(Kind, 0.5), open_ = step(0.5, Kind)*step(Kind, 1.5), fight = step(2.5, Kind)*step(Kind, 3.5), taken = step(3.5, Kind);
float3 warm = float3(1.0, 0.74, 0.24), pale = float3(1.45, 1.25, 0.80), hold = Tint*1.15 + 0.06;
float inside = smoothstep(e, -e, rad - Radius);
// the pool: soft while it flies, crisp when it stops
float pool = lerp(inside, smoothstep(Radius*1.12, Radius*0.55, rad), fly)*lerp(0.44, 0.62, fly);
float breathe = 0.5 + 0.5*sin(Time*5.0);
float3 col = lerp(warm*1.1, pale, fly*0.6); float a = pool;
// open: short dashes walk round just inside the rim, asking for a ball
float dash = open_*smoothstep(e, -e, abs(rad - Radius + 16.0) - 3.0)*step(0.45, frac(turn*14.0 + Time*0.45));
col = lerp(col, pale, dash); a = max(a, dash*0.95);
// the ring: a dark track with the holder's colour running round it
float band = (1.0 - fly)*smoothstep(e, -e, abs(rad - Radius + 1.0) - lerp(8.0, 11.0, taken));
float done = max(step(turn, Ring)*step(0.002, Ring), taken);
float3 track = float3(0.05, 0.03, 0.09), run_ = hold;
run_ = lerp(run_, pale, fight*step(0.5, frac(turn*20.0 - Time*2.2))*0.85);
float edge = smoothstep(e, -e, abs(abs(rad - Radius + 1.0) - lerp(8.0, 11.0, taken)) - 1.3)*(1.0 - fly);
float3 ringCol = lerp(track, run_, done);
col = lerp(col, ringCol, band); a = max(a, band*0.96);
col = lerp(col, float3(1.5, 1.4, 1.1), edge*max(Mine, taken)); a = max(a, edge*max(Mine, taken));
// taken: the whole pool turns the holder's colour, with a second ring inside, so it reads without the colour too
float inner = taken*smoothstep(e, -e, abs(rad - Radius*0.72) - 3.5);
col = lerp(col, lerp(hold, pale, 0.25 + 0.15*breathe), taken*(1.0 - band)*inside*0.8); a = max(a, taken*inside*0.62);
col = lerp(col, pale, inner); a = max(a, inner);
float glow = exp(-max(rad - Radius - 8.0, 0.0)/10.0)*0.30*(1.0 - inside)*smoothstep(199.0, 180.0, rad);
a = max(a, glow*(1.0 - fly));
return float4(col, saturate(a)*onBoards);
"""
ARGS = [('Time','float'),('UV','float2'),('World','float3'),('Centre','float3'),('Ring','float'),('Radius','float'),('Kind','float'),('Tint','float3'),('Mine','float')]
HP = '/Game/BallMania/Minigames/HeyPresto/'
assert not worlds(), 'stop PIE first'
M,OT,MP,PS=u.MaterialEditingLibrary,u.CustomMaterialOutputType,u.MaterialProperty,u.MaterialPositionTransformSource
mat=u.load_asset(HP+'M_HP_Spot'); assert mat and isinstance(mat,u.Material),'M_HP_Spot is missing or is not a material'
for k,v in dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True,translucency_pass=u.MaterialTranslucencyPass.MTP_AFTER_DOF).items(): mat.set_editor_property(k,v)
M.delete_all_material_expressions(mat)
def node(cls,x,y,**attrs):
    e=M.create_material_expression(mat,getattr(u,'MaterialExpression'+cls),x,y); assert e,cls
    for k,v in attrs.items(): e.set_editor_property(k,v)
    return e
def join(a,b,pin=''): assert M.connect_material_expressions(a,'',b,pin),('could not connect',b.get_name(),pin)
par={n:node('ScalarParameter',-1700,110*i,parameter_name=n,use_custom_primitive_data=True,primitive_data_index=i,default_value=v) for i,(n,v) in enumerate((('Ring',0.0),('Radius',120.0),('Kind',1.0),('TintR',.75),('TintG',.04),('TintB',.03),('Mine',0.0)))}
centre=node('TransformPosition',-1300,900,transform_source_type=PS.TRANSFORMPOSSOURCE_LOCAL,transform_type=PS.TRANSFORMPOSSOURCE_WORLD); join(node('Constant3Vector',-1500,900),centre)
rg,tint=node('AppendVector',-1000,500),node('AppendVector',-850,500); join(par['TintR'],rg,'A'); join(par['TintG'],rg,'B'); join(rg,tint,'A'); join(par['TintB'],tint,'B')
feeds=dict(Time=node('Time',-1500,-200),UV=node('TextureCoordinate',-1500,-300),World=node('WorldPosition',-1300,1100,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),Centre=centre,Ring=par['Ring'],Radius=par['Radius'],Kind=par['Kind'],Tint=tint,Mine=par['Mine'])
assert list(feeds)==[n for n,_ in ARGS],('the shader and this file name different inputs',list(feeds),ARGS)
ins=[]
for k in feeds: i=u.CustomInput(); i.set_editor_property('input_name',k); ins.append(i)
body=node('Custom',-500,0,inputs=ins,code=SPOT,output_type=OT.CMOT_FLOAT4,description='Spotlight')
for k,e in feeds.items(): join(e,body,k)
for rgb,pin in ((True,MP.MP_EMISSIVE_COLOR),(False,MP.MP_OPACITY)):
    m=node('ComponentMask',-250,0 if rgb else 200,r=rgb,g=rgb,b=rgb,a=not rgb); join(body,m); assert M.connect_material_property(m,'',pin),pin
M.recompile_material(mat); mat.modify(); stats=M.get_statistics(mat)          # raises with the shader's own words when it doesn't compile
assert stats.get_editor_property('num_pixel_shader_instructions')>0,'M_HP_Spot has no compiled shader: look at it in the material editor'
saved=u.EditorAssetLibrary.save_loaded_asset(mat,False); assert saved,'M_HP_Spot was not saved'
('pixel instructions',stats.get_editor_property('num_pixel_shader_instructions'))
