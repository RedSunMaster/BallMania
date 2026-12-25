"""Faces, face extras, moving hat parts and boost trails: the parts everything else plugs into. Run with no PIE:

    python Tools/mp_test/run.py Tools/customise_wear.py

Safe to run again: it adds what is missing and leaves what is there. Rules: Saved/Customise2/CONTRACT.md, docs/customise.md.
  assets   SM_BallFace (Tools/blender/assets/ball_face.py), Art/Stylised/M_BallFace, the empty face
  data     the new lists on BP_LookCatalog / DA_Looks, LookFace, LookExtra and LookTrail wherever LookHat is
  wear     Customise/BP_BallWear and BFL_Look.DressMesh, from Tools/customise_wear/*.bp
  hooks    BP_Character, the menu's stage, the portrait studio, the menu island, the lobby, the widgets, single games
  head     BP_Character: the head follows the player's view and the hat runs after it (Head.bp), and what faces watch
  menu     WBP_Customise: six tabs (colour, pattern, hat, face, extra, boost trail) and as many tiles as the longest list
ONLY picks steps while working on one.
"""
import re, struct, zlib
ONLY = ()
P = 'G:/Documents/Projects/BallMania/'
B = '/Game/BallMania/'
DSL, BPT = 'BlueprintToolsets.BlueprintDslToolset', 'BlueprintToolsets.BlueprintToolset'
lib, E, M = u.BlueprintEditorLibrary, u.EditorAssetLibrary, u.MaterialEditingLibrary
sub, sl = u.get_engine_subsystem(u.SubobjectDataSubsystem), u.SubobjectDataBlueprintFunctionLibrary
assert not worlds(), 'stop PIE first'
CAT, CHAR, PS, SAVE = B + 'Customise/BP_LookCatalog', B + 'Core/Characters/BP_Character', B + 'Minigames/Core/BP_Minigame_PS', B + 'Minigames/Core/BP_SettingsSave'
PC, WEAR, LOOK = B + 'Minigames/Core/BP_Minigame_PC', B + 'Customise/BP_BallWear', B + 'Customise/BFL_Look'
STUDIO, STAGE = B + 'Lobby/BP_BallStudio', B + 'Customise/BP_CustomiseStage'


def kind(t):
    """'int', 'bool', 'real', 'string', 'vector', a class path or a native class; [t] is an array of it."""
    if isinstance(t, list): return lib.get_array_type(kind(t[0]))
    if t == 'rotator': return lib.get_struct_type(u.Rotator.static_struct())
    if t == 'vector': return lib.get_struct_type(u.Vector.static_struct())
    if isinstance(t, str) and t.startswith('/'): return lib.get_object_reference_type(u.load_object(None, t + '.' + t.split('/')[-1] + '_C'))
    return lib.get_basic_type_by_name(t) if isinstance(t, str) else lib.get_object_reference_type(t.static_class())


def add_vars(path, spec, category='Look', net=False):
    """Adds the variables a Blueprint lacks (adding one twice makes a Name_0) and compiles it."""
    bp = u.load_asset(path)
    have = {str(n) for n in lib.list_member_variable_names(bp)}
    new = [n for n in spec if n not in have]
    for n in new:
        assert lib.add_member_variable(bp, n, kind(spec[n])), (path, n)
        lib.set_blueprint_variable_category(bp, n, category)
        if net: lib.set_blueprint_variable_replication(bp, n, u.BlueprintVariableReplication.REPLICATED)
    if new: lib.compile_blueprint(bp)
    return new


def parts_of(path):
    """Component templates of a Blueprint: name -> (handle, object)."""
    d = {}
    for h in sub.k2_gather_subobject_data_for_blueprint(u.load_asset(path)):
        o = sl.get_object(sub.k2_find_subobject_data_from_handle(h))
        if o: d[o.get_name().replace('_GEN_VARIABLE', '')] = (h, o)
    return d


async def assets():
    MESH = B + 'Art/Stylised/Kit/SM_BallFace'
    dest, T0 = B + 'Art/Stylised/Faces', B + 'Art/Stylised/Faces/T_Face_00_None'
    if not E.does_asset_exist(T0):                      # what M_BallFace shows until a face is put in: nothing
        png = P + 'Imports/Textures/T_Face_00_None.png'
        chunk = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
        open(png, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 4, 4, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(4*17))) + chunk(b'IEND', b''))
        t = u.AssetImportTask()
        for k, v in dict(filename=png, destination_path=dest, destination_name='T_Face_00_None', automated=True, save=True).items(): t.set_editor_property(k, v)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    assert isinstance(u.load_asset(T0), u.Texture2D), 'the empty face did not import: run again'      # a sheet left unset stops M_BallFace compiling
    mat = B + 'Art/Stylised/M_BallFace'
    if not E.does_asset_exist(mat):
        u.AssetToolsHelpers.get_asset_tools().create_asset('M_BallFace', B + 'Art/Stylised', u.Material, u.MaterialFactoryNew())
    m = u.load_asset(mat)
    M.delete_all_material_expressions(m)
    for k, v in dict(blend_mode=u.BlendMode.BLEND_MASKED, shading_model=u.MaterialShadingModel.MSM_DEFAULT_LIT, two_sided=False, opacity_mask_clip_value=.5, has_pixel_animation=True).items(): m.set_editor_property(k, v)
    uv, cell = M.create_material_expression(m, u.MaterialExpressionTextureCoordinate, -1100, 0), M.create_material_expression(m, u.MaterialExpressionScalarParameter, -1100, 120)
    cell.set_editor_property('parameter_name', 'Cell')
    c = M.create_material_expression(m, u.MaterialExpressionCustom, -850, 0)
    ins = []
    for k in ('UV', 'Cell'):
        i = u.CustomInput(); i.set_editor_property('input_name', k); ins.append(i)
    for k, v in dict(inputs=ins, description='One cell of the sheet', output_type=u.CustomMaterialOutputType.CMOT_FLOAT2,
                     code='// 3 columns, 2 rows: neutral, blink, boost / ouch, happy, dizzy\nfloat n = clamp(floor(Cell + 0.5), 0.0, 5.0);\nreturn (UV + float2(fmod(n, 3.0), floor(n/3.0)))/float2(3.0, 2.0);').items(): c.set_editor_property(k, v)
    s = M.create_material_expression(m, u.MaterialExpressionTextureSampleParameter2D, -550, 0)
    s.set_editor_property('parameter_name', 'Sheet'); s.set_editor_property('texture', u.load_asset(T0))
    assert M.connect_material_expressions(uv, '', c, 'UV') and M.connect_material_expressions(cell, '', c, 'Cell') and M.connect_material_expressions(c, '', s, 'UVs')
    assert M.connect_material_property(s, 'RGB', u.MaterialProperty.MP_BASE_COLOR) and M.connect_material_property(s, 'A', u.MaterialProperty.MP_OPACITY_MASK)
    for y, (v, prop) in enumerate(((.7, u.MaterialProperty.MP_ROUGHNESS), (.2, u.MaterialProperty.MP_SPECULAR))):        # M_Ball's own
        k = M.create_material_expression(m, u.MaterialExpressionConstant, -550, 300 + 90*y); k.set_editor_property('r', v)
        assert M.connect_material_property(k, '', prop)
    M.recompile_material(m)
    assert s.get_editor_property('texture')
    await call_tool('EditorToolset.StaticMeshToolset.ImportFile', folderPath=B + 'Art/Stylised/Kit', assetName='SM_BallFace', sourceFile=P + 'Imports/Meshes/Kit/SM_BallFace.fbx',
                    bImportMaterials=False, bImportTextures=False, bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
    mesh, tool = u.load_asset(MESH), u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    mesh.set_material(0, m)
    n = tool.get_nanite_settings(mesh); n.enabled = False; tool.set_nanite_settings(mesh, n, True)
    tool.remove_collisions(mesh)
    return dict(sections=mesh.get_num_sections(0), tris=mesh.get_num_triangles(0), bounds=str(mesh.get_bounds())[:200], saved=(E.save_loaded_asset(m, False), E.save_loaded_asset(mesh, False)))


async def data():
    new = add_vars(CAT, dict(Faces=[u.Texture2D], FaceNames=['string'], FaceIcons=[u.Texture2D], Extras=[u.StaticMesh], ExtraNames=['string'], ExtraIcons=[u.Texture2D],
                             Trails=[u.MaterialInterface], TrailNames=['string'], TrailIcons=[u.Texture2D]))
    # a hat's moving parts, one row each
    new += add_vars(CAT, dict(PartHat=['int'], PartMesh=[u.StaticMesh], PartPivot=['vector'], PartKind=['int'], PartAxis=['vector'], PartAmount=['real'], PartSpeed=['real'], PartSlide=['bool']), 'Hat parts')
    bp, d = u.load_asset(CAT), u.load_asset(B + 'Customise/DA_Looks')
    tips = dict(PartHat='The hat this part belongs to: its place in Hats', PartPivot='Where the part\'s origin sits, cm from the ball\'s centre (Unreal axes: Blender\'s y is negated)',
                PartKind='0 SPIN, 1 SWAY, 2 FLAP, 3 BOB, 4 POP', PartAxis='Unit axis it turns about or slides along (not used by SWAY)',
                PartAmount='Most degrees either way; cm for BOB and for a POP that slides', PartSpeed='SPIN degrees/s at rest, SWAY stiffness, FLAP and BOB beats/s at rest',
                PartSlide='POP only: slide along the axis in place of turning', Faces='Face sheets, 3 x 2 cells; index 0 is no face', Trails='Materials for BP_Character.StreakCard; index 0 is WIND')
    for k, v in tips.items(): lib.set_blueprint_variable_tooltip(bp, k, v)
    lib.compile_blueprint(bp)
    first = dict(FaceNames=['NO FACE'], ExtraNames=['NO EXTRA'], TrailNames=['WIND'], Faces=[None], FaceIcons=[None], Extras=[None], ExtraIcons=[None], TrailIcons=[None],
                 Trails=[u.load_asset(B + 'Effects/Ball/M_BoostStreaks')])
    for k, v in first.items():
        if not len(d.get_editor_property(k)): d.set_editor_property(k, v)
    three = dict(LookFace='int', LookExtra='int', LookTrail='int')
    new += add_vars(PS, three, net=True) + add_vars(SAVE, three)
    return dict(new=new, saved=[E.save_asset(x, False) for x in (CAT, B + 'Customise/DA_Looks', PS, SAVE)], look={k: len(d.get_editor_property(k)) for k in first})


SRC = P + 'Tools/customise_wear/'
MGS, LOBBY, CUS = B + 'Minigames/Core/BP_Minigame_GS', B + 'Lobby/BP_Lobby_PC', B + 'Customise/WBP_Customise'
BGS, DIE, SP, LR = B + 'Board/Core/BP_Board_GS', B + 'Board/Core/BP_BoardDie', B + 'Minigames/ShadeParade/BP_SP_Ball', B + 'Minigames/LightningRod/BP_LR_Ball'
TOKENS = {'@MGS.': MGS + '.', '@LOBBY.': LOBBY + '.', '@CUS.': CUS + '.', '@CAT.': CAT + '.', '@LOOK.': LOOK + '.', '@PS.': PS + '.', '@SAVE.': SAVE + '.', '@CHAR.': CHAR + '.', '@WEAR.': WEAR + '.', '@STUDIO.': STUDIO + '.', '@STAGE.': STAGE + '.',
          '(@K': '(`KismetMathLibrary.', '(@A': '(`KismetArrayLibrary.Array_', '(@S': '(`KismetSystemLibrary.'}


def source(name):
    """A graph source with its short names written out: `@CAT.Hats`, (@KFMin` ...), (@ALength` ...), (@SIsValid` ...)."""
    return tok(open(SRC + name + '.bp', encoding='utf-8').read())


def tok(t):
    for k, v in TOKENS.items(): t = t.replace(k, v)
    return t


def entries(t):
    """A graph's text by event or function name."""
    return {re.match(r'\((?:event|fn|macro) `([^`]+)`', e).group(1): e.strip() for e in re.split(r'\n(?=\((?:event|fn|macro) )', t.strip())}


def bare(e): return '\n'.join(x for x in e.splitlines() if not x.strip().startswith(';'))


def risky(e):
    """An if ... elif with more steps after it: Read may print those steps in the wrong place, so writing them back could change what runs."""
    L = [(len(x) - len(x.lstrip()), x.strip()) for x in e.splitlines()]
    for i, (k, x) in enumerate(L):
        if x.startswith('(elif'):
            after = next((n for n in L[i + 1:] if n[0] < k), None)
            if after and after[0] == k - 2 and not after[1].startswith(('(else', '(elif', ';')): return True
    return False


async def write(path, text):
    """Writes the entries in text and compiles. A Write drops the comments of every event it isn't given, so those that have some go
    along unchanged; the few it isn't safe to write back (risky) are named in what this returns, as are the tool's own warnings."""
    was, mine = entries((await call_tool(DSL + '.Read', assetPath=path))['dsl']), entries(text)
    for f in re.findall(r'\(fn `(\w+)`', text):
        await call_tool(BPT + '.AddFunctionGraph', blueprint={'refPath': path + '.' + path.split('/')[-1]}, graphName=f)
    along = {k: e for k, e in was.items() if k not in mine and e.startswith('(event') and bare(e) != e}
    unsafe = ['comments lost in ' + k for k, e in along.items() if risky(e)]
    r = await call_tool(DSL + '.Write', assetPath=path, dsl='\n\n'.join([text.strip()] + [e for e in along.values() if not risky(e)]))
    await compiled(path)
    now = entries((await call_tool(DSL + '.Read', assetPath=path))['dsl'])
    changed = [k for k, e in was.items() if k not in mine and bare(now.get(k, '')) != bare(e)]
    assert not changed, (path, changed)
    return unsafe + [w for w in r['warnings'] if 'not in the written text' not in w]


async def compiled(path):
    ref = {'refPath': path + '.' + path.split('/')[-1]}
    if path.split('/')[-1].startswith('WBP'): await call_tool('UMGEditor.WidgetBlueprintEditorSubsystem.CompileWidgetBlueprint', widgetBlueprint=ref)
    else: await call_tool(BPT + '.CompileBlueprint', blueprint=ref)


async def wear():
    if not E.does_asset_exist(WEAR):
        f = u.BlueprintFactory(); f.set_editor_property('parent_class', u.SceneComponent)
        u.AssetToolsHelpers.get_asset_tools().create_asset('BP_BallWear', B + 'Customise', u.Blueprint, f)
    MESH, MID = u.StaticMeshComponent, u.MaterialInstanceDynamic
    new = add_vars(WEAR, dict(Ball=MESH, Hat=MESH, Face=MESH, Extra=MESH, Made=MESH, Movers=[MESH], FaceMID=MID, Skin=u.MaterialInterface, Rows=['int'], Phase=['real'], Sway=['vector'],
                              SwayVel=['vector'], DataAt=['int'], DataIs=['real'], DataI='int', Trim='int', WornFace='int', WornExtra='int', StencilId='int', Mood='int', Cell='int', CellShown='int'), 'Worn')
    new += add_vars(WEAR, dict(bAlive='bool', bFed='bool', bIdle='bool', bBoost='bool', bHappy='bool', bAir='bool', bBallOn='bool', bHatOn='bool', bStencil='bool', Vel='vector', LastVel='vector', LastLoc='vector',
                               Shove='vector', Wind='vector', Aim='vector', Kick='vector', **{k: 'real' for k in ('Dt', 'Pace', 'Rest', 'HeadYaw', 'HeadPitch', 'Beat', 'Wave', 'NextBlink', 'BlinkUntil', 'MoodUntil', 'PopAt', 'NextPop', 'LastYaw', 'FaceYaw', 'Turning')}), 'Motion')
    warn = await write(LOOK, source('BFL_Look')) + await write(WEAR, source('BP_BallWear'))
    d = u.get_default_object(u.load_object(None, WEAR + '.BP_BallWear_C'))
    d.set_editor_property('PopAt', -10.0)
    t = d.get_editor_property('primary_component_tick')
    for k, v in dict(start_with_tick_enabled=False, tick_group=u.TickingGroup.TG_POST_PHYSICS).items():
        t.set_editor_property(k, v)
    d.set_editor_property('primary_component_tick', t)
    await compiled(WEAR)
    return dict(new=len(new), warn=warn, tick=str(d.get_editor_property('primary_component_tick')), pop=d.get_editor_property('PopAt'), saved=(E.save_asset(LOOK, False), E.save_asset(WEAR, False)))


def add_part(path, name, cls, beside):
    """Adds a component next to another one: same parent, same place."""
    have, bp = parts_of(path), u.load_asset(path)
    if name in have: return have[name][1]
    at = sl.get_parent_handle(sub.k2_find_subobject_data_from_handle(have[beside][0]))
    h, fail = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=at, new_class=cls, blueprint_context=bp))
    assert str(fail) == '', str(fail)
    sub.rename_subobject(h, u.Text(name))
    o, like = parts_of(path)[name][1], have[beside][1]
    for k in ('relative_location', 'relative_rotation', 'relative_scale3d'): o.set_editor_property(k, like.get_editor_property(k))
    lib.compile_blueprint(bp)
    return o


def streak_card(path, beside):
    o = add_part(path, 'StreakCard', u.StaticMeshComponent, beside)
    o.set_static_mesh(u.load_asset(B + 'Effects/Ball/SM_StreakCard')); o.set_material(0, u.load_asset(B + 'Effects/Ball/M_BoostStreaks'))
    o.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    for k, v in dict(cast_shadow=False, visible=False, receives_decals=False).items(): o.set_editor_property(k, v)


async def patch(path, event, *swaps, graph='EventGraph/'):
    """(path, event with the swaps made) or None when it has them all. A swap is (old, new[, times]); old must be there exactly that often."""
    t = was = (await call_tool(DSL + '.Read', assetPath=path, scope=graph + event))['dsl']
    for a, b, *n in swaps:
        a, b = tok(a), tok(b)
        if b in t if b else a not in t: continue
        assert t.count(a) == (n or [1])[0], (path, event, t.count(a), a)
        t = t.replace(a, b)
    return None if t == was else (path, t)


CARD, ON_HAT = '(`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.StreakCard`) ', '(`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Hat`) '


def look(cls, who, *names):
    return ' '.join('(`%s.%s` %s)' % (cls, n, who) for n in names)


def call(a, more):
    """A swap that gives a call more arguments; a is the call's end, closing bracket left out."""
    return a + ')', a + ' ' + more + ')'


async def hooks():
    N3 = ('LookFace', 'LookExtra', 'LookTrail')
    W = u.load_object(None, WEAR + '.BP_BallWear_C')
    add_part(CHAR, 'Wear', W, 'Hat'); add_part(STAGE, 'Wear', W, 'Hat'); add_part(STUDIO, 'Wear', W, 'Hat')
    PIECE = B + 'Maps/MainMenu/BP_MenuPiece'
    add_part(PIECE, 'Wear', W, 'Hat'); streak_card(STAGE, 'Ball')
    add_vars(CHAR, dict(LookFace='int', LookExtra='int', LookTrail='int', AppliedTrail='int', bWon='bool', FxSlow='vector'))
    add_vars(STAGE, dict(ColourNow='int', TrimNow='int', TrailNow='int', bTrail='bool', TrailAmt='real'))
    add_vars(PIECE, dict(FaceLook='int', ExtraLook='int'))
    add_vars(SP, dict(WornKey='int'))
    add_vars(CUS, dict(FaceIndex='int', ExtraIndex='int', TrailIndex='int'))
    jobs = []
    # who carries a look
    jobs.append(await patch(PS, 'self.ReceiveCopyProperties', ('(set `@PS.LookHat` _asbp_minigame_ps (`self.LookHat`))',
        '(set `@PS.LookHat` _asbp_minigame_ps (`self.LookHat`))\n' + '\n'.join('  (set `@PS.%s` _asbp_minigame_ps (`self.%s`))' % (n, n) for n in N3))))
    HAT = '(set `@PS.LookHat` _asbp_minigame_ps (@KClamp` Hat 0 (- (@ALength` (`@CAT.Hats` _looks)) 1)))'
    jobs.append(await patch(PC, 'Server_SetLook', ('(Hat :type Integer))', '(Hat :type Integer) (Face :type Integer) (Extra :type Integer) (Trail :type Integer))'),
        (HAT, HAT + ''.join('\n    (set `@PS.Look%s` _asbp_minigame_ps (@KClamp` %s 0 (- (@ALength` (`@CAT.%ss` _looks)) 1)))' % (n, n, n) for n in ('Face', 'Extra', 'Trail')))))
    jobs.append(await patch(PC, 'SendLook', call('(`@SAVE.LookHat` _settings)', look('@SAVE', '_settings', *N3))))
    P_ = '(`@PS.LookHat` _asbp_minigame_ps)'
    CUR = "(`@CUS.%s` (`self.Customise`))"
    jobs.append(await patch(LOBBY, 'OpenCustomise', call('(`@PS.LookPattern` _asbp_minigame_ps) ' + P_, look('@PS', '_asbp_minigame_ps', *N3)),
        ('(set `@CUS.HatIndex` (`self.Customise`) %s)' % P_, '(set `@CUS.HatIndex` (`self.Customise`) %s)' % P_ + ''.join('\n    (set `@CUS.%sIndex` (`self.Customise`) (`@PS.Look%s` _asbp_minigame_ps))' % (n, n) for n in ('Face', 'Extra', 'Trail')))))
    jobs.append(await patch(LOBBY, 'CloseCustomise', call(CUR % 'HatIndex', ' '.join(CUR % n for n in ('FaceIndex', 'ExtraIndex', 'TrailIndex')))))
    SAVED = '(set `@SAVE.LookHat` _settings HatIndex)'
    jobs.append(await patch(LOBBY, 'SaveLook', ('(HatIndex :type Integer))', '(HatIndex :type Integer) (FaceIndex :type Integer) (ExtraIndex :type Integer) (TrailIndex :type Integer))'),
        (SAVED, SAVED + ''.join('\n  (set `@SAVE.Look%s` _settings %sIndex)' % (n, n) for n in ('Face', 'Extra', 'Trail')))))
    MINE = look('self', '', 'FaceIndex', 'ExtraIndex', 'TrailIndex').replace(' )', ')')
    SAVE4 = '(`@LOBBY.SaveLook` (`self.Owner`) (`self.Colour`) (`self.Secondary`) (`self.Pattern`) (`self.HatIndex`)'
    jobs.append(await patch(CUS, 'EquipColour', call(SAVE4, MINE)))
    # the played ball
    jobs.append((CHAR, source('BP_Character')))
    HATP, STR = '    (set `self.LookHat` (`@PS.LookHat` _asbp_minigame_ps))', '(`KismetStringLibrary.Conv_IntToString` (`self.%s`))'
    jobs.append(await patch(CHAR, 'ApplyColour', ('  (if (@SIsValid` _asbp_minigame_ps)', '  (`self.ReadBoostLook`)\n  (if (@SIsValid` _asbp_minigame_ps)'),
        ('    ; lean about the ball\'s centre (where the hat\'s origin is): -pitch tips the top forward, +roll tips it right\n', ''), ('    ; no player (an AI zombie): face where it rolls\n', ''),
        ('    (set `self.LookSecondary` (`@PS.LookSecondary` _asbp_minigame_ps))\n', ''),
        (HATP, HATP + ''.join('\n    (set `self.%s` (`@PS.%s` _asbp_minigame_ps))' % (n, n) for n in N3[:2])),
        (STR % 'LookHat', ' '.join(STR % n for n in ('LookHat',) + N3)),
        ('(`self.LookSecondary`) (`self.LookPattern`) (`self.LookHat`))))', '(`self.LookSecondary`) (`self.LookPattern`) (`self.LookHat`))\n    (`@WEAR.Dress` (`self.Wear`) (`self.Ball`) (`self.Hat`) (`self.LookSecondary`) (`self.LookHat`) (`self.LookFace`) (`self.LookExtra`) true)))')))
    jobs.append(await patch(CHAR, 'self.ReceiveTick', ('  (`self.UpdateHat` DeltaSeconds)\n', '  (`self.UpdateHat` DeltaSeconds)\n  (`self.WearFeed`)\n')))
    jobs.append(await patch(CHAR, 'LaunchCharacter_Multicast', ('200.0) 1300.0) 0.1))\n', '200.0) 1300.0) 0.1))\n    (if (> (@KVSizeXY` LaunchVelocity) 350.0)\n      (`@WEAR.Bump` (`@CHAR.Wear` _asbp_character)))\n')))
    FLOW, SLOT7 = '  (set `self.FxFlow` (@KVInterpTo` (`self.FxFlow`) (`self.GetVelocity`) Dt 9.0))\n', CARD + '7 (/ (@KConv_IntToDouble` (`self.ColorIndex`)) 13.0))'
    jobs.append(await patch(CHAR, 'FxStreaks', (FLOW, FLOW + '  (set `self.FxSlow` (@KVInterpTo` (`self.FxSlow`) (`self.GetVelocity`) Dt 4.5))\n'),
        ('  (if (`self.bFxStreak`)\n', '  (if (`self.bFxStreak`)\n    (`self.TrailLook`)\n'),
        (SLOT7, SLOT7 + ''.join('\n    %s%d (* (.%s (@KClampVectorSize` (`self.FxSlow`) 0.0 1500.0)) 0.15))' % (CARD, 11 + i, c) for i, c in enumerate('xyz')))))
    # rolling dust would cover a trail somebody chose: none while it shows
    jobs.append(await patch(CHAR, 'FxDust', ('(if (and (not _returnvalue) (> _returnvalue_3 420.0))', '(if (and (and (not _returnvalue) (> _returnvalue_3 420.0)) (not (and (`self.bFxStreak`) (> (`self.LookTrail`) 0))))')))
    # the menu's stage, the menu island, the portrait studio
    jobs.append((STAGE, source('BP_CustomiseStage')))
    jobs.append(await patch(STAGE, 'SetLook', ('(HatIndex :type Integer))', '(HatIndex :type Integer) (Face :type Integer) (Extra :type Integer) (Trail :type Integer))'),
        ('Secondary Pattern HatIndex))', 'Secondary Pattern HatIndex)\n  (`SceneComponent.SetVisibility` (`self.Hat`) (> HatIndex 0) false)\n  (`@WEAR.Dress` (`self.Wear`) (`self.Ball`) (`self.Hat`) Secondary HatIndex Face Extra true)\n  (set `self.ColourNow` Colour)\n  (set `self.TrimNow` Secondary)\n  (set `self.TrailNow` Trail))')))
    LEAN = '  ; the hat leans out a little while the ball spins\n'
    jobs.append(await patch(STAGE, 'self.ReceiveTick', (LEAN, '  (`self.TrailTick` DeltaSeconds)\n' + LEAN)))
    jobs.append(await patch(PIECE, 'self.ReceiveBeginPlay', ('(`self.Headwear`)))', '(`self.Headwear`))\n  (`@WEAR.Dress` (`self.Wear`) (`self.Ball`) (`self.Hat`) (`self.Trim`) (`self.Headwear`) (`self.FaceLook`) (`self.ExtraLook`) true))')))
    SEEN = '    (`SceneComponent.SetVisibility` (`self.Hat`) (> HatIndex 0) false)\n'
    CS, CI = '(`KismetStringLibrary.Concat_StrStr` ', '(`KismetStringLibrary.Conv_IntToString` '
    WAS = CS + '"/" ' + CI + 'HatIndex))'
    TURN = '(@KMakeRotator` 0.0 0.0 (@KSelectFloat` 193.0 205.0 (or (> Face 0) (> Extra 0)))) false false)\n'
    jobs.append(await patch(STUDIO, 'Make', ('(HatIndex :type Integer))', '(HatIndex :type Integer) (Face :type Integer) (Extra :type Integer))'),
        (WAS, CS + '"/" ' + CS + CI + 'HatIndex) ' + CS + '"/" ' + CS + CI + 'Face) ' + CS + '"/" ' + CI + 'Extra))))))'),
        (SEEN, SEEN + '    ; a ball with a face or something on it looks nearly at the camera, a plain one a little aside\n    (`SceneComponent.K2_SetRelativeRotation` (`self.Hat`) ' + TURN + '    (`SceneComponent.K2_SetRelativeRotation` (`self.Wear`) ' + TURN
         + '    (`@WEAR.Dress` (`self.Wear`) (`self.Ball`) (`self.Hat`) Secondary HatIndex Face Extra false)\n')))
    for path, event, cls, who, graph in ((B + 'Lobby/WBP_ReadyCard', 'self.Tick', '@PS', '(`self.Player`)', 'EventGraph/'), (B + 'Lobby/WBP_Ready', 'self.Tick', '@PS', '_asbp_minigame_ps', 'EventGraph/'),
                                         (B + 'UI/WBP_MainMenu', 'TickPortrait', '@SAVE', '_settings', ''), (B + 'Board/UI/WBP_BoardHUD', 'DrawCallout', '@PS', '_asbp_board_ps', 'EventGraph/'),
                                         (DIE, 'PaintMini', '@PS', '_asbp_minigame_ps', 'EventGraph/')):
        jobs.append(await patch(path, event, call('(`%s.LookPattern` %s) (`%s.LookHat` %s)' % (cls, who, cls, who), look(cls, who, *N3[:2])), graph=graph))
    PIECE_HAT = '(set `@CHAR.LookHat` _piece (`@PS.LookHat` Player))'
    jobs.append(await patch(BGS, 'SyncLook', (PIECE_HAT, PIECE_HAT + ''.join('\n    (set `@CHAR.%s` _piece (`@PS.%s` Player))' % (n, n) for n in N3))))
    # Shade Parade: the shade tint and the fire take the hat's parts and the extra as they take the hat
    SKIN, ID = '"/Game/BallMania/Minigames/ShadeParade/MI_SP_BallShade.MI_SP_BallShade"', '(@KConv_IntToDouble` (`self.FireId`))'
    ON = '(`PrimitiveComponent.SetRenderCustomDepth` (`self.Hat`) (> (`self.FireAmt`) 0.0))'
    jobs.append(await patch(SP, 'self.ReceiveBeginPlay', (ON_HAT + '14 ' + ID + ')', ON_HAT + '14 ' + ID + ')\n  (`@WEAR.Overlay` (`self.Wear`) ' + SKIN + ')\n  (`@WEAR.Data` (`self.Wear`) 6 _returnvalue)\n  (`@WEAR.Data` (`self.Wear`) 14 ' + ID + ')')))
    TOP = '(.z (`SceneComponent.K2_GetComponentLocation` (`self.HatPivot`)))) 1.0)))'
    CROWNED = tok('@WEAR.Reach') in (await call_tool(DSL + '.Read', assetPath=SP, scope='EventGraph/CrownLook'))['dsl']      # Read moves the bind, so the swap can't tell
    jobs.append(await patch(SP, 'CrownLook', *(() if CROWNED else ((TOP, TOP + '\n        (bind (_high _wide) (`@WEAR.Reach` (`self.Wear`)))\n        (set `self.CrownZ` (@KFMax` (`self.CrownZ`) (+ _high 1.0)))'),)), ('  (if (< Clock (`self.DizzyUntil`))\n', '  (if (< Clock (`self.DizzyUntil`))\n    (`@WEAR.SetMood` (`self.Wear`) 5 0.15)\n')))
    HATNOW, WORN = '(@KSelectInt` (`self.LookHat`) 0 (`SceneComponent.IsVisible` (`self.Hat`)))', '(`self.WornKey`)'
    jobs.append((SP, source('BP_SP_Ball')))
    SIZE = lambda card: [(card + '15 (/ (.z _max) 25.0))', card + '15 (/ _high 25.0))'), (card + '16 (/ (@KFMax` (@KFMax` (.x _max) (.y _max)) (- (@KFMin` (.x _min) (.y _min)))) 25.0))', card + '16 (/ _wide 25.0))')]
    BOUNDS = '  (bind (_min _max) (`StaticMeshComponent.GetLocalBounds` (`self.Hat`)))\n'
    FCARD, XCARD = CARD.replace('StreakCard', 'FireCard'), CARD.replace('StreakCard', 'FxCard')
    jobs.append(await patch(SP, 'FireLook', (BOUNDS, ''), (ON, ON + '\n    (`@WEAR.Outline` (`self.Wear`) (`self.FireId`) (> (`self.FireAmt`) 0.0))'),
        (ON_HAT + '5 (`self.FireAmt`))', ON_HAT + '5 (`self.FireAmt`))\n    (`@WEAR.Data` (`self.Wear`) 5 (`self.FireAmt`))'),
        ('  (if (!= ' + HATNOW + ' (`self.FireHat`))\n    (set `self.FireHat` ' + HATNOW + ')\n', '  (`self.FindWorn`)\n  (if (!= (`self.WornKey`) (`self.FireHat`))\n    (set `self.FireHat` (`self.WornKey`))\n    (bind (_high _wide) (`@WEAR.Reach` (`self.Wear`)))\n    (`@WEAR.Data` (`self.Wear`) 7 (@KConv_IntToDouble` (`self.FireHat`)))\n'),
        *SIZE(FCARD)))
    # Lightning Rod: the electricity too, and a struck ball is dizzy
    LON = '(`PrimitiveComponent.SetRenderCustomDepth` (`self.Hat`) _returnvalue_2)'
    jobs.append((LR, source('BP_LR_Ball')))
    jobs.append(await patch(LR, 'FxLook', (LON, LON + '\n    (`@WEAR.Outline` (`self.Wear`) (`self.FxId`) _returnvalue_2)')))
    STUN = '(`self.ApplyStun` (< _returnvalue_2 (`self.StunUntil`)))'
    jobs.append(await patch(LR, 'self.ReceiveTick', (STUN, STUN + '\n    (if (< _returnvalue_2 (`self.StunUntil`))\n      (`@WEAR.SetMood` (`self.Wear`) 5 0.15))')))
    # Rock Paper Stampede paints its own look, so only the trail is read there
    GS_ = '  (bind (_asbp_rps_gs _bsuccess) (cast `/Game/BallMania/Minigames/RockPaperStampede/BP_RPS_GS` (`GameplayStatics.GetGameState`) :!pure true))\n'
    jobs.append(await patch(B + 'Minigames/RockPaperStampede/BP_RPS_Ball', 'self.ApplyColour', (GS_, GS_ + '  (`self.ReadBoostLook`)\n')))
    todo = {}
    for j in jobs:
        if j: todo.setdefault(j[0], []).append(j[1].strip())
    order = [PS, PC, CHAR, STAGE, PIECE, STUDIO, LOBBY, CUS]
    out = {}
    for path in sorted(todo, key=lambda p: order.index(p) if p in order else 99):
        out[path.split('/')[-1]] = (await write(path, '\n\n'.join(todo[path])), E.save_asset(path, False))
    return out


# how badly each hat fits, 0 to 1, in DA_Looks' order; a hat past the end of the list gets 0.4
LOOSE = [.3, .5, .6, .35, .5, .25, .6, .7, .4, .35, .5, .6, .85, .55, .6, .6, .95, .5, .8, .7, .6, .45, .6, .8, .8, .5,
         .5, .35, .9, .95, .5, .7, .5, .35, .5, .8, .5, .6, 1.0]


async def head():
    add_vars(CAT, dict(HatLoose=['real']), 'Hat parts')
    lib.set_blueprint_variable_tooltip(u.load_asset(CAT), 'HatLoose', 'How far behind the head each hat runs and swings, 0 tight to 1 loose; same order as Hats')
    lib.compile_blueprint(u.load_asset(CAT))
    d = u.load_asset(B + 'Customise/DA_Looks')
    if len(d.get_editor_property('HatLoose')) < len(LOOSE): d.set_editor_property('HatLoose', LOOSE)
    add_vars(CHAR, dict(bHeadOn='bool', bDanger='bool', Watched=u.Actor, HeadView='rotator', **{k: 'real' for k in (
        'AimYaw', 'AimPitch', 'LastAimYaw', 'LastAimPitch', 'HeadBase', 'HeadAimYaw', 'HeadAimPitch', 'HeadYawNow', 'HeadPitchNow', 'StillFor', 'SpinSum', 'SpinUntil', 'HatYawVel', 'HatStiff',
        'HatLooseNow', 'HatNod', 'HeadPushX', 'HeadPushY', 'HeadViewYaw', 'HeadViewPitch', 'HeadOffYaw', 'HeadOffPitch', 'HeadOffAt', 'HeadSentAt', 'HeadSentYaw', 'HeadSentPitch',
        'WatchNext', 'WatchReach', 'WatchTurn', 'WatchWeight', 'WatchMost')}), 'Head')
    add_vars(CHAR, dict(HeadPitch='real'), 'Head', net=True)
    add_vars(CHAR, dict(BrdUntil='real', BrdYaw='real', BrdPitch='real', bBrdOn='bool'), 'Head')      # fed by the board's BP_BoardLife
    t = (await call_tool(DSL + '.Read', assetPath=CHAR, scope='EventGraph/UpdateHat'))['dsl']
    if 'self.HeadAim' not in t:
        a, b = t.index('  (if (`self.HasAuthority`)'), t.index('  (set `self.HatTiltVel`')
        t = t[:a] + '  (`self.HeadAim` _returnvalue_3)\n  (`self.HatSwing` _returnvalue_3)\n' + t[b:]
        t = t.replace('  (bind _returnvalue_2 (`self.GetController` self))\n', '')
        NOD = tok('(* (.x (@KConv_Vector2DToVector` (`self.HatTilt`))) -1.0)')
        assert t.count(NOD) == 1, t.count(NOD)
        t = t.replace(NOD, '(+ ' + NOD + ' (* 0.6 (`self.HatNod`)))')
    warn = await write(CHAR, source('Head') + '\n\n' + source('BP_Character') + '\n\n' + t)
    net = []
    for n in range(200):                                    # the DSL doesn't carry replication
        node = u.find_object(None, '%s.BP_Character:EventGraph.K2Node_CustomEvent_%d' % (CHAR, n))
        info = await call_tool(BPT + '.GetNodeInfos', nodes=[{'refPath': node.get_path_name()}]) if node else None
        rows = info['returnValue'] if isinstance(info, dict) else info
        if rows and rows[0]['reference'] == 'entry Custom|Server_Head':
            await call_tool(BPT + '.SetEventReplication', eventNode={'refPath': node.get_path_name()}, replication='RunOnServer', bReliable=False)
            net.append(str(await call_tool(BPT + '.GetEventReplication', eventNode={'refPath': node.get_path_name()})))
    await compiled(CHAR)
    # what faces watch: the bull, the cookie jar, and whoever holds the bomb
    out = []
    for p in (B + 'Minigames/RedRagRodeo/BP_RRR_Bull', B + 'Board/Core/BP_BoardJar'):
        cdo = u.get_default_object(u.load_object(None, p + '.' + p.split('/')[-1] + '_C'))
        tags = [str(x) for x in cdo.get_editor_property('tags')]
        if 'FaceWatch' not in tags:
            cdo.set_editor_property('tags', tags + ['FaceWatch']); await compiled(p)
            cdo = u.get_default_object(u.load_object(None, p + '.' + p.split('/')[-1] + '_C'))
        out.append((p.split('/')[-1], [str(x) for x in cdo.get_editor_property('tags')], E.save_asset(p, False)))
    HOT, WAS = B + 'Minigames/HotCookie/BP_HotCookie_Ball', '    (set `self.HotApplied` (`self.Hot`))\n'
    j = await patch(HOT, 'HotVisual', (WAS, WAS + '    ; every other ball\'s face watches the holder (BP_Character.FindWatch)\n    (@ARemoveItem` (`Actor.Tags` self) "FaceWatch")\n    (if (`self.Hot`)\n      (@AAdd` (`Actor.Tags` self) "FaceWatch"))\n'))
    if j and 'FaceWatch' in j[1]: warn += await write(*j)
    return dict(warn=warn, net=net, tags=out, saved=[E.save_asset(p, False) for p in (CAT, B + 'Customise/DA_Looks', CHAR, HOT)])


UMG = 'UMGEditor.WidgetBlueprintEditorSubsystem.'


async def widgets(path):
    ref = {'refPath': path + '.' + path.split('/')[-1]}
    return ref, {o.get_name(): o for o in (u.find_object(None, w['widget']['refPath']) for w in (await call_tool(UMG + 'GetWidgets', widgetBlueprint=ref))['widgets']) if o}


async def menu():
    """Six tabs of equal width, a picture on each: words would not fit, and the card's title names the open tab."""
    ref, w = await widgets(CUS)
    for i in range(3, 6):
        if 'Tab%d' % i in w: continue
        await call_tool(UMG + 'CreateAndAddWidget', widgetBlueprint=ref, widgetClass=u.load_class(None, B + 'UI/Widgets/WBP_Pill.WBP_Pill_C'), widgetDisplayName='Tab%d' % i, parentWidget=w['TabRow'])
        pill = (await widgets(CUS))[1]['Tab%d' % i]
        await call_tool(UMG + 'ToggleWidgetAsVariable', widgetBlueprint=ref, widget={'refPath': pill.get_path_name()}, bIsVariable=True)
        # a pill's content has no slot of its own to centre it with, so the picture sits in a box, as in the first three tabs
        r = await call_tool(UMG + 'SetNamedSlotContent', widgetBlueprint=ref, slotName='Content', widgetClass=u.VerticalBox, widgetName='TabCol%d' % i, hostWidget=pill)
        r = await call_tool(UMG + 'CreateAndAddWidget', widgetBlueprint=ref, widgetClass=u.Image, widgetDisplayName='TabIcon%d' % i, parentWidget=u.find_object(None, r['widget']['refPath']))
        await call_tool(UMG + 'ToggleWidgetAsVariable', widgetBlueprint=ref, widget=r['widget'], bIsVariable=True)
    ref, w = await widgets(CUS)
    for i, tilt in enumerate((-2.0, 1.5, -1.0, 1.5, -1.5, 1.0)):
        pill, icon = w['Tab%d' % i], w['TabIcon%d' % i]
        for k in ('Colour', 'CornerRadius'): pill.set_editor_property(k, w['Tab1'].get_editor_property(k))
        pill.set_editor_property('ContentPadding', u.Margin(6, 6, 6, 8))
        pill.set_editor_property('visibility', u.SlateVisibility.VISIBLE)
        t = pill.get_editor_property('render_transform'); t.angle = tilt; pill.set_editor_property('render_transform', t)
        slot, size = pill.get_editor_property('slot'), u.SlateChildSize()
        size.set_editor_property('size_rule', u.SlateSizeRule.FILL); size.set_editor_property('value', 1.0)
        for k, v in dict(size=size, padding=u.Margin(0, 0, 0 if i == 5 else 5, 0), vertical_alignment=u.VerticalAlignment.V_ALIGN_BOTTOM).items(): slot.set_editor_property(k, v)
        b = icon.get_editor_property('brush'); b.set_editor_property('image_size', u.Vector2D(56, 56)); icon.set_editor_property('brush', b)
        icon.get_editor_property('slot').set_editor_property('horizontal_alignment', u.HorizontalAlignment.H_ALIGN_CENTER)
    row = w['TabRow'].get_editor_property('slot'); pad = row.get_editor_property('padding')
    row.set_editor_property('padding', u.Margin(16, pad.top, 16, pad.bottom))
    await compiled(CUS)
    WAS = '(@KSelectInt` 16 (@KSelectInt` (@ALength` _patterns) (@ALength` (`@CAT.Hats` _looks)) (== (`self.Tab`) 1)) (== (`self.Tab`) 0))'
    COUNT = '(`|GetArrayItem` (`|MakeArray` (@ALength` _colours) (@ALength` _patterns) ' + ' '.join('(@ALength` (`@CAT.%s` _looks))' % k for k in ('Hats', 'Faces', 'Extras', 'Trails')) + ') (`self.Tab`))'
    TAB = '  (`self.StyleTab` (`self.Tab%d`) (`self.TabText%d`) (== (`self.Tab`) %d))\n'
    ICON = '(`Image.SetBrushFromTexture` (`self.TabIcon2`) (`|GetArrayItem` (`@CAT.HatIcons` _looks) (@KMax` (`self.HatIndex`) 1)) false)\n  (`Image.SetDesiredSizeOverride` (`self.TabIcon2`) (@KMakeVector2D` 64.0 64.0))'
    PICS = '\n  '.join('(`self.TabPicture` (`self.TabIcon%d`) (`|GetArrayItem` (`@CAT.%sIcons` _looks) %s))' % (i, k, '(@KMax` (`self.%sIndex`) 1)' % k if i < 5 else '(`self.TrailIndex`)') for i, k in enumerate(('Hat', 'Face', 'Extra', 'Trail'), 2))
    # one tile for every entry of the longest list
    LIST = '(for _array_element (`|MakeArray` 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15)\n'
    LONG = '(@ALength` (`@CAT.%s` (`@LOOK.Catalog`)))'
    MOST = '(@KMax` %s (@KMax` (@KMax` %s %s) (@KMax` (@KMax` %s %s) %s)))' % tuple(LONG % k for k in ('Colours', 'Patterns', 'Hats', 'Faces', 'Extras', 'Trails'))
    HIT = '  (if (`self.OverWidget` (`self.Tab%d`) _returnvalue)\n    (`self.SetTab` %d))\n'
    jobs = [await patch(CUS, 'Refresh', (WAS, COUNT), ('(`|MakeArray` "COLOUR" "PATTERN" "HAT")', '(`|MakeArray` "COLOUR" "PATTERN" "HAT" "FACE" "EXTRA" "BOOST TRAIL")'),
                        (''.join(TAB % (i, i, i) for i in range(3)), ''.join('  (`self.StyleTab` (`self.Tab%d`) (== (`self.Tab`) %d))\n' % (i, i) for i in range(6))), (ICON, PICS)),
            None if tok(MOST) in (await call_tool(DSL + '.Read', assetPath=CUS, scope='EventGraph/self.Construct'))['dsl'] else await patch(CUS, 'self.Construct', (LIST, '(for _array_element (range ' + MOST + ')\n')),
            await patch(CUS, 'HandleKey', ('(mod (+ (`self.Tab`) 1) 3)', '(mod (+ (`self.Tab`) 1) 6)'), ('(mod (+ (`self.Tab`) 2) 3)', '(mod (+ (`self.Tab`) 5) 6)'), graph=''),
            await patch(CUS, 'OnMouseButtonDown', (HIT % (2, 2), ''.join(HIT % (i, i) for i in range(2, 6))),
                        # a chip says which colour the next click sets: on the way to it the mouse has crossed other tiles
                        ('    (`self.EquipColour` (`self.Sel`)))\n', '    (set `self.bPreviewTrim` false)\n    (set `self.FlashMain` (+ (`GameplayStatics.GetTimeSeconds`) 0.25)))\n'),
                        ('    (`self.EquipColour` (`self.Sel`) true))\n', '    (set `self.bPreviewTrim` true)\n    (set `self.FlashTrim` (+ (`GameplayStatics.GetTimeSeconds`) 0.25)))\n'),
                        # a right click is trim once; the next left click is the main colour again
                        ('        (`self.EquipColour` (`self.LoopI`) true)\n', '        (`self.EquipColour` (`self.LoopI`) true)\n        (set `self.bPreviewTrim` false)\n'), graph=''),
            # pointing never scrolls the list: it would slide another tile under a mouse that stands still (the wheel and the keys scroll)
            await patch(CUS, 'OnMouseMove', ('          (`self.SetSel` (`self.LoopI`)))\n', '          (`self.SetSel` (`self.LoopI`))\n          (set `self.ScrollKey` (+ (* (`self.Tab`) 1000) (`self.LoopI`))))\n'), graph='')]
    warn = await write(CUS, '\n\n'.join([source('WBP_Customise')] + [j[1].strip() for j in jobs if j]))
    ref, w = await widgets(CUS)
    w['GridScroll'].set_editor_property('allow_right_click_drag_scrolling', False)      # it took the right click that sets the trim
    for i in range(3):                                      # the three words: nothing uses them any more
        if 'TabText%d' % i in w: await call_tool(UMG + 'RemoveWidget', widgetBlueprint=ref, widget={'refPath': w['TabText%d' % i].get_path_name()})
    await compiled(CUS)
    return dict(warn=warn, saved=E.save_asset(CUS, False))


STEPS = dict(assets=assets, data=data, wear=wear, hooks=hooks, head=head, menu=menu)
done = {}
for k, f in STEPS.items():
    if not ONLY or k in ONLY: done[k] = await f()
done
