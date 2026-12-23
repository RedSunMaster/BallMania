"""The see-through window: a round opening with a flat cartoon rim, drawn live in anything that hides this screen's own ball.

Shared and neutral: no game's name, theme or colours. Everything is in Effects/SeeThrough:
  MPC_SeeThrough     what the shader needs to know (the ball's place, how open, the look). One copy per running world, so
                     every screen has its own and nothing is networked
  MF_SeeThrough      the look, for any material
  M_Kit_SeeThrough   M_Kit_Master with MF_SeeThrough in it: reparent a copy of a kit instance to this
  BP_SeeThroughView  the driver. A map without one has no cost: the window stays shut
How a game opts in: docs/minigame-framework.md#see-through-window.

In the editor's Python with no PIE: exec this file, then `await see_through()`. Safe to run again: it updates in place.
"""
import unreal as u
from pathlib import Path
ST='/Game/BallMania/Effects/SeeThrough'
ST_MPC,ST_MF,ST_KIT,ST_BP=(ST+'/'+n for n in ('MPC_SeeThrough','MF_SeeThrough','M_Kit_SeeThrough','BP_SeeThroughView'))
# cm at the ball's distance. The driver holds the same defaults and pushes its own over these when play starts.
ST_SCALARS=dict(Open=0.,Radius=115.,RimWidth=9.,InkWidth=3.5,Lift=14.)
ST_VECTORS=dict(BallAt=(0,0,0,0),RimColour=(1,1,1,1),InkColour=(.032,.002,.046,1))

# P, B, O: this pixel, the ball and the object's own origin, all measured from the camera. d is cm outside the opening.
ST_LOOK='''
Hole = 1.0;
float D = max(length(B), 1.0);
float3 f = B/D;
float3 r = cross(float3(0,0,1), f);
r = dot(r,r) < 0.0004 ? float3(0,1,0) : normalize(r);
float3 up = cross(f, r);
float z = dot(P, f);
bool inside = Hollow > 0.5 && dot(P - O, P) > 0.0;     // the far half of a closed shape
float k = Open*Open*(3.0 - 2.0*Open);
k *= inside ? 1.0 : sqrt(saturate((D - z)/45.0));      // only what is nearer than the ball, closing smoothly where they meet
if (k < 0.02) return float4(0,0,0,0);
float3 q = P*(D/max(z, 1.0));                          // slid along the view to the flat plane through the ball
float2 p = float2(dot(q, r), dot(q, up) - Lift);
float d = length(p) - Radius*k;
if (d < 0.0) { Hole = 0.0; return float4(0,0,0,0); }
if (inside) return float4(0,0,0,0);
float ink = InkWidth*k, rim = RimWidth*k;
if (d > rim + 2.0*ink) return float4(0,0,0,0);
bool light = d > ink && d < ink + rim;
return float4(light ? Rim : Ink, 1.0);
'''

def _st_new(path,cls,factory):
    if u.EditorAssetLibrary.does_asset_exist(path): return u.load_asset(path)
    return u.AssetToolsHelpers.get_asset_tools().create_asset(path.split('/')[-1],ST,cls,factory)

def _st_set(o,**kw):
    for k,v in kw.items(): o.set_editor_property(k,v)
    return o

def st_collection():
    fresh=not u.EditorAssetLibrary.does_asset_exist(ST_MPC)
    c=_st_new(ST_MPC,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
    if fresh:
        c.set_editor_property('scalar_parameters',[_st_set(u.CollectionScalarParameter(),parameter_name=n,default_value=v) for n,v in ST_SCALARS.items()])
        c.set_editor_property('vector_parameters',[_st_set(u.CollectionVectorParameter(),parameter_name=n,default_value=u.LinearColor(*v)) for n,v in ST_VECTORS.items()])
        u.EditorAssetLibrary.save_loaded_asset(c,False)
    return c

def st_function():
    mel=u.MaterialEditingLibrary
    c=st_collection()
    fn=_st_new(ST_MF,u.MaterialFunction,u.MaterialFunctionFactoryNew())
    # Rebuilding the nodes would give the pins new ids and unplug every material that uses this, so only the code changes.
    # To change the pins, delete the function and M_Kit_SeeThrough first.
    codes=[c for c in (u.find_object(None,ST_MF+'.MF_SeeThrough:MaterialExpressionCustom_%d'%i) for i in range(20)) if c]
    if codes:
        for c in codes: c.set_editor_property('code',ST_LOOK)
        mel.update_material_function(fn)
        u.EditorAssetLibrary.save_loaded_asset(fn,False)
        return fn
    _st_set(fn,description='A round window over the local ball in anything nearer the camera. Use on a masked material.',expose_to_library=True)
    def ex(cls,x,y,**kw): return _st_set(mel.create_material_expression_in_function(fn,cls,x,y),**kw)
    def link(a,b,to='',out=''): assert mel.connect_material_expressions(a,out,b,to),(a.get_name(),out,b.get_name(),to)
    T=u.FunctionInputType
    base=ex(u.MaterialExpressionFunctionInput,-1400,-300,input_name='BaseColor',input_type=T.FUNCTION_INPUT_VECTOR3,sort_priority=0)
    glow=ex(u.MaterialExpressionFunctionInput,-1400,-150,input_name='Emissive',input_type=T.FUNCTION_INPUT_VECTOR3,sort_priority=1,use_preview_value_as_default=True)
    hollow=ex(u.MaterialExpressionFunctionInput,-1400,900,input_name='Hollow',input_type=T.FUNCTION_INPUT_SCALAR,sort_priority=2,use_preview_value_as_default=True,
              description='1 for a closed shape whose inside must never show, such as a ball. Needs its origin in the middle.')
    cam=ex(u.MaterialExpressionCameraPositionWS,-1400,300)
    def par(n,y): return ex(u.MaterialExpressionCollectionParameter,-1400,y,collection=c,parameter_name=n)
    feeds={}
    for i,(n,e) in enumerate((('P',ex(u.MaterialExpressionWorldPosition,-1400,100)),('B',par('BallAt',200)),('O',ex(u.MaterialExpressionObjectPositionWS,-1400,400)))):
        if n=='B':
            m=ex(u.MaterialExpressionComponentMask,-1200,200,r=True,g=True,b=True,a=False); link(e,m); e=m
        s=ex(u.MaterialExpressionSubtract,-1000,100+120*i); link(e,s,'A'); link(cam,s,'B'); feeds[n]=s
    for i,n in enumerate(ST_SCALARS): feeds[n]=par(n,500+70*i)
    for n,p,y in (('Rim','RimColour',1000),('Ink','InkColour',1080)):
        m=ex(u.MaterialExpressionComponentMask,-1200,y,r=True,g=True,b=True,a=False); link(par(p,y),m); feeds[n]=m
    feeds['Hollow']=hollow
    code=ex(u.MaterialExpressionCustom,-650,300,description='See-through window',code=ST_LOOK,output_type=u.CustomMaterialOutputType.CMOT_FLOAT4)
    code.set_editor_property('inputs',[_st_set(u.CustomInput(),input_name=n) for n in feeds])
    code.set_editor_property('additional_outputs',[_st_set(u.CustomOutput(),output_name='Hole',output_type=u.CustomMaterialOutputType.CMOT_FLOAT1)])
    for n,e in feeds.items(): link(e,code,n)
    rgb=ex(u.MaterialExpressionComponentMask,-350,250,r=True,g=True,b=True,a=False); link(code,rgb,'','return')
    on=ex(u.MaterialExpressionComponentMask,-350,350,r=False,g=False,b=False,a=True); link(code,on,'','return')
    black=ex(u.MaterialExpressionConstant3Vector,-350,-350)
    flat=ex(u.MaterialExpressionLinearInterpolate,-100,-300); link(base,flat,'A'); link(black,flat,'B'); link(on,flat,'Alpha')
    lit=ex(u.MaterialExpressionLinearInterpolate,-100,-100); link(glow,lit,'A'); link(rgb,lit,'B'); link(on,lit,'Alpha')
    # the object's shadow stays whole
    one=ex(u.MaterialExpressionConstant,-350,600,r=1.)
    whole=ex(u.MaterialExpressionShadowReplace,-100,450); link(code,whole,'Default','Hole'); link(one,whole,'Shadow')
    for i,(n,e) in enumerate((('BaseColor',flat),('Emissive',lit),('OpacityMask',whole))):
        link(e,ex(u.MaterialExpressionFunctionOutput,200,-300+250*i,output_name=n,sort_priority=i))
    mel.update_material_function(fn)
    u.EditorAssetLibrary.save_loaded_asset(fn,False)
    return fn

def st_wire(mat):
    """Put the window in a material: masked, base colour and glow through the function. Returns the function's node."""
    mel=u.MaterialEditingLibrary; P=u.MaterialProperty
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    call=mel.create_material_expression(mat,u.MaterialExpressionMaterialFunctionCall,-250,900)
    call.set_editor_property('material_function',u.load_asset(ST_MF))
    for prop,pin in ((P.MP_BASE_COLOR,'BaseColor'),(P.MP_EMISSIVE_COLOR,'Emissive')):
        old=mel.get_material_property_input_node(mat,prop)
        if old: assert mel.connect_material_expressions(old,mel.get_material_property_input_node_output_name(mat,prop),call,pin),pin
        assert mel.connect_material_property(call,pin,prop),pin
    assert mel.connect_material_property(call,'OpacityMask',P.MP_OPACITY_MASK)
    return call

def st_kit_material():
    mel=u.MaterialEditingLibrary
    if u.EditorAssetLibrary.does_asset_exist(ST_KIT):
        mel.recompile_material(u.load_asset(ST_KIT)); return u.load_asset(ST_KIT)
    mat=u.EditorAssetLibrary.duplicate_asset('/Game/BallMania/Art/Stylised/Kit/M_Kit_Master',ST_KIT)
    call=st_wire(mat)
    hollow=_st_set(mel.create_material_expression(mat,u.MaterialExpressionScalarParameter,-500,1050),parameter_name='WindowHollow',default_value=0.,group='6 See-through window')
    assert mel.connect_material_expressions(hollow,'',call,'Hollow')
    mel.recompile_material(mat)
    u.EditorAssetLibrary.save_loaded_asset(mat,False)
    return mat

def st_kit_copy(source,dest,hollow=False):
    """A see-through version of a kit material instance: the same settings on M_Kit_SeeThrough."""
    mel=u.MaterialEditingLibrary
    mi=u.load_asset(dest) if u.EditorAssetLibrary.does_asset_exist(dest) else u.EditorAssetLibrary.duplicate_asset(source,dest)
    mel.set_material_instance_parent(mi,u.load_asset(ST_KIT))
    if hollow: mel.set_material_instance_scalar_parameter_value(mi,'WindowHollow',1.)
    mel.update_material_instance(mi)
    u.EditorAssetLibrary.save_loaded_asset(mi,False)
    return mi

ST_VARS=[('Hidden','Boolean',None),('Eye','Vector Structure',None),('At','Vector Structure',None),('Subject','Actor Object Reference',None),
         ('Blockers','Array of PrimitiveComponent Object Reference',None),('NextLook','Float',None),('OpenNow','Float',None),('Pad','Float',None),
         ('Low','Vector Structure',None),('High','Vector Structure',None),('From','Vector Structure',None),('Along','Vector Structure',None),
         ('WindowRadius','Float',ST_SCALARS['Radius']),('RimWidth','Float',ST_SCALARS['RimWidth']),('InkWidth','Float',ST_SCALARS['InkWidth']),
         ('Lift','Float',ST_SCALARS['Lift']),('OpenSeconds','Float',.14),('RimColour','LinearColor Structure','(R=1.0,G=1.0,B=1.0,A=1.0)'),
         ('bShowWinner','Boolean','true'),('EnterAt','Float',None),('LeaveAt','Float',None),('Opening','BoxComponent Object Reference',None)]

async def st_driver():
    ns={'call_tool':call_tool}
    root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
    exec((root/'Tools/board_setup.py').read_text(encoding='utf-8-sig'),ns)
    bt='BlueprintToolsets.BlueprintToolset.'
    await ns['_create'](ST_BP,'/Script/Engine.Actor')
    ref=ns['_ref'](ST_BP)
    rows=await call_tool(bt+'ListVariables',blueprint=ref); rows=dict(rows).get('returnValue',rows)
    if isinstance(rows,dict): rows=rows['variables']
    have={r['name'].lower() for r in rows}
    for n,t,v in ST_VARS:
        if n.lower() in have: continue
        o={} if v is None else {'defaultValue':str(v)}
        if t.startswith('Array of '): t=t[9:]; o['containerType']='Array'
        await call_tool(bt+'AddVariable',blueprint=ref,variableName=n,typeName=t,options=o)
        if v is not None: await call_tool(bt+'SetVariableInstanceEditable',blueprint=ref,variableName=n,bInstanceEditable=True)
    for fn in ('Crosses','FindOpening'):
        if not u.find_object(None,ref['refPath']+':'+fn):
            await call_tool(bt+'AddFunctionGraph',blueprint=ref,graphName=fn,flags={'bIsPure':False})
    out=await call_tool('BlueprintToolsets.BlueprintDslToolset.Write',assetPath=ref['refPath'],dsl=st_dsl(root))
    if not isinstance(out,dict): raise RuntimeError(str(out)[:1800])
    await ns['_compile'](ST_BP)
    u.get_default_object(u.load_asset(ST_BP).generated_class()).set_editor_property('replicates',False)
    u.EditorAssetLibrary.save_loaded_asset(u.load_asset(ST_BP),False)
    return out.get('warnings')

def st_dsl(root):
    import re
    s=(root/'Tools/see_through.bp').read_text(encoding='utf-8')
    s=s.replace('`M.','`KismetMathLibrary.').replace('MPCPATH',ST_MPC+'.MPC_SeeThrough').replace('MGCORE','/Game/BallMania/Minigames/Core')
    return re.sub(r'@(\w+)',r'(`self.\1`)',s)

async def see_through():
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    st_function(); st_kit_material()
    return await st_driver()
