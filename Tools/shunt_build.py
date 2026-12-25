"""Shunt!'s map. Offline: `python Tools/shunt_build.py` prints and checks the plan. In the editor, with that map open and Play stopped:

    exec(open("G:/Documents/Projects/BallMania/Tools/shunt_build.py", encoding="utf-8").read()); build()

The scenery comes from Tools/shunt_layout.json (written by Tools/shunt_layout.py, which also holds the lights). This script adds what the game needs:
walls, start markers, the yard-size switch, the see-through window and the yard's sound. Run it again after any change: it replaces only its own
actors and the template's. The wagons are not in the map; BP_MG_Shunt_GM spawns them.
What it wrote last is kept in Tools/shunt_map_written.json. If anything it would replace has been moved, changed, added or deleted by hand since, it lists
that and stops; build(overwrite=True) goes on and puts the plan back."""
import json, math, os, runpy
from collections import Counter

P = 'G:/Documents/Projects/BallMania/'
SH = '/Game/BallMania/Minigames/Shunt/'; CORE = '/Game/BallMania/Minigames/Core/'; KIT = '/Game/BallMania/Art/Stylised/Kit/'
MAP, TAG, FLOOR = SH + 'Shunt', 'SHU_Generated', 2000
# only these four kinds stop a ball. Everything else, library trees and crates too, has no collision
SOLID = ('SM_Rail_Ground', 'SM_Rail_GroundLarge', 'SM_Rail_BankLong', 'SM_Rail_BankEnd', 'SM_Rail_Buffer')
# BP_MG_Shunt_GM.TwoFrom (7 players) opens the large yard: YardSize below must say the same
YARDS = [('NoExtension', 1800, 500, (0,)), ('Extension', 2400, 1100, (-600, 600))]          # tag, side wall, where the bank starts, tracks
END, SLOPE, CREST = 2400, math.tan(math.radians(15)), 270
WROTE = P + 'Tools/shunt_map_written.json'
TEMPLATE = ('ArenaFloor', 'SM_MilkSheet', 'FallZone', 'BP_FallZone')


def height(y, toe):
    return min(CREST, max(0, abs(y) - toe) * SLOPE)


def plan():
    """(markers, walls): markers are (x, y, z of the marker, yaw, tags); StageBall puts the ball 65 below its marker, resting on the crest.
    walls are (x, y, size x, size y, tags). They carry only the Wall tag: BP_ArenaExtension shows whatever has the plain one, hidden or not"""
    marks, walls = [], []
    for tag, side, toe, _ in YARDS:
        y = side - 150
        for team in (0, 1):
            for x in (1500, 1100, 700):
                for s in (-1, 1):
                    marks.append(((-1 if team == 0 else 1) * x, s * y, height(y, toe) + 92, -90 * s, (tag, 'Team%d' % team)))
        for s in (-1, 1):
            walls.append((0, s * (side + 30), 2 * END + 120, 60, (tag + 'Wall',)))
            walls.append((s * (END + 30), 0, 60, 2 * side + 120, (tag + 'Wall',)))
    return marks, walls


def validate():
    rows = json.load(open(P + 'Tools/shunt_layout.json')); marks, walls = plan(); bad = []
    for tag, side, toe, tracks in YARDS:
        m = [q for q in marks if tag in q[4]]
        for t in (0, 1):
            own = [q for q in m if 'Team%d' % t in q[4]]
            if len(own) != 6 or any((q[0] < 0) != (t == 0) for q in own): bad.append((tag, t, 'markers'))
        if min(math.dist(a[:2], b[:2]) for a in m for b in m if a is not b) < 300: bad.append((tag, 'markers too close'))
        mirrored = {(-q[0], q[1], q[2]) for q in m if 'Team0' in q[4]} == {q[:3] for q in m if 'Team1' in q[4]}
        if not mirrored: bad.append((tag, 'the two sides differ'))
        if any(abs(q[1]) + 25 > side or height(q[1], toe) != CREST and tag == 'NoExtension' for q in m): bad.append((tag, 'marker off the crest'))
        have = [r for r in rows if not r['tags'] or tag in r['tags']]
        banks = sorted((r['y'], r['yaw'] % 360) for r in have if r['mesh'] == 'SM_Rail_BankLong')
        if banks != [(-toe, 180), (toe, 0)]: bad.append((tag, 'banks', banks))
        stops = sorted((r['x'], r['y'], r['over'].get('Beam')) for r in have if r['mesh'] == 'SM_Rail_Buffer')
        if stops != sorted((e * 2190, y, c) for y in tracks for e, c in ((-1, 'RailOrange'), (1, 'RailBlue'))): bad.append((tag, 'buffers', stops))
        # nothing solid but the yard itself between the walls, so a run-up never meets a surprise
        for r in have:
            if r['group'] in ('Buildings', 'Dressing', 'Trees') and abs(r['x']) < END and abs(r['y']) < side: bad.append((tag, r['mesh'], r['x'], r['y'], 'inside the walls'))
        # invisible walls: one on each of the four sides, and only the tag that switches collision alone
        w = [q for q in walls if q[4] == (tag + 'Wall',)]
        if sorted((q[0], q[1]) for q in w) != sorted([(0, side + 30), (0, -side - 30), (END + 30, 0), (-END - 30, 0)]): bad.append((tag, 'walls', w))
    if any(t in ('Extension', 'NoExtension') for q in walls for t in q[4]) or len(walls) != 8: bad.append(('walls that would be drawn', walls))
    # the check for changes by hand, on made-up values
    a = dict(Box=[1, 2, 180.0, 'Oak'], Lamp=[4.0]); bad += [('changed()', b) for b, n in ((a, 0), (dict(Box=[1, 2.001, -180.0, 'Oak'], Lamp=[4]), 0), (dict(Box=[1, 9, 180, 'Oak'], New=[1]), 3), (dict(a, Box=[1, 2, 180, 'Pine']), 1)) if len(changed(a, b)) != n]
    return bad, rows, marks, walls


def changed(was, now):
    """{label: values} as last written and as they are: what differs, one line each"""
    def same(a, b): return a == b if isinstance(a, str) or isinstance(b, str) else abs(a - b) < .05 or abs(abs(a - b) - 360) < .05
    out = [k + ' deleted' for k in was if k not in now] + [k + ' added' for k in now if k not in was]
    return out + ['%s was %s, is %s' % (k, was[k], now[k]) for k in was if k in now and (len(was[k]) != len(now[k]) or not all(map(same, was[k], now[k])))]


def build(overwrite=False):
    import unreal as u
    ed, acts = u.get_editor_subsystem(u.UnrealEditorSubsystem), u.get_editor_subsystem(u.EditorActorSubsystem)
    assert not u.EditorLevelLibrary.get_pie_worlds(False), 'Stop Play first'
    assert ed.get_editor_world().get_path_name().split('.')[0] == MAP, 'Open the Shunt map first'
    bad, rows, marks, walls = validate(); assert not bad, bad
    LAMPS = ('DirectionalLight', 'FillLight', 'ExponentialHeightFog', 'SkyLight')
    marker = u.load_asset(CORE + 'BP_MinigameSpawn').generated_class()

    def replaced(a):
        n = a.get_actor_label()
        return a.actor_has_tag(TAG) or n in TEMPLATE or n == 'SkySphere' or n.startswith('BlockingVolume') or a.get_class() == marker

    def look(a):
        # where an actor is and how it looks, as plain values
        l, r, s = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d(); v = [l.x, l.y, l.z, r.pitch, r.yaw, r.roll, s.x, s.y, s.z]
        for c in a.get_components_by_class(u.StaticMeshComponent): v += [str(c.static_mesh and c.static_mesh.get_name())] + [str(m and m.get_name()) for m in c.get_materials()]
        for c in a.get_components_by_class(u.LightComponentBase): q = c.get_editor_property('light_color'); v += [c.get_editor_property('intensity'), q.r, q.g, q.b]
        for c in a.get_components_by_class(u.ExponentialHeightFogComponent): q = c.get_editor_property('fog_inscattering_luminance'); v += [c.get_editor_property(k) for k in ('fog_density', 'fog_height_falloff', 'start_distance', 'fog_max_opacity')] + [q.r, q.g, q.b]
        for c in a.get_components_by_class(u.AudioComponent): v += [c.get_editor_property('volume_multiplier')]
        return v + ([a.get_editor_property('MinPlayers')] if a.get_actor_label() == 'YardSize' else [])

    def now():
        out = {}
        for a in sorted((a for a in acts.get_all_level_actors() if replaced(a) or a.get_actor_label() in LAMPS), key=lambda a: a.get_name()):
            n = a.get_actor_label()
            while n in out: n += ' (again)'
            out[n] = look(a)
        return out
    if os.path.exists(WROTE): hand = changed(json.load(open(WROTE)), now())
    else: hand = ['no record of the last build in ' + WROTE] if any(a.actor_has_tag(TAG) for a in acts.get_all_level_actors()) else []
    if hand and not overwrite: raise RuntimeError('STOPPED, nothing touched. Changed by hand since the last build: ' + '; '.join(hand) + '. build(overwrite=True) puts the plan back')
    light = runpy.run_path(P + 'Tools/shunt_layout.py')['LIGHT']
    mesh = {r['asset']: u.load_asset(r['asset']) for r in rows}; paint = {n: u.load_asset(KIT + 'MI_Kit_' + n) for r in rows for n in r['over'].values()}
    cube, ball, sky = u.load_asset('/Engine/BasicShapes/Cube'), u.load_asset('/Engine/BasicShapes/Sphere'), u.load_asset(light['Sky']['material'])
    cls = lambda p: u.load_asset(p).generated_class()
    size, window, yard = cls(CORE + 'BP_ArenaExtension'), cls('/Game/BallMania/Effects/SeeThrough/BP_SeeThroughView'), u.load_asset('/Game/BallMania/Audio/S_Rail_Yard')
    missing = [k for k, v in {**mesh, **paint, 'cube': cube, 'sky': sky, 'S_Rail_Yard': yard}.items() if not v]; assert not missing, missing
    for m, a in mesh.items():
        for r in rows:
            if r['asset'] == m: assert all(a.get_material_index(s) >= 0 for s in r['over']), (m, r['over'])
    first = not any(a.actor_has_tag(TAG) for a in acts.get_all_level_actors())
    for a in acts.get_all_level_actors():
        # the first time the template's garden goes too. Later on an SM_ actor without our tag is something put there by hand: it stays
        if replaced(a) or first and isinstance(a, u.StaticMeshActor) and a.get_actor_label().startswith('SM_'): acts.destroy_actor(a)
        elif isinstance(a, u.PlayerStart): a.set_actor_location(u.Vector(-700, 0, FLOOR + 92), False, True)

    def spawn(c, name, x, y, z, yaw=0, tags=(), folder='Yard', pitch=0):
        a = acts.spawn_actor_from_class(c, u.Vector(x, y, FLOOR + z), u.Rotator(0, pitch, yaw))
        a.set_actor_label(name); a.set_folder_path('Shunt/' + folder); a.set_editor_property('tags', [u.Name(t) for t in (*tags, TAG)])
        return a

    def solid(c, on):
        c.set_editor_property('use_default_collision', False)
        if not on: c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION); return
        c.set_collision_profile_name('BlockAll')
    for i, r in enumerate(rows):
        a = spawn(u.StaticMeshActor, '%s_%03d' % (r['mesh'][3:], i), r['x'], r['y'], r['z'], r['yaw'], r['tags'], r['group'], r['pitch'])
        a.set_actor_scale3d(u.Vector(*r['scale'])); c = a.static_mesh_component; c.set_static_mesh(mesh[r['asset']]); solid(c, r['mesh'] in SOLID)
        if r['group'] in ('Grass', 'Vista') or r['mesh'].startswith(('SM_Rail_Land', 'SM_Rail_Ground')): c.set_editor_property('cast_shadow', False)
        for slot, name in r['over'].items(): c.set_material(c.get_material_index(slot), paint[name])
    for i, (x, y, dx, dy, tags) in enumerate(walls):
        a = spawn(u.StaticMeshActor, '%s_%d' % (tags[0], i), x, y, 400, 0, tags, 'Walls'); a.set_actor_scale3d(u.Vector(dx / 100, dy / 100, 12)); a.set_actor_hidden_in_game(True)
        c = a.static_mesh_component; c.set_static_mesh(cube); c.set_editor_property('cast_shadow', False); solid(c, True)
        c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE); c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN, u.CollisionResponseType.ECR_BLOCK)
    for i, (x, y, z, yaw, tags) in enumerate(marks): spawn(marker, 'Start_%s_%s_%02d' % (*tags, i), x, y, z, yaw, tags, 'Starts')
    spawn(size, 'YardSize', 0, 0, 0).set_editor_property('MinPlayers', 7)
    spawn(window, 'SeeThroughView', 0, 0, 0)
    s = spawn(u.AmbientSound, 'YardSound', 0, 0, 300).get_component_by_class(u.AudioComponent); s.set_sound(yard); s.set_editor_property('volume_multiplier', .3)
    a = spawn(u.StaticMeshActor, 'Sky', 0, 0, -100, folder='Lighting'); a.set_actor_scale3d(u.Vector(800, 800, 800)); c = a.static_mesh_component
    c.set_static_mesh(ball); c.set_material(0, sky); c.set_editor_property('cast_shadow', False); solid(c, False)

    def lamp(label, klass, comp):
        a = next((q for q in acts.get_all_level_actors() if q.get_actor_label() == label or (klass is not u.DirectionalLight and isinstance(q, klass))), None)
        if not a: a = spawn(klass, label, 0, 0, 1300, folder='Lighting')
        return a, a.get_component_by_class(comp)
    for name in ('DirectionalLight', 'FillLight'):
        v = light[name]; a, c = lamp(name, u.DirectionalLight, u.DirectionalLightComponent); a.set_actor_rotation(u.Rotator(0, v['pitch'], v['yaw']), False); c.set_intensity(v['intensity']); c.set_light_color(u.LinearColor(*v['colour'], 1))
        if name == 'FillLight': c.set_cast_shadows(False)
    v = light['ExponentialHeightFog']; a, c = lamp('ExponentialHeightFog', u.ExponentialHeightFog, u.ExponentialHeightFogComponent); a.set_actor_location(u.Vector(0, 0, FLOOR + v['z']), False, True)
    for k, q in dict(density='fog_density', falloff='fog_height_falloff', start='start_distance', opacity='fog_max_opacity').items(): c.set_editor_property(q, v[k])
    c.set_editor_property('fog_inscattering_luminance', u.LinearColor(*v['colour'], 1))
    v = light['SkyLight']; a, c = lamp('SkyLight', u.SkyLight, u.SkyLightComponent); c.set_mobility(u.ComponentMobility.MOVABLE); c.set_editor_property('real_time_capture', False); c.set_intensity(v['intensity']); c.set_light_color(u.LinearColor(*v['colour'], 1)); c.recapture_sky()
    settings, mode = ed.get_editor_world().get_world_settings(), cls(SH + 'BP_MG_Shunt_GM')          # new_minigame sets it too, but it may have stopped half-way
    if settings.get_editor_property('default_game_mode') != mode: settings.set_editor_property('default_game_mode', mode)
    ok = u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level(); assert ok, 'the map was not saved'
    json.dump(now(), open(WROTE, 'w'), indent=0)
    mine = [q for q in acts.get_all_level_actors() if q.actor_has_tag(TAG)]; left = [q.get_actor_label() for q in acts.get_all_level_actors() if not q.actor_has_tag(TAG)]
    return dict(actors=len(mine), expected=len(rows) + len(walls) + len(marks) + 4, not_ours=left)


if __name__ == '__main__' and 'unreal' not in __import__('sys').modules:
    bad, rows, marks, walls = validate()
    print('props', len(rows), dict(Counter(r['group'] for r in rows))); print('solid', dict(Counter(r['mesh'] for r in rows if r['mesh'] in SOLID))); print('markers', len(marks), 'walls', len(walls)); print('PROBLEMS', bad or 'none')
    raise SystemExit(bool(bad))
