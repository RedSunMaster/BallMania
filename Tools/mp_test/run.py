"""Run a multiplayer test scenario inside the open editor, from a terminal (docs/testing.md).

    python Tools/mp_test/run.py Tools/mp_test/pvb_round.py

Needs the editor open with its MCP server on 127.0.0.1:8000. The scenario file is
sent to the editor's execute_python with helpers.py in front of it, so it can use
top-level await, call_tool and the helpers. The value of its last line is printed.
"""
import json, os, sys
import requests

URL = os.environ.get('UE_MCP_URL', 'http://127.0.0.1:8000/mcp')    # a second editor: UE_MCP_URL=http://127.0.0.1:8001/mcp
HEAD = {'Accept': 'application/json, text/event-stream'}


def rpc(method, **params):
    r = requests.post(URL, headers=HEAD, timeout=900,
                      json=dict(jsonrpc='2.0', id=1, method=method, params=params))
    if 'Mcp-Session-Id' in r.headers:
        HEAD['Mcp-Session-Id'] = r.headers['Mcp-Session-Id']
    return r.json()


def main(path):
    here = os.path.dirname(os.path.abspath(__file__))
    src = open(os.path.join(here, 'helpers.py')).read() + '\n' + open(path).read()
    rpc('initialize', protocolVersion='2025-03-26', capabilities={},
        clientInfo=dict(name='mp_test', version='1'))
    r = rpc('tools/call', name='call_tool', arguments=dict(
        toolset_name='editor_toolset.toolsets.python_scripting.PythonScriptingTools',
        tool_name='execute_python',
        arguments=dict(script=dict(language='Python', content=src))))
    text = r.get('result', {}).get('content', [{}])[0].get('text', json.dumps(r))
    try:
        print(json.dumps(json.loads(text).get('returnValue'), indent=1))
    except ValueError:
        print(text)


if __name__ == '__main__':
    main(sys.argv[1])
