"""Apply only board-related events to shared widgets in the editor after the board graphs."""
import unreal
import os

def die_badge():
    """A single tintable UI material. The same five pips work on both awards."""
    folder = '/Game/BallMania/Board/Materials'
    path = folder + '/M_DieBadge'
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.load_asset(path)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        'M_DieBadge',folder,unreal.Material,unreal.MaterialFactoryNew())
    mat.set_editor_property('material_domain',unreal.MaterialDomain.MD_UI)
    mel = unreal.MaterialEditingLibrary
    uv = mel.create_material_expression(mat,unreal.MaterialExpressionTextureCoordinate,-600,0)
    ink = mel.create_material_expression(mat,unreal.MaterialExpressionCustom,-350,0)
    pin = unreal.CustomInput()
    pin.set_editor_property('input_name','Coord')
    ink.set_editor_property('inputs',[pin])
    ink.set_editor_property('code',"""
        float2 p = abs(Coord - 0.5);
        float dots = min(length(p), length(p - 0.25));
        float border = 0.46 - max(p.x,p.y);
        return smoothstep(0.06, 0.11, dots) * smoothstep(0.0,0.04,border);
    """)
    assert mel.connect_material_expressions(uv,'',ink,'Coord')
    assert mel.connect_material_property(ink,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat,False)
    return mat


async def board_results(only=None):
    assert not unreal.EditorLevelLibrary.get_pie_worlds(False)
    done = []
    for folder,name in [('UI','WBP_ResultRow'),('UI','WBP_MinigameHUD'),('Lobby','WBP_HostMenu')]:
        if only and name not in only:
            continue
        path = '/Game/BallMania/'+folder+'/'+name
        bp = unreal.load_asset(path)
        if name == 'WBP_ResultRow':
            material = die_badge()
            tool = 'BlueprintToolsets.BlueprintToolset.'
            ref = {'refPath':bp.get_path_name()}
            variables = await call_tool(tool+'ListVariables',blueprint=ref)
            if 'DieBadge' not in str(variables):
                await call_tool(tool+'AddVariable',blueprint=ref,variableName='DieBadge',
                                typeName='MaterialInterface Object Reference',options={})
                unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            unreal.get_default_object(bp.generated_class()).set_editor_property('DieBadge',material)
        with open(os.path.join(unreal.Paths.project_dir(),'Tools/board/shared',name+'.bp'),encoding='utf8') as f:
            await call_tool('BlueprintToolsets.BlueprintDslToolset.Write',assetPath=bp.get_path_name(),dsl=f.read())
        result = await call_tool('UMGEditor.WidgetBlueprintEditorSubsystem.CompileWidgetBlueprint',widgetBlueprint={'refPath':bp.get_path_name()})
        assert result, name
        unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
        done.append(name)
    return done


async def race_defaults():
    """Apply the board-specific menu and start events after setup() adds the GI fields."""
    assert not unreal.EditorLevelLibrary.get_pie_worlds(False)
    for folder, name in [('Lobby', 'WBP_HostMenu'), ('Lobby', 'BP_Lobby_GM'), ('UI', 'WBP_DevMenu')]:
        bp = unreal.load_asset('/Game/BallMania/' + folder + '/' + name)
        ref = {'refPath': bp.get_path_name()}
        with open(os.path.join(unreal.Paths.project_dir(), 'Tools/board/shared', name + '_race.bp'), encoding='utf8') as src:
            await call_tool('BlueprintToolsets.BlueprintDslToolset.Write', assetPath=bp.get_path_name(), dsl=src.read())
        if name.startswith('WBP'):
            await call_tool('UMGEditor.WidgetBlueprintEditorSubsystem.CompileWidgetBlueprint', widgetBlueprint=ref)
        else:
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
