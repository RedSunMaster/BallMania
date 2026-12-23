"""Imports the ButtonIt, RedRagRodeo and RockPaperStampede cards made by Tools/catalogue_renders.py and saves the three textures. Then,
in the editor's memory only, points the definitions at them and gives ButtonIt and RedRagRodeo their text from Tools/help_text.py.
--save saves the three definitions by name as well. UE_MCP_URL set, not playing.
Names on the command line do only those, e.g. new_cards.py GateCrashers --save."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import hud_frame_wire as w
NAMES = [a for a in sys.argv[1:] if not a.startswith('--')] or ['ButtonIt', 'RedRagRodeo', 'RockPaperStampede']
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")).replace("\\", "/")
w.mcp.py("""import unreal as u
R, SAVE, NAMES = %r, %r, %r
out = []
t = {}
exec(open(R + '/Tools/help_text.py', encoding='utf-8').read().split('def apply')[0], t)
for n in NAMES:
    a = u.AssetImportTask()
    for k, v in dict(filename=R + '/Imports/UI/Catalogue/T_Card_%%s.png' %% n, destination_path='/Game/BallMania/UI/Previews', automated=True, replace_existing=True, save=False).items():
        a.set_editor_property(k, v)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([a])
    p = '/Game/BallMania/UI/Previews/T_Card_' + n
    x, like = u.load_asset(p), u.load_asset('/Game/BallMania/UI/Previews/T_Card_Sumo')
    for k in ('lod_group', 'compression_settings', 'mip_gen_settings', 'srgb'):
        x.set_editor_property(k, like.get_editor_property(k))
    out.append((n, x.blueprint_get_size_x(), x.blueprint_get_size_y(), 'saved', u.EditorAssetLibrary.save_asset(p, False)))
    d = u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_' + n)
    d.modify()
    d.set_editor_property('CatalogueArt', x)
    if n != 'RockPaperStampede':
        win, tag, rules, controls = t['TEXT'][n]
        for k, v in (('WinRule', win), ('Tagline', tag), ('HowToPlay', chr(10).join(rules)), ('Controls', controls)):
            d.set_editor_property(k, v)
        out.append(str(d.get_editor_property('HowToPlay')))
    if SAVE:
        out.append(('definition saved', u.EditorAssetLibrary.save_asset(d.get_path_name().split('.')[0], False)))
L = u.EditorLoadingAndSavingUtils
out.append([str(q.get_name()) for q in list(L.get_dirty_content_packages()) + list(L.get_dirty_map_packages())])
open(R + '/Saved/HUD/games/party/cards.txt', 'w').write(chr(10).join(map(str, out)))
""" % (ROOT, "--save" in sys.argv, NAMES))
print(open(ROOT + "/Saved/HUD/games/party/cards.txt").read())
