# Main menu discs: in PIE on MainMenu, speed time up and capture the orbiting view at several angles,
# plus a close-up of the disc nearest the camera, and log each disc's yaw against the camera's yaw.
# python Tools/mp_test/run.py Tools/mp_test/menu_discs.py   (MainMenu open, PIE stopped)
import math
OUT = 'G:/Documents/Projects/BallMania/Saved/Followup/main_menu_discs/'
os.makedirs(OUT, exist_ok=True)
assert u.EditorLevelLibrary.get_editor_world().get_name() == 'MainMenu'
await start_pie(1, timeout=6)
await asyncio.sleep(2)
w = worlds()[0]
pc = u.GameplayStatics.get_player_controller(w, 0)
u.SystemLibrary.execute_console_command(w, 'slomo 10')
log = []
try:
    for k in range(5):
        if k: await asyncio.sleep(3.2)          # ~67 degrees of orbit at slomo 10
        cm = pc.player_camera_manager
        loc, rot = cm.get_camera_location(), cm.get_camera_rotation()
        discs = u.GameplayStatics.get_all_actors_with_tag(w, 'MenuDisc')
        errs = [abs(((d.get_actor_rotation().yaw - rot.yaw) + 180) % 360 - 180) for d in discs]
        near = min(discs, key=lambda d: (d.get_actor_location() - loc).length())
        cen = [(d.get_actor_location().x, d.get_actor_location().y) for d in discs[:3]]
        p = await shot(w, 'menu_discs_%d' % k, 1600)
        os.replace(p, OUT + 'after_pie_view%d.png' % k)
        nl = near.get_actor_location()
        d = nl - loc
        yaw = math.degrees(math.atan2(d.y, d.x)); pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
        cl = loc + d * 0.62
        r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world={'refPath': w.get_path_name()},
            camera={'location': {'x': cl.x, 'y': cl.y, 'z': cl.z}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0}, 'fOV': 24},
            options={'width': 1200, 'height': 800}, mode='Lit')
        open(OUT + 'after_pie_near%d.png' % k, 'wb').write(base64.b64decode(r['image']['data']))
        log.append(dict(k=k, camyaw=round(rot.yaw, 1), discs=len(discs), max_yaw_err=round(max(errs), 2), centres=[(round(a), round(b)) for a, b in cen]))
finally:
    u.SystemLibrary.execute_console_command(w, 'slomo 1')
    stop_pie(2)
log
