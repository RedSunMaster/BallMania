"""UMG catalogue editor migration. Run with Unreal execute_python, outside PIE.
Use layout() once, then graphs() for graph updates. See docs/ui-concepts.
"""
import unreal as u,os
root='G:/Documents/Projects/BallMania/'
base='/Game/BallMania/'
async def read(path):
 b=u.load_asset(base+path)
 r=await call_tool('BlueprintToolsets.BlueprintDslToolset.Read',assetPath=b.get_path_name())
 return r
async def widgets(path):
 b=u.load_asset(base+path)
 info=await call_tool('UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgets',widgetBlueprint={'refPath':b.get_path_name()})
 return {w.get_name():w for x in info['widgets'] if (w:=u.find_object(None,x['widget']['refPath']))}

exec(open(root+'Tools/board_hud.py').read())
B=u.BlueprintEditorLibrary
E=u.EditorAssetLibrary
host='Lobby/WBP_HostMenu'
bp=u.load_asset(base+host)
core='Minigames/Core/'
GI=base+core+'BP_BallMania_GI'
DEF=base+core+'BP_MinigameDefinition'
BTN=base+'UI/Widgets/WBP_Button'
blue=u.LinearColor(.027,.20,1,1)
green=u.LinearColor(.009,.44,.15,1)
slate=u.LinearColor(.06,.07,.11,1)
def prop(w,**kw):
    for k,v in kw.items(): w.set_editor_property(k,v)
def variable(b,name,t):
    if not B.get_member_variable_type(b,name):
        assert B.add_member_variable(b,name,t)
def save(b):
    B.compile_blueprint(b)
    assert E.save_loaded_asset(b,False)
def setup():
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    d=u.load_asset(DEF)
    integer=B.get_basic_type_by_name('int')
    variable(d,'CatalogueGroup',integer)
    save(d)
    groups={'CookieCrumble':2,'HotCookie':2,'Sumo':2,'ZombieTag':2,'HighAndDry':2,'LightningRod':3,'ButtonIt':3,'PinsVsBalls':3}
    for key,group in groups.items():
        g=u.load_asset(base+'Minigames/Definitions/DA_MG_'+key)
        prop(g,CatalogueGroup=group)
        source=root+'docs/screenshots/2026-12-15/'+key+'_high.png'
        if not g.get_editor_property('Icon') and os.path.exists(source):
            task=u.AssetImportTask()
            prop(task,filename=source,destination_path=base+'UI/Previews',automated=True,save=True)
            u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            tex=u.load_asset(task.get_editor_property('imported_object_paths')[0])
            prop(tex,max_texture_size=512)
            E.save_loaded_asset(tex)
            prop(g,Icon=tex)
        E.save_loaded_asset(g)
    for name in ['PageIndex','FilterIndex','PreviewIndex']:
        variable(bp,name,integer)
    variable(bp,'CatalogueOpen',B.get_basic_type_by_name('bool'))
    variable(bp,'FilteredGames',B.get_member_variable_type(u.load_asset(GI),'All'))
    B.compile_blueprint(bp)

async def layout():
    ws=await widgets(host)
    async def add(cls,name,parent):
        if name not in ws: ws[name]=await _add(bp,cls,name,parent)
        return ws[name]
    button=u.load_class(None,BTN+'.WBP_Button_C')
    async def btn(name,label,width,height,colour,parent,size=23):
        w=await add(button,name,parent)
        prop(w,Label=u.Text(label),Width=float(width),Height=float(height),Colour=colour,FontSize=float(size))
        return w
    await call_tool(WSUB+'ToggleWidgetAsVariable',widgetBlueprint=bp,widget=ws['Panel'],bIsVariable=True)
    launch=await btn('BrowseGames','MINIGAMES',500,80,blue,ws['Col'],29)
    prop(launch.slot,padding=u.Margin(0,10,0,0))
    canvas=await add(u.CanvasPanel,'Catalogue',ws['Root'])
    prop(canvas,visibility=u.SlateVisibility.COLLAPSED)
    def place(w,x,y,a,b):
        if isinstance(w.get_parent(),u.ScaleBox): w=w.get_parent()
        c=u.Vector2D(0,0) if w.get_parent()==canvas else u.Vector2D(.5,.5)
        prop(w.slot,layout_data=u.AnchorData(offsets=u.Margin(x,y,a,b),anchors=u.Anchors(c,c),alignment=u.Vector2D(0,0)))
    place(canvas,-760,-412,1520,824)
    async def label(name,value,x,y,width,height,size,colour):
        w=await add(u.TextBlock,name,canvas)
        place(w,x,y,width,height)
        _text(w,value,size,colour,4 if name=='Heading' else 0,'Center',WHITE)
        return w
    for name,x,width in [('Shelf',0,1000),('Details',1010,510)]:
        panel=await add(u.Image,name,canvas)
        prop(panel,brush=_sticker(),visibility=u.SlateVisibility.HIT_TEST_INVISIBLE)
        place(panel,x,100,width,635)
    _angle(await label('Heading','MINIGAMES',0,4,340,78,46,PINK),-2)
    await label('PoolCount','ENABLED',1110,20,400,62,30,WHITE)
    # Three visible columns and one non-interactive column leaving the frame.
    viewport=await add(u.CanvasPanel,'ShelfViewport',canvas)
    place(viewport,31,137,942,472)
    prop(viewport,clipping=u.WidgetClipping.CLIP_TO_BOUNDS_ALWAYS)
    prop(viewport,visibility=u.SlateVisibility.VISIBLE)
    strip=await add(u.CanvasPanel,'GameStrip',viewport)
    place(strip,-471,-236,942,472)
    for i in range(8):
        x,y=-464+(i%3 if i<6 else 3)*314,-231+(i//3 if i<6 else i-6)*236
        tile=await add(u.CanvasPanel,'Tile'+str(i),strip)
        if tile.get_parent()!=strip:
            await call_tool(WSUB+'MoveWidget',widgetBlueprint=bp,widget=tile,newParent=strip,childIndex=-1)
        place(tile,x,y,300,226)
        pic=await add(u.Image,'Shot'+str(i),tile)
        place(pic,-145,-111,290,161)
        place(await btn('Pick'+str(i),'GAME',300,62,slate,tile,19),-150,51,300,62)
        check=await add(u.TextBlock,'Check'+str(i),tile)
        _text(check,'IN',20,WHITE,3,'Center',green)
        place(check,71,-105,75,46)
    # Rotate the Customise scroll mask so the outside edge is opaque.
    for side,x,angle in [('Left',-471,-90),('Right',419,90)]:
        fade=await add(u.Image,'Fade'+side,viewport)
        brush=u.SlateBrush()
        prop(brush,resource_object=u.load_asset(base+'UI/Style/T_UI_FadeV'))
        prop(fade,brush=brush,visibility=u.SlateVisibility.HIT_TEST_INVISIBLE,render_opacity=0.0)
        place(fade,x+26-236,-26,472,52)
        _angle(fade,angle)
    place(await add(u.Image,'Preview',canvas),1056,148,418,235)
    await label('GameName','GAME',1030,404,470,58,31,PINK)
    await label('Players','PLAYERS',1040,468,450,48,22,blue)
    desc=await label('Description','',1050,524,430,110,22,INK)
    prop(desc,wrap_text_at=420.0)
    await label('Selection','ENABLED',1040,637,450,55,25,green)
    await label('PageLabel','GAMES',320,634,360,50,24,INK)
    for name,title,x,y,w,col in [('FilterGames','ALL',390,9,300,blue),('PreviousPage','<',87,620,192,slate),('NextPage','>',720,620,192,slate),('EnableAll','ENABLE ALL',0,746,280,slate),('Finish','DONE',1230,746,280,green)]:
        place(await btn(name,title,w,72,col,canvas),x,y,w,72)
    await label('HelpLine','A   SELECT     B   BACK     LB / RB   FILTER     LT / RT   SCROLL',290,761,930,55,20,WHITE)
    await fit_art()
import re
def entries(dsl):
    return {s.split('`')[1]:s.strip() for s in re.split(r'\n(?=\()',dsl) if s.strip()}
async def write(path,dsl):
    return await call_tool('BlueprintToolsets.BlueprintDslToolset.Write',assetPath=u.load_asset(base+path).get_path_name(),dsl=dsl)

def catalogue_graph():
    # Short forms expand to fully qualified Blueprint calls.
    def cat(*xs):
        return xs[0] if len(xs)==1 else f'(`KismetStringLibrary.Concat_StrStr` {xs[0]} {cat(*xs[1:])})'
    def num(x): return f'(`KismetStringLibrary.Conv_IntToString` {x})'
    def label(w,x,button=False):
        call=BTN+'.SetLabel' if button else 'TextBlock.SetText'
        return f'(`{call}` @{w} (`KismetTextLibrary.Conv_StringToText` {x}))'
    def event(n,s): return f'(event `{n}`\n{s})\n'
    def click(n,s): return event('self.'+n+'.OnClicked',s)
    gi='(bind gi (cast `'+GI+'` (`GameplayStatics.GetGameInstance`)))'
    pool='(`KismetArrayLibrary.Array_Length` $All)'
    count='(`KismetArrayLibrary.Array_Length` @FilteredGames)'
    modulus=f'(`KismetMathLibrary.Max` 1 {count})'
    enabled='(not (`KismetArrayLibrary.Array_Contains` $Excluded game))'
    enabled=f'(or (and (== $LobbyMode 0) (== $Chosen game)) (and (!= $LobbyMode 0) {enabled}))'
    def item(idx):
        # On long lists, consecutive games form a column. Advance by two,
        # modulo the game count, so an odd final game never leaves a hole.
        offset=f'(+ (* (mod {idx} 3) 2) (/ {idx} 3))'
        if isinstance(idx,int) and idx>=6:
            offset=f'(`KismetMathLibrary.SelectInt` {idx-8} {idx} (> @ScrollDirection 0))'
        index=f'(mod (+ (+ @PageIndex {offset}) {modulus}) {modulus})'
        return f'(`|GetArrayItem` @FilteredGames (`KismetMathLibrary.SelectInt` {index} {idx} (> {count} 6)))'
    def valid(idx): return f'(> {count} 6)' if isinstance(idx,int) and idx>=6 else f'(< {idx} {count})'
    def vis(n,v): return f'(`self.SetVisibility` @{n} "{v}")'
    def pic(n,g):
        return f'''(if (`KismetSystemLibrary.IsValid` (`{DEF}.CatalogueArt` {g}))
        {vis(n,'HitTestInvisible')}
        (`Image.SetBrushFromTexture` @{n} (`{DEF}.CatalogueArt` {g}) true)
        (elif (`KismetSystemLibrary.IsValid` (`{DEF}.Icon` {g}))
          {vis(n,'HitTestInvisible')}
          (`Image.SetBrushFromTexture` @{n} (`{DEF}.Icon` {g}) true)
          (else {vis(n,'Hidden')})))'''
    out=click('BrowseGames','(`self.OpenShelf`)')+click('Finish','(`self.CloseShelf`)')
    out+=event('OpenShelf','''(set `self.CatalogueOpen` true)
    (set `self.FilterIndex` 0)
    (set `self.Slide` 0.0) (`self.AnimateShelf` 0.0)
    (set `self.PageIndex` 0)
    (`self.SetVisibility` @Panel "Collapsed")
    (`self.SetVisibility` @Catalogue "SelfHitTestInvisible")
    (`self.DrawShelf`)''')
    out+=event('CloseShelf','''(set `self.GridLoop` false) (set `self.GridCount` 0) (set `self.GridCommand` 0) (set `self.CatalogueOpen` false)
    (`self.SetVisibility` @Catalogue "Collapsed")
    (`self.SetVisibility` @Panel "SelfHitTestInvisible")
    (`self.Changed`)''')
    out+=event('ShowPreview',f'''(params (SlotIndex :type Integer))
    {gi}
    (set `self.PreviewIndex` SlotIndex)
    (if {valid('SlotIndex')}
      (bind game {item('SlotIndex')})
      {pic('Preview','game')}
      {label('GameName','%DisplayName')}
      {label('Players',cat(num('%MinPlayers'),'" - "',num('%MaxPlayers'),'" PLAYERS"'))}
      {label('Description','%HowToPlay')}
      {label('Selection','(`KismetMathLibrary.SelectString` (`KismetMathLibrary.SelectString` "SELECTED" "ENABLED" (== $LobbyMode 0)) (`KismetMathLibrary.SelectString` "NOT SELECTED" "DISABLED" (== $LobbyMode 0)) '+enabled+')')}
      (`TextBlock.SetColorAndOpacity` @Selection (make `SlateColor` (`KismetMathLibrary.SelectColor` (make `LinearColor` 0.009 0.44 0.15 1.0) (make `LinearColor` 0.11 0.12 0.18 1.0) {enabled})))
      (else {vis('Preview','Hidden')}
      {label('GameName','"NO GAMES"')}
      {label('Players','""')} {label('Description','"Try another filter"')} {label('Selection','""')}))''')
    out+=event('PickGame',f'''(params (SlotIndex :type Integer))
    {gi}
    (bind game {item('SlotIndex')})
    (if (== $LobbyMode 0)
      (set `{GI}.Chosen` gi game)
      (elif {enabled}
      (if (< (+ (`KismetArrayLibrary.Array_Length` $Excluded) 1) {pool})
        (`KismetArrayLibrary.Array_Add` $Excluded game))
      (else (`KismetArrayLibrary.Array_RemoveItem` $Excluded game))))
    (`self.DrawShelf`)
    (`self.NavFocus` SlotIndex)
    (`self.ShowPreview` SlotIndex)''')
    out+=click('EnableAll',gi+' (`KismetArrayLibrary.Array_Clear` $Excluded) (`self.DrawShelf`)')
    out+=event('CycleGroup','''(params (Step :type Integer))
    (set `self.FilterIndex` (mod (+ (+ @FilterIndex 4) Step) 4))
    (set `self.Slide` 0.0) (`self.AnimateShelf` 0.0)
    (set `self.PageIndex` 0)
    (`self.DrawShelf`)''')
    out+=event('CyclePage',f'''(params (Step :type Integer))
    (if (> {count} 6)
      (set `self.ScrollFocus` (`KismetMathLibrary.Clamp` @PreviewIndex 0 5))
      (set `self.ScrollDirection` Step)
      (set `self.PageIndex` (mod (+ (+ @PageIndex {modulus}) (* Step 2)) {modulus}))
      (set `self.Slide` (`KismetMathLibrary.SelectFloat` 314.0 -314.0 (> Step 0)))
      (`self.DrawShelf`)
      (`self.NavFocus` @ScrollFocus)
      (`self.ShowPreview` @ScrollFocus)
      (`self.AnimateShelf` 0.0))''')
    out+=event('AnimateShelf','''(params (Delta :type "Float (single-precision)"))
    (set `self.Slide` (`KismetMathLibrary.FInterpTo` @Slide 0.0 Delta 15.0))
    (if (< (`KismetMathLibrary.Abs` @Slide) 0.75)
      (set `self.Slide` 0.0))
    (bind fade (`KismetMathLibrary.FClamp` (/ (`KismetMathLibrary.Abs` @Slide) 55.0) 0.0 1.0))
    (`self.SetRenderOpacity` @FadeLeft fade)
    (`self.SetRenderOpacity` @FadeRight fade)
    (`self.SetRenderTranslation` @GameStrip (`KismetMathLibrary.MakeVector2D` @Slide 0.0))''')
    for name,call in [('PreviousPage','CyclePage` -1'),('NextPage','CyclePage` 1'),('FilterGames','CycleGroup` 1')]:
        out+=click(name,'(`self.'+call+')')
    draw=f'''{gi}
    (`KismetArrayLibrary.Array_Clear` @FilteredGames)
    (for game $All
      (if (or (== @FilterIndex 0) (== %CatalogueGroup @FilterIndex))
        (`KismetArrayLibrary.Array_Add` @FilteredGames game)))
    (set `self.PageIndex` (mod @PageIndex {modulus}))
    {label('PoolCount',cat(num(f'(- {pool} (`KismetArrayLibrary.Array_Length` $Excluded))'),'" / "',num(pool),'" ENABLED"'))}
    {label('PageLabel',cat(num(count),'(`KismetMathLibrary.SelectString` " GAME" " GAMES" (== '+count+' 1))'))}
    (if (> {count} 6)
      {vis('PreviousPage','SelfHitTestInvisible')} {vis('NextPage','SelfHitTestInvisible')}
      (else {vis('PreviousPage','Collapsed')} {vis('NextPage','Collapsed')}))
    {label('FilterGames','(`|GetArrayItem` (`|MakeArray` "ALL" "RACE" "SURVIVAL" "SCORE") @FilterIndex)',True)}
    (`self.NavClear`)
    '''
    for i in range(8):
        if i<6: out+=click(f'Pick{i}',f'(`self.PickGame` {i})')
        draw+=f'''(if {valid(i)}
          (bind g{i} {item(i)})
          {vis('Tile'+str(i),'SelfHitTestInvisible')}
          {pic('Shot'+str(i),'g'+str(i))}
          {label('Pick'+str(i),f'(`{DEF}.DisplayName` g{i})',True)}
          (if (not {enabled.replace(" game"," g"+str(i))})
            {vis('Check'+str(i),'Hidden')}
            (`self.SetRenderOpacity` @Tile{i} 0.82)
            (else {vis('Check'+str(i),'HitTestInvisible')} (`self.SetRenderOpacity` @Tile{i} 1.0)))
          {f'(`self.NavAdd` @Pick{i})' if i<6 else vis('Tile'+str(i),'HitTestInvisible')}
          {'' if i<6 else f'(`self.SetRenderTranslation` @Tile{i} (`KismetMathLibrary.MakeVector2D` (`KismetMathLibrary.SelectFloat` -1256.0 0.0 (> @ScrollDirection 0)) 0.0))'}
          (else {vis('Tile'+str(i),'Collapsed')}))\n'''
    draw+=f'''(if (== $LobbyMode 0)
        {label("PoolCount",'"CHOOSE ONE"')}
        {vis("EnableAll","Collapsed")}
        (else {vis("EnableAll","SelfHitTestInvisible")}))'''
    draw+=f'(set `self.GridLoop` (> {count} 6)) (set `self.GridCount` (`KismetMathLibrary.Min` 6 {count}))'
    draw+=f'(if (> {count} 6) (`self.NavAdd` @PreviousPage) (`self.NavAdd` @NextPage))'
    draw+='(`self.NavAdd` @FilterGames) (`self.NavAdd` @Finish)'
    draw+='(if (!= $LobbyMode 0) (`self.NavAdd` @EnableAll))'
    out+=event('DrawShelf',draw+'(`self.NavDone` 0) (`self.ShowPreview` 0)')
    out=re.sub(r'@(\w+)',r'(`self.\1`)',out)
    out=re.sub(r'\$(\w+)',r'(`'+GI+r'.\1` gi)',out)
    return re.sub(r'%(\w+)',r'(`'+DEF+r'.\1` game)',out)

async def graphs():
    if 'Setup' in await widgets(host):
        # The split host owns lifecycle, input, help and the return focus.
        events=entries(catalogue_graph())
        for key in ('OpenShelf','CloseShelf'):
            events[key]=events[key].replace('self.Panel','self.Setup')
        events['CloseShelf']=events['CloseShelf'][:-1]+' (`self.NavFocus` 17))'
        await write(host,'\n\n'.join(events.values()))
        B.compile_blueprint(bp)
        return
    for v in ('ScrollDirection','ScrollFocus'):
        variable(bp,v,B.get_basic_type_by_name('int'))
    variable(bp,'Slide',B.get_basic_type_by_name('float'))
    await call_tool('BlueprintToolsets.BlueprintToolset.AddFunctionGraph',blueprint=bp,graphName='OnMouseWheel')
    variable(bp,'HelpIsPad',B.get_basic_type_by_name('bool'))
    prop((await widgets(host))['HelpLine'],text=u.Text('ENTER   SELECT     ESC   BACK     Q / E   FILTER     PGUP / PGDN   SCROLL'),font=_font(18,2,INK))
    B.compile_blueprint(bp)
    existing=entries((await read(host))['dsl'])
    patch=[catalogue_graph(),'''(fn `OnMouseWheel`
      (params (MyGeometry :type "Geometry Structure") (MouseEvent :type "PointerEvent Structure (by ref)"))
      (returns (ReturnValue :type "EventReply Structure"))
      (if (and (`self.CatalogueOpen`) (`self.GridLoop`))
        (set `self.GridCommand` (`KismetMathLibrary.SelectInt` -2 2 (> (`KismetInputLibrary.PointerEvent_GetWheelDelta` MouseEvent) 0.0)))
        (return (`WidgetBlueprintLibrary.Handled`)))
      (return (`WidgetBlueprintLibrary.Unhandled`)))''']
    game=existing['self.GameButton.OnClicked']
    if 'self.OpenShelf' not in game:
        patch.append(game.split('(elif (> _returnvalue')[0]+'(else (`self.OpenShelf`)))\n (if (not (`self.CatalogueOpen`)) (`self.Changed`)))')
    refresh=existing['Refresh']
    if 'self.GameList' in refresh and 'self.BrowseGames' not in refresh:
        lines=refresh.splitlines()
        refresh='\n'.join(lines[:11]+['  (`self.SetVisibility` (`self.GameList`) "Collapsed")','  (`self.SetVisibility` (`self.ListTitle`) "Collapsed")']+lines[19:35]+['  (`self.NavAdd` (`self.BrowseGames`))']+lines[39:])
        patch.append(refresh)
    if 'self.BrowseGames' in refresh and '`self.SetVisibility` (`self.BrowseGames`)' not in refresh:
        old='  (`self.NavAdd` (`self.BrowseGames`))\n  (`self.NavAdd` (`self.CloseButton`))'
        assert old in refresh
        patch=[x for x in patch if not x.startswith('(event `Refresh`')]
        patch.append(refresh.replace(old,'''  (`self.NavAdd` (`self.CloseButton`))
  (if (== _lobbymode 0)
    (`self.SetVisibility` (`self.BrowseGames`) "Collapsed")
    (else
      (`self.SetVisibility` (`self.BrowseGames`) "SelfHitTestInvisible")
      (`self.NavAdd` (`self.BrowseGames`))))'''))
    patch.append("""(event `self.Construct`
      (set `self.GridLoop` false) (set `self.GridCount` 0) (set `self.GridCommand` 0) (set `self.CatalogueOpen` false)
      (`self.SetVisibility` (`self.Catalogue`) "Collapsed")
      (`self.SetVisibility` (`self.Panel`) "SelfHitTestInvisible")
      (`self.Refresh`) (`self.SetKeyboardFocus` (`self.ModeButton`)))
    (event `self.Tick`
      (params (MyGeometry :type "Geometry Structure") (InDeltaTime :type "Float (single-precision)"))
      (`self.NavTick`)
      (if (`self.CatalogueOpen`)
        (if (!= (`self.Slide`) 0.0) (`self.AnimateShelf` InDeltaTime))
        (bind ownerpc (cast `/Game/BallMania/Core/Engine/BP_PlayerController_Base` (`self.GetOwningPlayer` self)))
        (if (`KismetSystemLibrary.IsValid` ownerpc)
          (bind pad (`/Game/BallMania/Core/Engine/BP_PlayerController_Base.bUsingGamepad` ownerpc))
          (if (!= pad (`self.HelpIsPad`))
            (set `self.HelpIsPad` pad)
            (`TextBlock.SetText` (`self.HelpLine`) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` "A   SELECT     B   BACK     LB / RB   FILTER     LT / RT   SCROLL" "ENTER   SELECT     ESC   BACK     Q / E   FILTER     PGUP / PGDN   SCROLL" pad)))))
        (if (!= (`self.GridCommand`) 0)
          (if (== (`KismetMathLibrary.Abs_Int` (`self.GridCommand`)) 2)
            (`self.CyclePage` (/ (`self.GridCommand`) 2))
            (else (`self.CycleGroup` (`self.GridCommand`))))
          (set `self.GridCommand` 0))
        (if (and (!= (`self.FocusIdx`) (`self.PreviewIndex`)) (< (`self.FocusIdx`) (`self.GridCount`)))
          (`self.ShowPreview` (`self.FocusIdx`)))))
    (fn `NavBack`
      (if (`self.CatalogueOpen`)
        (`self.CloseShelf`)
        (else
          (bind pc (cast `/Game/BallMania/Lobby/BP_Lobby_PC` (`self.GetOwningPlayer` self)))
          (`/Game/BallMania/Lobby/BP_Lobby_PC.ToggleHostMenu` pc))))""")
    menu=u.load_asset(base+'UI/WBP_MenuBase')
    variable(menu,'GridLoop',B.get_basic_type_by_name('bool'))
    for v in ('GridCount','GridCommand'):
        variable(menu,v,B.get_basic_type_by_name('int'))
    B.compile_blueprint(menu)
    keys=entries((await read('UI/WBP_MenuBase'))['dsl'])['OnPreviewKeyDown']
    if 'GridCommand' not in keys:
        special=''
        for pad,key,action in [('LeftShoulder','Q','CycleGroup` -1'),('RightShoulder','E','CycleGroup` 1'),('LeftTrigger','PageUp','CyclePage` -1'),('RightTrigger','PageDown','CyclePage` 1')]:
            special+=f'''(if (`self.IsAny` _returnvalue (struct :`KeyName` Gamepad_{pad}) (struct :`KeyName` {key}) (struct :`KeyName` Gamepad_{pad}) (struct :`KeyName` {key}))
                (set `self.GridCommand` {(-1 if '-' in action else 1)*(2 if 'Page' in action else 1)})
                (return (`WidgetBlueprintLibrary.Handled`)))\n'''
        keys=keys.replace('(bind _match ',f'(if (> (`self.GridCount`) 0) {special})\n  (bind _match ',1)
        for delta in [-1,1]:
            src=f'(`self.NavMove` {delta})'
            target=f'(+ (`self.FocusIdx`) {delta*3})'
            keys=keys.replace(src,f'''(if (and (< (`self.FocusIdx`) (`self.GridCount`)) (and (>= {target} 0) (< {target} (`self.GridCount`))))
               (`self.NavMove` {delta*3}) (else {src}))''',1)
    if 'GridCommand' in keys and 'GridLoop' not in keys:
        for step,col in [(-1,0),(1,2)]:
            move=f'(`self.NavMove` {step})'
            pos=keys.rindex(move)
            edge=f'''(if (and (`self.GridLoop`) (and (< (`self.FocusIdx`) 6) (== (mod (`self.FocusIdx`) 3) {col})))
                  (set `self.bKeyNav` true)
                  (set `self.GridCommand` {step*2})
                  (else {move}))'''
            keys=keys[:pos]+edge+keys[pos+len(move):]
        await write('UI/WBP_MenuBase',keys)
        save(menu)
    await write(host,'\n\n'.join(patch))
    B.compile_blueprint(bp)


def previews():
    d=u.load_asset(DEF)
    variable(d,'CatalogueArt',B.get_member_variable_type(d,'Icon'))
    save(d)
    for key in 'ZombieTag PinsVsBalls LightningRod HighAndDry Sumo CookieCrumble HotCookie ButtonIt RedRagRodeo RockPaperStampede GateCrashers PolarShuffle HeyPresto DucksInARow Shunt CrateExpectations'.split():
        name='T_Card_'+key
        folder=base+'UI/Previews'
        if os.path.isfile(root+'Imports/UI/Catalogue/'+name+'.png'):
            t=u.AssetImportTask()
            prop(t,filename=root+'Imports/UI/Catalogue/'+name+'.png',destination_path=folder,automated=True,replace_existing=True,save=True)
            u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        g=u.load_asset(base+'Minigames/Definitions/DA_MG_'+key)
        tex=u.load_asset(folder+'/'+name)
        assert tex
        prop(g,CatalogueArt=tex)
        E.save_loaded_asset(g)

GS=base+core+'BP_Minigame_GS'
PS=base+core+'BP_Minigame_PS'
def stat(key):
    return f'(`{GS}.{key}` _asbp_minigame_gs)'
def textset(name,value):
    return f'(`TextBlock.SetText` (`self.{name}`) (`KismetTextLibrary.Conv_StringToText` {value}))'
async def expose(b,w):
    await call_tool(WSUB+'ToggleWidgetAsVariable',widgetBlueprint=b,widget=w,bIsVariable=True)
async def ready():
    path='Lobby/WBP_Ready'
    b=u.load_asset(base+path)
    ws=await widgets(path)
    variable(b,'ReadyCount',B.get_basic_type_by_name('int'))
    s=entries((await read(path))['dsl'])['self.Tick']
    if 'ReadyCount' not in s:
        start=s.index('      (for _index')
        s=s[:start]+f'''      (set `self.ReadyCount` 0)
      (for member _playerarray
        (bind person (cast `{PS}` member))
        (if (`{PS}.bReady` person)
          (set `self.ReadyCount` (+ (`self.ReadyCount`) 1))))
'''+s[start:]
        mark='(`self.Prompt`) '
        i=s.index(mark)+len(mark)
        j=s.index('\n',i)
        s=s[:i]+'''(`KismetStringLibrary.Concat_StrStr` (`KismetMathLibrary.SelectString`
        (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`self.ReadyCount`))
        (`KismetStringLibrary.Concat_StrStr` " / " (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` _returnvalue) " READY     ")))
        "" '''+stat('bReadyCheck')+') '+s[i:j]+')'+s[j:]
        B.compile_blueprint(b)
        await write(path,s)
    save(b)

async def score():
    path='UI/WBP_ScoreHUD'
    b=u.load_asset(base+path)
    ws=await widgets(path)
    _anchor(ws['BoardCard'],.022,.034,0,0)
    _angle(ws['BoardCard'],-1.5)
    _angle(ws['HowCard'],-1.5)
    prop(ws['HowTitle'],font=_font(25))
    prop(ws['HowSub'],font=_font(17))
    prop(ws['BoardText'],font=_font(23))
    _text(ws['CalloutText'],'',60,PINK,5,'Center',WHITE)
    s=entries((await read(path))['dsl'])['UpdateHow']
    s=s.replace('"HOW TO PLAY"',f'(`{DEF}.DisplayName` _definition)')
    if 'Tagline' not in s:
        s=s.replace(f'(`{DEF}.HowToPlay` _definition)',f'(`KismetStringLibrary.Concat_StrStr` (`{DEF}.HowToPlay` _definition) (`KismetStringLibrary.Concat_StrStr` "\n" (`{DEF}.Tagline` _definition)))')
    await write(path,s)
    save(b)
    p='Minigames/LightningRod/WBP_LR_HUD'
    ws=await widgets(p)
    _anchor(ws['BandPill'],.565,.032,0,0)
    _anchor(ws['MeterPill'],.50,.121,.5,0)
    save(u.load_asset(base+p))
async def rows():
    path='UI/WBP_ResultRow'
    b=u.load_asset(base+path)
    w=await widgets(path)
    await expose(b,w['CookieIcon'])
    prop(w['DotBox'],width_override=46.0)
    prop(w['DotBox'],height_override=50.0)
    prop(w['NameText'],font=_font(21))
    B.compile_blueprint(b)
    old=entries((await read(path))['dsl'])['Fill']
    old=old.replace('PlayerName))','(`KismetStringLibrary.Concat_StrStr` PlayerName (`KismetMathLibrary.SelectString` " (YOU)" "" bYou))))') if '(YOU)' not in old else old
    old=old.replace('1.0 0.78 0.22','1.0 0.89 0.45').replace('0.82 0.82 0.9','0.88 0.89 0.96')
    studio=base+'Lobby/BP_BallStudio'
    await write(path,old+f'''
(event `Decorate`
  (params (Order :type Integer) (Ball :type Integer))
  (bind stage (cast `{studio}` (`GameplayStatics.GetActorOfClass` "{studio}.BP_BallStudio_C") :!pure true))
  (if (`KismetSystemLibrary.IsValid` stage)
    (if (`KismetArrayLibrary.Array_IsValidIndex` (`{studio}.Portraits` stage) Ball)
      (`Image.SetBrushFromMaterial` (`self.Dot`) (`|GetArrayItem` (`{studio}.Portraits` stage) Ball))
      (`Image.SetColorAndOpacity` (`self.Dot`) (make `LinearColor` 1.0 1.0 1.0 1.0))))
  (if (> Order 0)
    (`self.SetVisibility` (`self.CookieIcon`) "Hidden")
    {textset('GainText','(`KismetMathLibrary.SelectString` "ROLLS" "" (== Order 1))')}
    {textset('TotalText','(`KismetStringLibrary.Concat_StrStr` "#" (`KismetStringLibrary.Conv_IntToString` Order))')}
    (else (`self.SetVisibility` (`self.CookieIcon`) "HitTestInvisible"))))
''')
    save(b)

async def hud():
    path='UI/WBP_MinigameHUD'
    b=u.load_asset(base+path)
    w=await widgets(path)
    _anchor(w['InfoPanel'],.98,.03,1,0)
    _angle(w['InfoPanel'],1.5)
    _anchor(w['ResultPanel'],.5,.5,.5,.5)
    _angle(w['ResultPanel'],-1.6)
    _text(w['NextText'],'',22,blue,0,'Center')
    await expose(b,w['CookieHeader'])
    if 'ClockPill' not in w:
        pill=await _pill(b,'ClockPill',w['Root'],PAPER,u.Margin(34,6,34,10))
        _anchor(pill,.50,.03,.5,0)
        clock=await _into_pill(b,u.TextBlock,'ClockLabel',pill)
        _text(clock,'0:00',32,INK,0,'Center')
    B.compile_blueprint(b)
    e=entries((await read(path))['dsl'])
    draw=e['Draw']
    time=stat('TimeLeft')
    if 'ClockPill' not in draw:
        i=draw.index('  (if (and (>= '+time)
        j=draw.index('  (`self.Show` (`self.InfoPanel`)',i)
        clock='''(`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (/ secs 60))
        (`KismetStringLibrary.Concat_StrStr` (`KismetMathLibrary.SelectString` ":0" ":" (< (mod secs 60) 10))
          (`KismetStringLibrary.Conv_IntToString` (mod secs 60))))'''
        draw=draw[:i]+f'''  (bind secs {time})
  (bind timed (and (>= secs 0) (not {stat('ShowAliveCount')})))
  (`self.Show` (`self.ClockPill`) (and (== _phase 1) timed))
  (if timed {textset('ClockLabel',clock)})
  (`self.Show` (`self.AliveText`) (and (not timed) (not {stat('bHideCount')})))
'''+draw[j:]
    draw=draw.replace(f"(and _returnvalue_4 (not {stat('bHideCount')}))","_returnvalue_4")
    count=e['Count']
    board=f'(== {stat("MatchType")} 4)'
    if 'ModeTag' not in w:
        tag=await _pill(b,'ModeTag',w['Root'],blue,u.Margin(28,8,28,10))
        _anchor(tag,.022,.03,0,0)
        _angle(tag,-1.5)
        tagtext=await _into_pill(b,u.TextBlock,'ModeText',tag)
        _text(tagtext,'SHOWDOWN',23,WHITE,0,'Center')
        B.compile_blueprint(b)
    if 'ModeTag' not in count:
        mode=f'(`|GetArrayItem` (`|MakeArray` "ONE GAME" "SHOWDOWN" "FIRST TO COOKIES" "BOARD" "BOARD MINIGAME") (`KismetMathLibrary.Clamp` {stat("MatchType")} 0 4))'
        count=count.replace('  (set `self.AliveCount` 0)',f'''  (`self.Show` (`self.ModeTag`) (or (== _phase 2) (and (== _phase 0) {stat("LobbyOpen")})))
  {textset("ModeText",mode)}
  (set `self.AliveCount` 0)''')
    if 'CookieHeader' not in count:
        count=count.replace('  (if (== _phase 2)',f'''  (if (== _phase 2)
    {textset("CookieHeader",'(`KismetMathLibrary.SelectString` "NEXT TURN" "COOKIES" '+board+')')}''')
    scores=e['SortScores']
    if '.Decorate' not in scores:
        mark='(`self.Show` _aswbp_result_row true)'
        scores=scores.replace(mark,f'''(if (== {stat("Phase")} 2)
          (`{base}UI/WBP_ResultRow.Decorate` _aswbp_result_row (`KismetMathLibrary.SelectInt` (+ (`self.RowIndex`) 1) 0 {board}) (`{PS}.BallIndex` _asbp_minigame_ps))
          (if (and {board} (== (`self.RowIndex`) 0))
            (`TextBlock.SetText` (`self.NextText`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`{GS}.BallName` _asbp_minigame_gs (`{PS}.BallIndex` _asbp_minigame_ps)) " ROLLS FIRST NEXT ROUND!")))))
        {mark}''')
    await write(path,'\n\n'.join([count,scores,draw]))
    save(b)
async def fit_art():
    ws=await widgets(host)
    for name in ['Preview']+['Shot'+str(i) for i in range(8)]:
        image=ws[name]
        if not isinstance(image.get_parent(),u.ScaleBox):
            layout=image.slot.get_editor_property('layout_data').copy()
            z=image.slot.get_editor_property('z_order')
            await call_tool(WSUB+'WrapWidgets',widgetBlueprint=bp,widgets=[image],wrapperClass=u.ScaleBox)
            prop(image.get_parent().slot,layout_data=layout,z_order=z)
        prop(image.get_parent(),stretch=u.Stretch.SCALE_TO_FILL,clipping=u.WidgetClipping.CLIP_TO_BOUNDS,visibility=u.SlateVisibility.HIT_TEST_INVISIBLE)
        prop(image.slot,horizontal_alignment=u.HorizontalAlignment.H_ALIGN_CENTER,vertical_alignment=u.VerticalAlignment.V_ALIGN_CENTER)
    B.compile_blueprint(bp)
    # MatchSize makes the ScaleBox see the source aspect ratio on each texture swap.
    e=entries((await read(host))['dsl'])
    for key in ['ShowPreview','DrawShelf']:
        s=re.sub(r'(`Image.SetBrushFromTexture` [^\n]*?) false\)',r'\1 true)',e[key])
        if s!=e[key]: await write(host,s)
    save(bp)

