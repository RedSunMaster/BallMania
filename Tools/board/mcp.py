"""Talk to the editor's MCP server from a terminal (editor open, not playing).

    python Tools/board/mcp.py read /Game/BallMania/Board/Core/BP_Board_GM        # print a Blueprint's DSL
    python Tools/board/mcp.py write /Game/BallMania/Board/Core/BP_Board_GM file.bp  # upsert DSL, then compile
    python Tools/board/mcp.py py script.py                                       # run editor Python, print output
    python Tools/board/mcp.py look out.png ex ey ez tx ty tz [fov]               # capture the editor world
"""
import json
import os
import sys
import time

import requests

URL = os.environ.get("UE_MCP_URL", "http://127.0.0.1:8000/mcp")    # a second editor: UE_MCP_URL=http://127.0.0.1:8001/mcp
HEAD = {"Accept": "application/json, text/event-stream"}


def rpc(method, **params):
    r = requests.post(URL, headers=HEAD, timeout=1800, json=dict(jsonrpc="2.0", id=1, method=method, params=params))
    if "Mcp-Session-Id" in r.headers:
        HEAD["Mcp-Session-Id"] = r.headers["Mcp-Session-Id"]
    return r.json()


rpc("initialize", protocolVersion="2025-03-26", capabilities={}, clientInfo=dict(name="ue", version="1"))


def call(ts, tool, **a):
    for _ in range(60):          # an autosave blocks the tools for a moment; the reply says the call made no changes, so ask again
        r = rpc("tools/call", name="call_tool", arguments=dict(toolset_name=ts, tool_name=tool, arguments=a))
        t = r.get("result", {}).get("content", [{}])[0].get("text", json.dumps(r))
        if not t.startswith("Not run: the Unreal Editor is running a slow task"):
            break
        time.sleep(1)
    try:
        return json.loads(t)
    except ValueError:
        return t


def read(path, scope=None):
    args = dict(assetPath=path)
    if scope:
        args["scope"] = scope
    r = call("BlueprintToolsets.BlueprintDslToolset", "Read", **args)
    r = r.get("returnValue", r) if isinstance(r, dict) else r
    return r["dsl"] if isinstance(r, dict) and "dsl" in r else json.dumps(r)[:5000]


def write(path, text):
    r = call("BlueprintToolsets.BlueprintDslToolset", "Write", assetPath=path, dsl=text)
    rv = r.get("returnValue", r) if isinstance(r, dict) else r
    if isinstance(rv, dict) and "dsl" in rv:
        out = "WRITTEN; warnings: %s" % [w for w in rv.get("warnings", []) if "is not in the written text" not in w]
    else:
        out = json.dumps(r)[:4000]
    if path.split("/")[-1].startswith("WBP"):
        c = call("UMGEditor.WidgetBlueprintEditorSubsystem", "CompileWidgetBlueprint", widgetBlueprint={"refPath": path + "." + path.split("/")[-1]})
    else:
        c = call("BlueprintToolsets.BlueprintToolset", "CompileBlueprint", blueprint={"refPath": path + "." + path.split("/")[-1]})
    return out + "\nCOMPILE " + json.dumps(c)[:3000]


def py(code):
    """Run Python in the editor (top-level await allowed); returns the value of the last line."""
    r = call("editor_toolset.toolsets.python_scripting.PythonScriptingTools", "execute_python",
             script=dict(language="Python", content=code))
    return r.get("returnValue", r) if isinstance(r, dict) else r


def _editor_world():
    r = call("SceneCaptureToolset.SceneCaptureToolset", "ListWorlds")
    for w in r.get("returnValue", []):
        if w.get("worldType") == "Editor":
            return w["world"]["refPath"]


def cap(out, loc, rot, fov=60, w=1600, h=900):
    """Capture the editor world (Lit) from loc (cm) with rot (pitch, yaw) to a PNG."""
    import base64
    r = rpc("tools/call", name="call_tool", arguments=dict(
        toolset_name="SceneCaptureToolset.SceneCaptureToolset", tool_name="Capture", arguments=dict(
            world={"refPath": _editor_world()},
            camera={"location": dict(x=loc[0], y=loc[1], z=loc[2]), "rotation": dict(pitch=rot[0], yaw=rot[1], roll=0),
                    "fOV": fov},
            mode="Lit", options=dict(width=w, height=h, screenPercentage=1))))
    for blk in r["result"]["content"]:
        if blk.get("type") == "image":
            open(out, "wb").write(base64.b64decode(blk["data"]))
            return out
    return json.dumps(r)[:2000]


def look(out, eye, target, fov=60, w=1600, h=900):
    """Capture from eye toward target (both cm)."""
    import math
    dx, dy, dz = (t - e for t, e in zip(target, eye))
    return cap(out, eye, (math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))), fov, w, h)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "read":
        print(read(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
    elif cmd == "write":
        print(write(sys.argv[2], open(sys.argv[3], encoding="utf-8").read()))
    elif cmd == "look":           # look out.png ex ey ez tx ty tz [fov]
        v = [float(x) for x in sys.argv[3:]]
        print(look(sys.argv[2], v[:3], v[3:6], v[6] if len(v) > 6 else 60))
    elif cmd == "py":
        print(json.dumps(py(open(sys.argv[2], encoding="utf-8").read()))[:20000])
