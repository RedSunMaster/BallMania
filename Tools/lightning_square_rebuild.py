"""Rebuild the Clockwork Square from its Blender script and place it in the open editor (editor open, PIE stopped), about 10 s.
python Tools/lightning_square_rebuild.py"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "mp_test"))
import run
subprocess.run(["G:/Programs/Blender/blender.exe", "--background", "--python", os.path.join(HERE, "blender", "build_kit.py"), "--", "clockwork_square"], check=True, stdout=subprocess.DEVNULL)
SRC = """
import unreal, sys, importlib
for p in ('%(h)s', '%(h)s/blender/assets'):
    if p not in sys.path: sys.path.append(p)
ns = {'call_tool': call_tool, '__name__': 'lr_import'}
exec(compile(open('%(h)s/lightning_rod_import.py', encoding='utf-8').read(), 'lr_import', 'exec'), ns)
await ns['import_square']()
m = importlib.import_module('lightning_square_build'); importlib.reload(m); m.build()
""" % {"h": HERE.replace(os.sep, "/")}
run.rpc("initialize", protocolVersion="2025-03-26", capabilities={}, clientInfo=dict(name="square", version="1"))
r = run.rpc("tools/call", name="call_tool", arguments=dict(toolset_name="editor_toolset.toolsets.python_scripting.PythonScriptingTools", tool_name="execute_python",
            arguments=dict(script=dict(language="Python", content=SRC))))
print(r["result"]["content"][0]["text"])
