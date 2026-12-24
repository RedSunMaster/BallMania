"""Rebuild the menu in UE Python with MainMenu open, outside PIE.
exec(open('G:/Documents/Projects/BallMania/Tools/main_menu.py').read())
scene() replaces actors in the Miniature folder. Keep hand-placed extras outside it.
await pieces(); await scene(); await rail()
"""
exec(open('G:/Documents/Projects/BallMania/Tools/catalogue.py').read())
exec(open(root+'Tools/board_setup.py').read())
from math import radians,cos,sin
import random
folder='Maps/MainMenu/'
piece=folder+'BP_MenuPiece'
menu='UI/WBP_MainMenu'
pc='Core/Gamemodes/Menu/BP_Menu_PC'
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
V=u.Vector
R=u.Rotator

async def pieces():
    assert not level.is_in_play_in_editor()
    q=base+piece
    await _create(q,'/Script/Engine.Actor')
    VARIABLES[q]=[(k,'Integer',False,True,'0') for k in ['Space','MainColour','Trim','Design','Headwear']]
    await _variables(q)
    _components(q,[(k,u.StaticMeshComponent) for k in ['Ball','Hat']])
    await _compile(q)
    for k in ['Ball','Hat']:
        c=_template(q,k)
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        if k=='Ball': c.set_static_mesh(u.load_asset(base+'Characters/Common/Meshes/S_Character'))
    await write(piece,'''(event `self.ReceiveBeginPlay`
  (`/Game/BallMania/Customise/BFL_Look.ApplyLook` (`self.Ball`) (`self.Hat`) (`|GetArrayItem` (`/Game/BallMania/Customise/BP_LookCatalog.Colours` (`/Game/BallMania/Customise/BFL_Look.Catalog`)) (`self.MainColour`)) (`self.Trim`) (`self.Design`) (`self.Headwear`)))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  ; Each piece gets its own beat. Land on integer spaces and rest between hops.
  (bind beat (+ (* (`GameplayStatics.GetTimeSeconds`) 1.12) (* (`self.Space`) 0.07)))
  (bind whole (`KismetMathLibrary.FFloor` beat))
  (bind t (`KismetMathLibrary.FClamp` (* (- beat whole) 1.65) 0.0 1.0))
  (bind step (+ (+ whole (`self.Space`)) t))
  (bind angle (* step 12.0))
  (`self.K2_SetActorLocationAndRotation` self
    (`KismetMathLibrary.MakeVector` (* 930.0 (`KismetMathLibrary.DegCos` angle)) (* 930.0 (`KismetMathLibrary.DegSin` angle)) (+ 127.0 (* 268.0 (* t (- 1.0 t)))))
    (`KismetMathLibrary.MakeRotator` 0.0 0.0 (+ angle 90.0)) false false)
  (`SceneComponent.K2_SetRelativeRotation` (`self.Ball`) (`KismetMathLibrary.MakeRotator` 0.0 (* -164.0 step) 0.0) false false))''')
    save(_bp(q))
    begin=next(e for e in (await read(pc))['dsl'].split('\n\n') if e.startswith('(event `self.ReceiveBeginPlay`'))
    begin=begin.replace('(`KismetMathLibrary.MakeVector` 1500.0 0.0 2500.0)', '(`KismetMathLibrary.MakeVector` -4100.0 0.0 2920.0) (`KismetMathLibrary.MakeRotator` 0.0 -35.9 -7.0)')
    import re
    begin=re.sub(r'(SetFieldOfView` .*?\) )\d+\.\d+',r'\g<1>43.0',begin)
    VARIABLES[base+pc]=[('Discs','Array of Actor Object Reference',False,False,None)]
    await _variables(base+pc)
    await write(pc,begin+'''

(event `FaceDiscs`
  ; The +3 / -3 discs (tag MenuDisc) turn with the view so their numbers read upright. A numeral's up is the
  ; mesh's +X, so +X follows the camera's yaw (same rule as the board's FacePucks). A fixed radial yaw read
  ; upside down ("E+") on the near side of the orbit.
  (if (== (`KismetArrayLibrary.Array_Length` (`self.Discs`)) 0)
    (set `self.Discs` (`GameplayStatics.GetAllActorsWithTag` "MenuDisc")))
  (if (`KismetSystemLibrary.IsValid` (`self.PlayerCameraManager`))
    (for disc (`self.Discs`)
      (if (`KismetSystemLibrary.IsValid` disc)
        (`self.K2_SetActorRotation` disc (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`PlayerCameraManager.GetCameraRotation` (`self.PlayerCameraManager`)))) false)))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  ; Keep the horizon and island centred beside the menu while the view turns.
  (bind angle (* (`GameplayStatics.GetTimeSeconds`) 2.1))
  (`self.FaceDiscs`)
  (if (`KismetSystemLibrary.IsValid` (`self.Cam`))
    (bind (w h) (`self.GetViewportSize` self))
    (bind narrow (`KismetMathLibrary.FClamp` (* (- 1.76 (/ (* w 1.0) (`KismetMathLibrary.Max` h 1))) 2.3) 0.0 1.0))
    (`CameraComponent.SetFieldOfView` (`CameraActor.CameraComponent` (`self.Cam`)) (+ 43.0 (* narrow 17.0)))
    (`self.K2_SetActorLocationAndRotation` (`self.Cam`) (`KismetMathLibrary.MakeVector` (* (`KismetMathLibrary.DegCos` angle) -4100.0) (* (`KismetMathLibrary.DegSin` angle) -4100.0) 2920.0) (`KismetMathLibrary.MakeRotator` 0.0 -35.9 (- angle (+ 7.0 (* narrow 5.1)))) false false)))''')
    save(_bp(base+pc))

async def scene():
    assert not level.is_in_play_in_editor()
    assert u.EditorLevelLibrary.get_editor_world().get_name()=='MainMenu'
    assets={s.split('/')[-1].split('.')[0]:s for s in E.list_assets(base+'Art/Stylised')}
    def asset(name):
        return u.load_asset(assets[name])
    def spawn(cls,x,y,z,yaw=0):
        obj=actors.spawn_actor_from_class(cls,V(x,y,z),R(yaw=yaw))
        obj.set_folder_path('Miniature')
        return obj
    def put(name,x,y,z,w,d=None,h=None,yaw=0,mat=None):
        mesh=u.load_asset('/Engine/BasicShapes/'+name) if name in ['Cylinder','Cube','Sphere'] else asset('SM_'+name)
        bounds=mesh.get_bounds()
        e,o=bounds.box_extent,bounds.origin
        sx=w/(2*e.x)
        sy=d/(2*e.y) if d else sx
        sz=h/(2*e.z) if h else sx
        r=radians(yaw)
        obj=spawn(u.StaticMeshActor,x-o.x*sx*cos(r)+o.y*sy*sin(r),y-o.x*sx*sin(r)-o.y*sy*cos(r),z+(e.z-o.z)*sz,yaw)
        c=obj.static_mesh_component
        c.set_static_mesh(mesh)
        # The underside and distant clouds never shadow the playing surface.
        if z<0 or name.startswith('Cloud_'): c.set_cast_shadow(False)
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        obj.set_actor_scale3d(V(sx,sy,sz))
        if mat:
            for i in range(c.get_num_materials()): c.set_material(i,asset('MI_Kit_'+mat))
        return obj
    sky=sky_material()
    for item in actors.get_all_level_actors():
        if item.get_actor_label()=='SkySphere': item.static_mesh_component.set_material(0,sky)
        if isinstance(item,u.ExponentialHeightFog): item.component.set_fog_density(0.0001)
    old=[x for x in actors.get_all_level_actors() if str(x.get_folder_path())=='Miniature']
    actors.destroy_actors(old)
    rng=random.Random(123)
    put('Vista_Island_Float_A',0,0,-708,1910,1910,643)
    for i in range(20):
        r=radians(18*i)
        put('Stone_Boulder_L_A',794*cos(r),794*sin(r),-415+(i%4)*34,472,408,343-(i%4)*34,18*i,'MagmaStone')
    put('Cylinder',0,0,-96,2120,2120,95,mat='IslandGrass')
    put('Cylinder',0,0,-8,2030,2030,24,mat='BoardRim')
    put('Cylinder',0,0,15,1660,1660,10,mat='IslandGrass')
    for i in range(30):
        r=radians(12*i)
        disc=put('Board_Space_'+['Blue','Red','Green','Yellow','Blue','Green','Red','Yellow'][i%8],930*cos(r),930*sin(r),16,170,174,43,12*i)
        # BP_Menu_PC.FaceDiscs turns these to the orbiting camera's yaw each tick so "+3" never reads upside down.
        disc.root_component.set_mobility(u.ComponentMobility.MOVABLE)
        disc.tags=[u.Name('MenuDisc')]
    await asyncio.sleep(0)
    for i,main,trim,design,hat in [(1,0,14,7,8),(6,6,15,4,1),(11,4,14,3,2),(15,5,13,2,7),(19,6,14,5,6),(24,0,6,8,4)]:
        r=radians(12*i)
        obj=spawn(_cls(base+piece),930*cos(r),930*sin(r),127,12*i+90)
        prop(obj,Space=i,MainColour=main,Trim=trim,Design=design,Headwear=hat)
        obj.set_actor_scale3d(V(2.72,2.72,2.72))
    # Raised white acropolis, gold dome and approach.
    put('Olympus_CloudBankA',300,335,10,814,815,232)
    put('Cylinder',300,335,65,660,660,189,mat='OlympusMarbleDark')
    put('Cylinder',300,335,249,696,696,28,mat='OlympusMarble')
    put('Olympus_Temple',335,350,276,493,380,335,90)
    put('Olympus_Dome',369,350,566,284,284,158,mat='Gold')
    for i in range(10):
        put('Cube',-221+i*35,332,23,39,189,25*(i+1),mat='OlympusMarble')
    for y in (174,490):
        put('Olympus_Column',84,y,272,73,73,201)
        put('Olympus_Cypress',237,y+(-95 if y<300 else 95),245,85,81,209)
        put('Olympus_Brazier',-171,y,26,75,75,123)
    # Foundry vents, dark basalt rim and a causeway across the lava.
    put('Cylinder',294,-332,20,755,741,76,mat='MagmaBasalt')
    put('Cylinder',294,-332,92,738,738,13,mat='MagmaLava')
    for i in range(17):
        r=radians(21*i)
        height=rng.uniform(125,238)+max(0,cos(r))*282
        put('Magma_Rock_A',317+301*cos(r),-342+301*sin(r),20,134,145,height if cos(r)>-.38 else 101,i*21)
    put('Magma_Temple',303,-330,80,425,430,450,90)
    for y in (-531,-147):
        put('Magma_Brazier',76,y,106,90,90,180)
    for i in range(8):
        put('Cube',-448+i*73,-51-i*32,23,66,97,18+i*17, -23,'MagmaSandstone')
    await asyncio.sleep(0)
    put('Cylinder',-422,-334,24,618,516,9,mat='BeachCastle')
    put('Cylinder',-523,-394,32,408,314,5,mat='BeachFoam')
    put('Cylinder',-529,-397,36,381,283,4,mat='BeachShallow')
    for x,y,w in [(-267,-556,285),(-291,-665,195),(-490,399,274),(-372,539,208)]:
        put('Beach_Palm_A',x,y,26,w,w,w*1.22,rng.randrange(360))
        put('Stone_Pebbles_A',x-35,y,24,122,93,53)
    put('Beach_Umbrella',-528,-215,34,163,163,173,28)
    put('Beach_Starfish',-647,-260,34,51)
    put('Cylinder',-298,100,25,172,172,24,mat='Gold')
    put('Board_CookieJar',-298,100,48,156,156,183)
    for i in range(38):
        x,y=rng.uniform(-780,-129),rng.uniform(-737,737)
        if x*x+y*y<760**2 and y>0:
            put('GrassTuft',x,y,23,rng.uniform(31,67),yaw=i*19)
    for i in range(15):
        r=radians(24*i)
        dist=rng.uniform(1530,2630)
        put('Cloud_A' if i%2 else 'Cloud_B',dist*cos(r),dist*sin(r),rng.uniform(-1130,-490),rng.uniform(440,1000),yaw=i*41)
    for x in actors.get_all_level_actors():
        if isinstance(x,u.CameraActor):
            x.set_actor_location_and_rotation(V(-4100,0,2920),R(pitch=-35.9,yaw=-7),False,True)
            prop(x.camera_component,field_of_view=43)
    assert level.save_current_level()

def sky_material():
    name='M_MenuSky'
    lib=u.MaterialEditingLibrary
    if E.does_asset_exist(base+folder+name):
        m=u.load_asset(base+folder+name)
        lib.delete_all_material_expressions(m)
    else:
        m=u.AssetToolsHelpers.get_asset_tools().create_asset(name,(base+folder).rstrip('/'),u.Material,u.MaterialFactoryNew())
    prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True,is_sky=True)
    def node(cls,x,y=0,**props):
        n=lib.create_material_expression(m,cls,x,y)
        prop(n,**props)
        return n
    cam=node(u.MaterialExpressionCameraVectorWS,-1000)
    mask=node(u.MaterialExpressionComponentMask,-800,r=False,g=False,b=True,a=False)
    scale=node(u.MaterialExpressionMultiply,-650,const_b=2.55)
    bias=node(u.MaterialExpressionAdd,-500,const_b=-.94)
    alpha=node(u.MaterialExpressionSaturate,-350)
    mix=node(u.MaterialExpressionLinearInterpolate,-150)
    for s,t,pin in [(cam,mask,''),(mask,scale,'A'),(scale,bias,'A'),(bias,alpha,''),(alpha,mix,'Alpha')]:
        lib.connect_material_expressions(s,'',t,pin)
    for pin,y,col in [('A',-270,(.065,.265,.72)),('B',-150,(.43,.86,1.25))]:
        lib.connect_material_expressions(node(u.MaterialExpressionConstant3Vector,-500,y,constant=u.LinearColor(*col,1)),'',mix,pin)
    lib.connect_material_property(mix,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(m)
    E.save_loaded_asset(m)
    return m

rows=['HostButton','SoloButton','JoinButton','OptionsRow']
async def rail():
    assert not level.is_in_play_in_editor()
    b=_bp(base+menu)
    ws=await widgets(menu)
    async def box(k,cls,x,y,w,h,parent=None,anchor=(0,0),align=(0,0),z=0):
        if k not in ws: ws[k]=await _add(b,cls,k,parent or panel)
        o=ws[k]
        if not isinstance(o.slot,u.CanvasPanelSlot):
            await call_tool(WSUB+'MoveWidget',widgetBlueprint=b,widget=o,newParent=parent or panel)
        c=u.Vector2D(*anchor)
        prop(o.slot,layout_data=u.AnchorData(offsets=u.Margin(x,y,w,h),anchors=u.Anchors(c,c),alignment=u.Vector2D(*align)),auto_size=False,z_order=z)
        if cls in (u.Image,u.TextBlock): prop(o,visibility=u.SlateVisibility.HIT_TEST_INVISIBLE)
        return o
    panel=await box('Rail',u.CanvasPanel,56,0,576,1080,ws['Root'],(0,.5),(0,.5))
    async def label(k,s,x,y,w,h,size,col,out=0,center=False):
        o=await box(k,u.TextBlock,x,y,w,h,z=3)
        _text(o,s,size,col,out,'Center' if center else 'Left',WHITE)
        return o
    async def art(k,x,y,w,h,path=None,colour=WHITE,z=2):
        o=await box(k,u.Image,x,y,w,h,z=z)
        brush=u.SlateBrush()
        if path: prop(brush,resource_object=u.load_asset(base+path))
        else: prop(brush,draw_as=u.SlateBrushDrawType.ROUNDED_BOX)
        prop(o,brush=brush,color_and_opacity=colour)
        return o
    prop(ws['MainBox'],visibility=u.SlateVisibility.COLLAPSED)
    prop(await box('Paper',u.Image,0,225,568,732),brush=_sticker())
    for k,s,y,sz in [('BrandTop','BALL',30,122),('BrandBase','MANIA',165,103)]:
        o=await label(k,s,0,y,558,201,sz,PINK,12,True)
        _angle(o,-5)
        prop(o,shadow_offset=u.Vector2D(0,8),shadow_color_and_opacity=u.LinearColor(.05,.01,.12,.27))
    cls=u.load_class(None,BTN+'.WBP_Button_C')
    light=u.LinearColor(.80,.84,.95,1)
    for i,(k,title,icon) in enumerate(zip(rows,['HOST GAME','PLAY SOLO','JOIN GAME','SETTINGS'],['Modes/T_Mode_Showdown','Modes/T_Mode_Single','Modes/T_Mode_Race','Style/T_Sticker_Gear'])):
        y=368+i*109
        o=await box(k,cls,56,y,456,91,z=1)
        prop(o,Label=u.Text(''),Width=456.,Height=91.,Tilt=0.,Colour=light)
        await art('Disc'+k,69,y+11,69,69,colour=PAPER)
        await art('Icon'+k,74,y+16,59,59,'UI/'+icon,z=3)
        await label('Name'+k,title,159,y+17,333,62,33,INK)
    prop(await box('QuitButton',cls,191,814,186,73),Width=186.,Height=73.,Label=u.Text('QUIT'),FontSize=27.,Tilt=0.,Colour=slate)
    await art('HelpPill',26,984,400,68,colour=PAPER)
    await label('MoveText','MOVE',132,998,106,50,23,INK)
    await label('SelectText','SELECT',291,998,130,50,23,INK)
    for key,x,texture in [('ArrowUp',44,'Keyboard/T_Key_Up'),('ArrowDown',83,'Keyboard/T_Key_Down'),('AcceptKey',242,'Keyboard/T_Key_Enter'),('PadMove',70,'Xbox/T_Xbox_Dpad'),('PadAccept',242,'Xbox/T_Xbox_A_Color')]:
        o=await art(key,x,997,42,42,'UI/Prompts/'+texture)
        if key.startswith('Pad'): prop(o,visibility=u.SlateVisibility.COLLAPSED)
    # 21 Dec 2026: the fixed 42x42 spots squashed wide keys; the hint strip is now a row sized to each icon's aspect
    B.compile_blueprint(b)
    exec(open(u.Paths.project_dir()+'Tools/main_menu_hints.py').read(),globals())
    await hint_bar()
    panel=await box('Profile',u.CanvasPanel,-46,-40,354,105,ws['Root'],(1,1),(1,1))
    prop(panel,visibility=u.SlateVisibility.HIT_TEST_INVISIBLE)
    await art('ProfilePaper',0,0,354,105,colour=PAPER)
    # 22 Dec 2026: the portrait is BP_BallStudio's photo of the saved look (M_UI_BallPortrait, a 120 x 150 card scaled
    # to 86 x 108 so the ball matches the old 72 disc); the hat breaks out above the card. The old flat pattern disc with
    # a hat icon on top (PortraitHat) showed each hat on the customise tiles' grey dummy ball.
    o=await art('Portrait',8,-16,86,108,z=3)
    brush=u.SlateBrush()
    prop(brush,image_size=u.Vector2D(86,108))
    prop(o,brush=brush)
    if 'PortraitHat' in ws:
        await call_tool(WSUB+'RemoveWidget',widgetBlueprint=b,widget=ws.pop('PortraitHat'))
    await label('ProfileHeading','YOUR BALL',106,15,225,37,20,blue)
    await label('ProfileText','READY TO ROLL',106,46,241,49,24,INK)
    B.compile_blueprint(b)
    await behaviour(b)

async def behaviour(b):
    variable(b,'LitRow',B.get_basic_type_by_name('int'))
    B.compile_blueprint(b)
    events=(await read(menu))['dsl'].split('\n\n')
    show=next(e for e in events if e.startswith('(event `ShowPage`'))
    if 'self.Rail' not in show:
        await call_tool(WSUB+'ToggleWidgetAsVariable',widgetBlueprint=b,widget=(await widgets(menu))['Column'],bIsVariable=True)
        B.compile_blueprint(b)
        show=show.replace('  (`self.NavClear`)','''  (`self.SetVisibility` (`self.Rail`) "Collapsed")
  (`self.SetVisibility` (`self.Column`) "SelfHitTestInvisible")
  (`self.NavClear`)''').replace('(`self.SetVisibility` (`self.MainBox`) "SelfHitTestInvisible")','''(`self.SetVisibility` (`self.Column`) "Collapsed")
        (`self.SetVisibility` (`self.Rail`) "SelfHitTestInvisible")
        (set `self.LitRow` -2)''').replace('self.SoloButton','self.TempRow').replace('self.HostButton','self.SoloButton').replace('self.TempRow','self.HostButton').replace('self.SettingsButton','self.OptionsRow')
    construct=next(e for e in events if e.startswith('(event `self.Construct`'))
    # 22 Dec 2026: the card's ball is the shared studio portrait (TickPortrait), not a pattern disc with a hat icon
    if '(set `self.PortraitIdx` -1)' not in construct:
        construct=construct.rstrip()[:-1]+'''
  (bind gi (cast `/Game/BallMania/Minigames/Core/BP_BallMania_GI` (`GameplayStatics.GetGameInstance`)))
  (`/Game/BallMania/Minigames/Core/BP_BallMania_GI.EnsureSettings` gi)
  ; the YOUR BALL card shows BP_BallStudio's photograph of the saved look, as the lobby, briefing and results do (TickPortrait)
  (set `self.PortraitIdx` -1)
  (`self.SetVisibility` (`self.Portrait`) "Hidden"))'''
    for name,cls in [('StudioRef',u.load_class(None,'/Game/BallMania/Lobby/BP_BallStudio.BP_BallStudio_C'))]:
        variable(b,name,B.get_object_reference_type(cls))
    variable(b,'PortraitIdx',B.get_basic_type_by_name('int'))
    B.compile_blueprint(b)
    if '(fn `TickPortrait`' not in (await read(menu))['dsl']:
        await call_tool('BlueprintToolsets.BlueprintToolset.AddFunctionGraph',blueprint=b,graphName='TickPortrait')
    portrait='''(fn `TickPortrait`
  ; 22 December 2026: this card used to lay a hat icon (a customise tile: the hat on a grey dummy ball) over a flat
  ; pattern disc, so the hat came out tiny on a grey dome. It now uses the shared portrait studio; Make redraws the
  ; photo for its first frames until the hat's materials have loaded, and is cheap once it has
  (if (not (`KismetSystemLibrary.IsValid` (`self.StudioRef`)))
    (bind _found (`GameplayStatics.GetActorOfClass` "/Game/BallMania/Lobby/BP_BallStudio.BP_BallStudio_C"))
    (set `self.StudioRef` (cast `/Game/BallMania/Lobby/BP_BallStudio` _found :!pure true)))
  (if (not (`KismetSystemLibrary.IsValid` (`self.StudioRef`)))
    (bind _spawned (`|SpawnActorFromClass` "/Game/BallMania/Lobby/BP_BallStudio.BP_BallStudio_C" (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` 0.0 0.0 -30000.0)) "AlwaysSpawn" "MultiplyWithRoot" null null))
    (set `self.StudioRef` (cast `/Game/BallMania/Lobby/BP_BallStudio` _spawned :!pure true)))
  (bind _gi (cast `/Game/BallMania/Minigames/Core/BP_BallMania_GI` (`GameplayStatics.GetGameInstance`) :!pure true))
  (if (and (`KismetSystemLibrary.IsValid` (`self.StudioRef`)) (`KismetSystemLibrary.IsValid` _gi))
    (bind _save (`/Game/BallMania/Minigames/Core/BP_BallMania_GI.Settings` _gi))
    (if (`KismetSystemLibrary.IsValid` _save)
      ; the studio keeps one photo per ball colour; the saved main colour is one of the 12 ball colours
      (bind _idx (`KismetMathLibrary.Clamp` (`/Game/BallMania/Minigames/Core/BP_SettingsSave.LookColour` _save) 0 11))
      (`/Game/BallMania/Lobby/BP_BallStudio.Make` (`self.StudioRef`) _idx (`/Game/BallMania/Minigames/Core/BP_SettingsSave.LookSecondary` _save) (`/Game/BallMania/Minigames/Core/BP_SettingsSave.LookPattern` _save) (`/Game/BallMania/Minigames/Core/BP_SettingsSave.LookHat` _save) 0 0)
      (if (!= _idx (`self.PortraitIdx`))
        (`Image.SetBrushFromMaterial` (`self.Portrait`) (`|GetArrayItem` (`/Game/BallMania/Lobby/BP_BallStudio.Portraits` (`self.StudioRef`)) _idx))
        (`self.SetVisibility` (`self.Portrait`) "HitTestInvisible")
        (set `self.PortraitIdx` _idx)))))'''
    tick='''(event `self.OptionsRow.OnClicked`
  (`self.ShowPage` 1))

(event `self.Tick`
  (params (MyGeometry :type "Geometry Structure") (InDeltaTime :type "Float (single-precision)"))
  (if (`KismetSystemLibrary.IsValid` (subsystem `BallSessionSubsystem`))
    (`TextBlock.SetText` (`self.JoinStatus`) (`KismetTextLibrary.Conv_StringToText` (`BallSessionSubsystem.GetStatus` (subsystem `BallSessionSubsystem`)))))
  (`self.TickPortrait`)
  (`self.NavTick`)
  (if (`self.IsVisible` (`self.Rail`))

'''
    # the blue row is the selected one: WBP_MenuBase.NavTick sets FocusIdx from hover, keys and pad alike.
    # (Until 21 December 2026 this picked the hovered row and fell back to FocusIdx, which hover never
    # set, so the fill snapped back to HOST GAME whenever the mouse left the buttons.)
    tick+=f'''    (bind active (`KismetMathLibrary.Clamp` (`self.FocusIdx`) 0 4))
    (if (!= active (`self.LitRow`))
      (set `self.LitRow` active)
'''
    for i,k in enumerate(rows):
        tick+=f'''      (`{BTN}.SetColour` (`self.{k}`) (`KismetMathLibrary.SelectColor` (make `LinearColor` 0.027 0.2 1.0 1.0) (make `LinearColor` 0.8 0.84 0.95 1.0) (== active {i})))
      (`TextBlock.SetColorAndOpacity` (`self.Name{k}`) (make `SlateColor` (`KismetMathLibrary.SelectColor` (make `LinearColor` 1.0 1.0 1.0 1.0) (make `LinearColor` 0.023 0.01 0.05 1.0) (== active {i}))))
'''
    if '(fn `NavPad`' not in (await read(menu))['dsl']:
        B.add_function_override(b,'NavPad')
    pad='''(fn `NavPad`
  (params (bPad :type Boolean))
  (`parent.NavPad` bPad)
  (if bPad
'''
    for mode in [True,False]:
        if not mode: pad+='    (else\n'
        for key in ['ArrowUp','ArrowDown','AcceptKey','PadMove','PadAccept']:
            visibility='HitTestInvisible' if key.startswith('Pad')==mode else 'Collapsed'
            pad+=f'    (`self.SetVisibility` (`self.{key}`) "{visibility}")\n'
    await write(menu,'\n\n'.join([show,construct,tick+')))',pad+')))',portrait]))
    save(b)

