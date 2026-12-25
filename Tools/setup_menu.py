"""OUT OF DATE since 26 December 2026: Tools/lobby_settings.py builds the GAME SETTINGS screen now. Don't run this.

Split host setup. Run after catalogue.py, outside PIE, via await install_setup()."""
modes=['ONE GAME','SHOWDOWN','FIRST TO COOKIES','BOARD RACE','COOKIE GRAB']
icons=['Single','Showdown','Cookies','Race','Jars']
light=u.LinearColor(.84,.87,.96,1)
def mode_art(key):
    name='T_Mode_'+key
    folder=base+'UI/Modes'
    if not E.does_asset_exist(folder+'/'+name):
        t=u.AssetImportTask()
        prop(t,filename=root+'Imports/UI/Modes/'+name+'.png',destination_path=folder,automated=True)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        tex=u.load_asset(folder+'/'+name)
        # SceneCapture HDR exports inverse opacity.
        prop(tex,adjust_min_alpha=1.0,adjust_max_alpha=0.0,adjust_brightness=3.5,compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON)
        E.save_loaded_asset(tex)
    return u.load_asset(folder+'/'+name)

# Layout grid (1920x1080 design space, 8 px steps). The sticker papers draw
# about 7 in from their box; pills and buttons about 2.
#  - Both papers span y 192..872 with a 16 box (about 30 visible) gutter.
#  - One 96 px row pitch in both panels: mode bands start at 344, and the
#    rules rows share those bands, so each option row lines up with a mode
#    button. The rules summary sits level with ONE GAME.
#  - Rules rows are built at their Cookie Grab slots and pack upward when a
#    row is hidden (setup_graph shifts Wait and Pool by whole rows).
#  - Footer: prompt pill and DONE share centre line 944, edges on the papers.
PITCH=96
ROW_TOP={'Length':440,'Jar':536,'Wait':632,'Pool':728}
COL_X=[1088+i*168 for i in range(4)]
def mode_y(i): return 352+i*PITCH

async def setup_layout():
    ws=await widgets(host)
    async def box(key,cls,x,y,w,h,parent=None,auto=False,align=(0,0)):
        parent=parent or panel
        if key not in ws: ws[key]=await _add(bp,cls,key,parent)
        o=ws[key]
        c=u.Vector2D(.5,.5)
        prop(o.slot,layout_data=u.AnchorData(offsets=u.Margin(x-960,y-540,w,h),anchors=u.Anchors(c,c),alignment=u.Vector2D(*align)),auto_size=auto)
        if cls in (u.Image,u.TextBlock): prop(o,visibility=u.SlateVisibility.HIT_TEST_INVISIBLE)
        return o
    panel=await box('Setup',u.CanvasPanel,0,0,1920,1080,ws['Root'])
    prop(ws['Panel'],visibility=u.SlateVisibility.COLLAPSED)
    async def label(k,s,x,cy,w,size=29,col=INK,out=0):
        # Sized to its text and placed by its centre line, so text sits
        # mid-row at any font size (no hand-picked top offsets).
        o=await box(k,u.TextBlock,x,cy,w,0,auto=True,align=(0,.5))
        _text(o,s,size,col,out,'Left',WHITE)
        return o
    async def button(k,s,x,y,w,h,colour=blue,sz=28,tilt=0.0,ink=WHITE):
        o=await box(k,u.load_class(None,BTN+'.WBP_Button_C'),x,y,w,h)
        prop(o,Label=u.Text(s),Colour=colour,Width=float(w),Height=float(h),FontSize=float(sz),Tilt=tilt,TextColour=ink)
        return o
    def disc(o):
        brush=u.SlateBrush()
        edge=brush.get_editor_property('outline_settings')
        prop(edge,width=2.5,color=u.SlateColor(specified_color=u.LinearColor(.57,.66,.84,1)))
        prop(brush,draw_as=u.SlateBrushDrawType.ROUNDED_BOX,outline_settings=edge)
        prop(o,brush=brush,color_and_opacity=u.LinearColor(.965,.978,1,1))
    async def icon(k,i,x,y,d):
        o=await box(k,u.Image,x,y,d,d)
        brush=u.SlateBrush()
        prop(brush,resource_object=mode_art(icons[i]))
        prop(o,brush=brush)
        return o
    for k,x,w in [('ModePaper',128,656),('RulesPaper',800,992)]:
        prop(await box(k,u.Image,x,192,w,680),brush=_sticker())
    title=await label('SetupTitle','GAME SETUP',128,136,900,64,PINK,6)
    _angle(title,-2)
    await label('ModeHeading','MODE',184,272,480,32,blue)
    for i,s in enumerate(modes):
        y=mode_y(i)
        await button('Mode'+str(i),'',184,y,544,80,light)
        # A fixed light disc keeps the artwork independent of selection and hover.
        badge=await box('ModeDisc'+str(i),u.Image,194,y+8,64,64)
        disc(badge)
        prop(badge.slot,z_order=1)
        await icon('Symbol'+str(i),i,196,y+10,60)
        prop(ws['Symbol'+str(i)].slot,z_order=2)
        await label('ModeName'+str(i),s,282,y+40,436,28,INK)
        hero=await icon('Hero'+str(i),i,858,234,76)
        prop(hero.slot,z_order=2)
    # The rules header repeats the selected row's badge, on the content edge.
    hero_disc=await box('HeroDisc',u.Image,856,232,80,80)
    disc(hero_disc)
    prop(hero_disc.slot,z_order=1)
    await label('RuleTitle','SHOWDOWN',960,272,776,44,PINK)
    summary=await label('RuleSummary','',856,392,880,22,INK)
    prop(summary,render_opacity=.78)
    for row,(key,title) in enumerate([('Length','GAMES'),('Jar','COOKIES'),('Wait','READY CHECK'),('Pool','MINIGAMES')]):
        y=ROW_TOP[key]
        prop(await box(key+'Line',u.Image,856,y,880,2),color_and_opacity=u.LinearColor(.75,.76,.86,1))
        await label(key+'Title',title,856,y+48,216,26,INK)
        if row<3:
            for i in range(5 if key=="Jar" else 4):
                # Values are the button's own label, so they centre themselves.
                if key=='Jar':
                    await button(key+str(i),'',1088+i*132,y+16,120,64,light,18,ink=INK)
                else:
                    await button(key+str(i),'',COL_X[i],y+16,144,64,light,22,ink=INK)
                if key+str(i)+'Value' in ws: prop(ws[key+str(i)+'Value'],visibility=u.SlateVisibility.COLLAPSED)
    y=ROW_TOP['Pool']
    pool=await box('PoolPill',u.load_class(None,PILL),COL_X[0],y+16,480,64)
    prop(pool,Colour=light)
    pv=await label('PoolValue','',COL_X[0]+28,y+48,440,22,INK)
    prop(pv.slot,z_order=1)
    await button('EditGames','EDIT  \u203a',COL_X[3],y+16,144,64,slate,22)
    # One Game only: a card for the chosen game fills the band under its row
    # (rows 0-1 are Ready check and Game there), so the panel isn't half empty.
    card=await box('GameCard',u.load_class(None,PILL),856,648,880,176)
    prop(card,Colour=light,CornerRadius=28.0)
    shot=await box('GameShot',u.Image,872,660,272,153)
    b=u.SlateBrush()
    edge=b.get_editor_property('outline_settings')
    prop(edge,corner_radii=u.Vector4(18,18,18,18),rounding_type=u.SlateBrushRoundingType.FIXED_RADIUS)
    prop(b,draw_as=u.SlateBrushDrawType.ROUNDED_BOX,outline_settings=edge)
    prop(shot,brush=b)
    prop(shot.slot,z_order=1)
    prop((await label('CardName','',1176,706,540,28,INK)).slot,z_order=1)
    tag=await label('GameTag','',1176,752,540,22,INK)
    prop(tag,render_opacity=.78)
    prop(tag.slot,z_order=1)
    await button('SetupDone','DONE',1491,904,296,80,green,32,-2.5)
    hint=await box('SetupHintPaper',u.load_class(None,PILL),133,904,1326,80)
    prop(hint,Colour=PAPER)
    prop(ws['SetupHint'],visibility=u.SlateVisibility.COLLAPSED)
    B.compile_blueprint(bp)

def setup_graph():
    # The same fixed indices are used by mouse clicks and directional input.
    groups=['Length','Jar','Wait']
    ids=['Mode'+str(i) for i in range(5)]+[g+str(i) for g in groups for i in range(5 if g=="Jar" else 4)]+['EditGames','SetupDone']
    gi=f'(bind gi (cast `{GI}` (`GameplayStatics.GetGameInstance`))) (bind mode $LobbyMode)'
    def ev(name,s): return f'(event `{name}`\n{s})\n'
    def click(key,s): return ev('self.'+key+'.OnClicked',s)
    def vis(k,cond,yes='HitTestInvisible'):
        return f'(if {cond} (`self.SetVisibility` @{k} "{yes}") (else (`self.SetVisibility` @{k} "Collapsed")))'
    def label(k,s): return f'(`TextBlock.SetText` @{k} (`KismetTextLibrary.Conv_StringToText` {s}))'
    def arr(vals,index='mode'):
        vs=' '.join(f'"{x}"' for x in vals)
        return f'(`|GetArrayItem` (`|MakeArray` {vs}) {index})'
    def cat(*xs): return xs[0] if len(xs)==1 else f'(`KismetStringLibrary.Concat_StrStr` {xs[0]} {cat(*xs[1:])})'
    def num(x): return f'(`KismetStringLibrary.Conv_IntToString` {x})'
    fill=f'(`KismetMathLibrary.SelectColor` (make `LinearColor` 0.027 0.2 1.0 1.0) (make `LinearColor` 0.84 0.87 0.96 1.0) {{c}})'
    ink=f'(`KismetMathLibrary.SelectColor` (make `LinearColor` 1.0 1.0 1.0 1.0) (make `LinearColor` 0.023 0.01 0.05 1.0) {{c}})'
    def style(k,t,cond):
        # Mode buttons: blank button with a separate name TextBlock beside the icon.
        return f'''(`{BTN}.SetColour` @{k} {fill.format(c=cond)})
        (`TextBlock.SetColorAndOpacity` @{t} (make `SlateColor` {ink.format(c=cond)}))'''
    def option(k,cond):
        # Option pills: the value is the button's own label.
        return f'''(`{BTN}.SetColour` @{k} {fill.format(c=cond)})
        (`{BTN}.SetTextColour` @{k} {ink.format(c=cond)})'''
    out=ev('ChooseMode',f'''(params (Choice :type Integer))
        {gi}
        (if (== $LobbyMode 3) (set `{GI}.RaceRounds` gi $BoardRounds))
        (if (== $LobbyMode 4) (set `{GI}.JarRounds` gi $BoardRounds))
        (if (== Choice 3) (set `{GI}.BoardRounds` gi (`KismetMathLibrary.SelectInt` 9 $RaceRounds (<= $BoardRounds 0))))
        (if (== Choice 4) (set `{GI}.BoardRounds` gi $JarRounds))
        (set `{GI}.LobbyMode` gi Choice)
        (if (and (== Choice 3) (<= $BoardRounds 0)) (set `{GI}.BoardRounds` gi 9))
        (`self.Changed`)
        (`self.NavFocus` Choice)''')
    refresh=[gi,label('RuleTitle',arr(modes)),label('LengthTitle',arr(['','GAMES','COOKIE GOAL','ROUNDS','ROUNDS']))]
    summaries=['Play one minigame of your choice.','Most cookies after the last game wins.','Be the first to reach the cookie goal.','Reach the temple or finish closest when rounds run out.','Loop the crater. 15 crumbs buy a cookie at the jar.']
    showdown=cat('"Most cookies after "',num('$ShowdownGames'),'" games wins."')
    cookies=cat('"First to "',num('$PointTarget'),'" cookies wins."')
    jars=cat('"Get "',num('$BoardJarTarget'),'" cookies from the jar. 15 crumbs each."')
    jars=f'(`KismetMathLibrary.SelectString` "Loop the crater. Most cookies wins. 15 crumbs each." {jars} (== $BoardJarTarget 0))'
    summary=f'(`KismetMathLibrary.SelectString` {showdown} (`KismetMathLibrary.SelectString` {cookies} (`KismetMathLibrary.SelectString` {jars} {arr(summaries)} (== mode 4)) (== mode 2)) (== mode 1))'
    refresh.append(label('RuleSummary',summary))
    for i in range(5):
        out+=click(ids[i],f'(`self.ChooseMode` {i}) (`self.EnterRules`)')
        refresh.extend([style(ids[i],'ModeName'+str(i),f'(== mode {i})'),vis('Hero'+str(i),f'(== mode {i})')])
    # Rows are laid out at their Cookie Grab slots (Length, Jar, Wait, Pool).
    # Rows below a hidden row move up by whole rows: Jar is hidden outside
    # Cookie Grab, Length and Jar in One Game.
    shift=f'(`KismetMathLibrary.SelectFloat` {-2*PITCH}.0 (`KismetMathLibrary.SelectFloat` 0.0 {-PITCH}.0 (== mode 4)) (== mode 0))'
    def move(k): return f'(`self.SetRenderTranslation` @{k} (`KismetMathLibrary.MakeVector2D` 0.0 {shift}))'
    for j,g in enumerate(groups):
        condition=['(!= mode 0)','(== mode 4)','true'][j]
        def row(k,cond,button=False):
            refresh.append(vis(k,cond,'SelfHitTestInvisible' if button else 'HitTestInvisible'))
            if g=='Wait': refresh.append(move(k))
        for suffix in ('Title','Line'): row(g+suffix,condition)
        for i in range(5 if j==1 else 4):
            k=g+str(i)
            visible='(== mode 4)' if not j and i==3 else condition
            row(k,visible,True)
            if j==0:
                a,b,c=[(5,10,25,25),(30,50,100,100),(6,9,12,0)]
                val=arr(['',a[i],b[i],c[i],c[i] if i<3 else 'NO LIMIT'])
                match=f'(or (and (== mode 1) (== $ShowdownGames {a[i]})) (and (== mode 2) (== $PointTarget {b[i]})) (and (>= mode 3) (== $BoardRounds {c[i]})))'
                change=f'''(if (== mode 1) (set `{GI}.ShowdownGames` gi {a[i]})
                (elif (== mode 2) (set `{GI}.PointTarget` gi {b[i]})
                (else (set `{GI}.BoardRounds` gi {c[i]}))))'''
            else:
                field='BoardJarTarget' if j==1 else 'ReadySeconds'
                value=[2,3,4,5,0][i] if j==1 else [0,10,15,30][i]
                val='"'+((str(value) if value else "NO LIMIT") if j==1 else ['OFF','10 SEC','15 SEC','30 SEC'][i])+'"'
                match=f'(== ${field} {value})'
                change=f'(set `{GI}.{field}` gi {value})'
            if (j,i) in ((0,3),(1,4)):
                change+=f' (if (and (== $BoardJarTarget 0) (== $BoardRounds 0)) (set `{GI}.BoardRounds` gi 12))'
            refresh.extend([f'(`{BTN}.SetLabel` @{k} (`KismetTextLibrary.Conv_StringToText` {val}))',option(k,match)])
            out+=click(k,gi+' '+change+' (`self.Changed`)')
    for key in ['PoolTitle','PoolLine','PoolPill','PoolValue','EditGames']:
        refresh.append(move(key))
    total='(`KismetArrayLibrary.Array_Length` $All)'
    amount=cat(num(f'(- {total} (`KismetArrayLibrary.Array_Length` $Excluded))'),'" / "',num(total),'" ENABLED"')
    refresh.append(f'''(if (== mode 0)
        {label('PoolTitle','"GAME"')}
        (if (`KismetSystemLibrary.IsValid` $Chosen)
          {label('PoolValue',f'(`{DEF}.DisplayName` $Chosen)')}
          (else {label('PoolValue','"CHOOSE ONE"')}))
        (else {label('PoolTitle','"MINIGAMES"')} {label('PoolValue',amount)}))''')
    card='(and (== mode 0) (`KismetSystemLibrary.IsValid` $Chosen))'
    refresh.append(f'''(if {card}
        (`Image.SetBrushFromTexture` @GameShot (`{DEF}.Icon` $Chosen) false)
        {label('CardName',f'(`{DEF}.DisplayName` $Chosen)')}
        {label('GameTag',f'(`{DEF}.Tagline` $Chosen)')})''')
    for k in ('GameCard','GameShot','CardName','GameTag'):
        refresh.append(vis(k,card))
    refresh+=['(`self.NavClear`)']+[f'(`self.NavAdd` @{k})' for k in ids]+['(`self.NavDone` -1)']
    out+=ev('Refresh','\n'.join(refresh))
    out+=click('EditGames','(`self.OpenShelf`)')
    out+=click('SetupDone','(`self.CloseSetup`)')
    out+=ev('CloseSetup','''(bind pc (cast `/Game/BallMania/Lobby/BP_Lobby_PC` (`self.GetOwningPlayer` self)))
       (`/Game/BallMania/Lobby/BP_Lobby_PC.ToggleHostMenu` pc)''')
    def show_lobby(value):
        pc=base+'Lobby/BP_Lobby_PC'
        return f'(bind lobby (cast `{pc}` (`self.GetOwningPlayer` self))) (if (`KismetSystemLibrary.IsValid` lobby) (`{pc}.ShowLobbyWidgets` lobby {value}))'
    out+=ev('self.Destruct',show_lobby('true'))
    out+=ev('self.Construct',gi+show_lobby('false')+'''(set `self.GridLoop` false) (set `self.GridCount` 0) (set `self.GridCommand` 0)
       (set `self.CatalogueOpen` false)
       (if (and (or (== mode 3) (== $BoardJarTarget 0)) (<= $BoardRounds 0)) (set `'''+GI+'''.BoardRounds` gi (`KismetMathLibrary.SelectInt` 9 12 (== mode 3))))
       (if (!= $BoardJarTarget 0) (set `'''+GI+'''.BoardJarTarget` gi (`KismetMathLibrary.Clamp` $BoardJarTarget 2 5)))
       (`self.SetVisibility` @Panel "Collapsed")
       (`self.SetVisibility` @Catalogue "Collapsed")
       (`self.SetVisibility` @Setup "SelfHitTestInvisible")
       (`self.Refresh`) (`self.NavFocus` mode)''')
    out+=f'''(fn `NavBack`
      {gi}
      (if @CatalogueOpen (`self.CloseShelf`)
        (elif (>= @FocusIdx 5) (`self.NavFocus` mode)
        (else (`self.CloseSetup`)))))\n'''
    return expand_setup(out)
def expand_setup(s):
    s=re.sub(r'@(\w+)',r'(`self.\1`)',s)
    return re.sub(r'\$(\w+)',r'(`'+GI+r'.\1` gi)',s)

def setup_input():
    # Left returns from the first option to the mode list. Up/down land on
    # the selected value in the next visible row, including unlimited rounds.
    gi=f'(bind gi (cast `{GI}` (`GameplayStatics.GetGameInstance`))) (bind mode $LobbyMode)'
    def choose(cond,a,b): return f'(`KismetMathLibrary.SelectInt` {a} {b} {cond})'
    def index(field,values,offset):
        result=str(offset+len(values)-1)
        for i,v in reversed(list(enumerate(values[:-1]))):
            result=choose(f'(== ${field} {v})',offset+i,result)
        return result
    length=choose('(== mode 1)',index('ShowdownGames',[5,10,25],5),choose('(== mode 2)',index('PointTarget',[30,50,100],5),index('BoardRounds',[6,9,12,0],5)))
    wait=index('ReadySeconds',[0,10,15,30],14)
    keys=['Up','Down','Left','Right','LeftShoulder','RightShoulder']
    # Up and Down follow the rows as drawn (hidden rows skipped). In the mode
    # list they pick the mode as focus moves, like L1/R1, so the rules panel
    # always shows the focused mode; Down from the last mode reaches DONE.
    actions=['''(if (< f 5) (if (> f 0) (`self.ChooseMode` (- f 1)))
            (elif (< f 9) (`self.NavFocus` mode)
            (elif (< f 14) (`self.NavFocus` length)
            (elif (< f 18) (`self.NavFocus` (`KismetMathLibrary.SelectInt` jars (`KismetMathLibrary.SelectInt` mode length (== mode 0)) (== mode 4)))
            (elif (== f 18) (`self.NavFocus` wait)
            (else (`self.NavFocus` 18)))))))''',
        '''(if (< f 5) (if (== f 4) (`self.NavFocus` 19) (else (`self.ChooseMode` (+ f 1))))
            (elif (< f 9) (`self.NavFocus` (`KismetMathLibrary.SelectInt` jars wait (== mode 4)))
            (elif (< f 14) (`self.NavFocus` wait)
            (elif (< f 18) (`self.NavFocus` 18)
            (elif (== f 18) (`self.NavFocus` 19))))))''',
        '''(if (>= f 5)
            (if (or (>= f 18) (or (== f 5) (== f 9) (== f 14)))
              (`self.NavFocus` mode)
              (else (`self.NavFocus` (- f 1)))))''',
        '''(if (< f 5)
             (`self.ChooseMode` f)
             (`self.EnterRules`)
           (elif (< f 18)
             (if (and (and (!= f 8) (!= f 13) (!= f 17)) (not (and (== f 7) (!= mode 4))))
               (`self.NavFocus` (+ f 1)))
           (else (`self.NavFocus` 19))))''',
        '(`self.ChooseMode` (mod (+ mode 4) 5))','(`self.ChooseMode` (mod (+ mode 1) 5))']
    bind=f'''{gi}
       (bind length {length})
       (bind jars {index('BoardJarTarget',[2,3,4,5,0],9)})
       (bind wait {wait})
       (bind first (`KismetMathLibrary.SelectInt` wait length (== mode 0)))'''
    s=f'''(event `EnterRules` {bind} (`self.NavFocus` first))
    (fn `OnPreviewKeyDown`
      (params (MyGeometry :type "Geometry Structure") (InKeyEvent :type "KeyEvent Structure"))
      (returns (ReturnValue :type "EventReply Structure"))
      (bind key (`KismetInputLibrary.GetKey` InKeyEvent))
      (if (not @CatalogueOpen)
        {bind}
        (bind f @FocusIdx)
    '''
    for i,(k,a) in enumerate(zip(keys,actions)):
        choices=[k,'Gamepad_DPad_'+k,'Gamepad_LeftStick_'+k,k] if i<4 else ['Gamepad_'+k,'QE'[i-4]]*2
        tests=' '.join(f'(struct :`KeyName` {x})' for x in choices)
        s+=f'''(if (`self.IsAny` key {tests})
          (`self.NavPad` (`KismetInputLibrary.Key_IsGamepadKey` key))
          (set `self.bKeyNav` true)
          {a}
          (return (`WidgetBlueprintLibrary.Handled`)))\n'''
    s+='''  )
      (bind reply (`parent.OnPreviewKeyDown` MyGeometry InKeyEvent))
      (return reply))'''
    return expand_setup(s)

async def connect_setup():
    await call_tool('BlueprintToolsets.BlueprintToolset.AddFunctionGraph',blueprint=bp,graphName='OnPreviewKeyDown')
    e=entries((await read(host))['dsl'])
    def swap(s):
        return s.replace('`self.Panel`','`self.Setup`')
    close=swap(e['CloseShelf']).replace('NavFocus` 17)', 'NavFocus` 18)')
    if 'NavFocus' not in close:
        close=close[:-1]+'\n (`self.NavFocus` 18))'
    tick=e['self.Tick']
    await setup_prompts()
    tick=prompt_tick(tick)
    await write(host,'\n\n'.join([swap(e['OpenShelf']),close,tick]))
    save(bp)

async def install_setup():
    await setup_layout()
    await call_tool('BlueprintToolsets.BlueprintToolset.AddFunctionGraph',blueprint=bp,graphName='OnPreviewKeyDown')
    await write(host,setup_input())
    await write(host,setup_graph())
    await connect_setup()


async def setup_prompts():
    ws=await widgets(host)
    for key,old,parent,x,y,w,size in [
        ('SetupControls','SetupHint','Setup',133,918,1326,22),
        ('ShelfControls','HelpLine','Catalogue',305,761,900,21)]:
        prop(ws[old],visibility=u.SlateVisibility.COLLAPSED)
        line=ws.get(key) or await _add(bp,u.load_class(None,PROMPT),key,ws[parent])
        c=u.Vector2D(0,0)
        prop(line.slot,layout_data=u.AnchorData(offsets=u.Margin(x,y,w,52),anchors=u.Anchors(c,c),alignment=c))
        prop(line,FontSize=size,Ink=INK if parent=='Setup' else WHITE,OutlineSize=0 if parent=='Setup' else 2,OutlineInk=INK,visibility=u.SlateVisibility.HIT_TEST_INVISIBLE)
    B.compile_blueprint(bp)

def prompt_tick(tick):
    start=tick.index('  (`self.NavTick`)')
    end=tick.index('    (if (!= (`self.GridCommand`)')
    return tick[:start]+'''  (`self.NavTick`)
  (bind pc (cast `/Game/BallMania/Core/Engine/BP_PlayerController_Base` (`self.GetOwningPlayer` self)))
  (bind pad (`/Game/BallMania/Core/Engine/BP_PlayerController_Base.bUsingGamepad` pc))
  (if (not (`self.CatalogueOpen`))
    (`/Game/BallMania/UI/WBP_PromptLine.SetLine` (`self.SetupControls`)
      (`KismetMathLibrary.SelectString` "{move} Move      {tabprev} {tabnext} Mode      {select} Select      {back} Back" "{primary} {secondary} Mode       {select} Select       {back} Back" pad)))
  (if (`self.CatalogueOpen`)
    (if (!= (`self.Slide`) 0.0) (`self.AnimateShelf` InDeltaTime))
    (`/Game/BallMania/UI/WBP_PromptLine.SetLine` (`self.ShelfControls`)
      (`KismetMathLibrary.SelectString` "{select} Select    {back} Back    {tabprev} {tabnext} Filter    {primary} {secondary} Scroll" "{select} Select     {back} Back     {primary} {secondary} Filter" pad))
''' +tick[end:]

