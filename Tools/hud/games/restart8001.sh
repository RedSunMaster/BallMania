# Close and reopen the second editor (port 8001), which lets go of every asset it had loaded. Refuses with anything unsaved.
export UE_MCP_URL=http://127.0.0.1:8001/mcp MSYS_NO_PATHCONV=1
PID=$(powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \"Name='UnrealEditor.exe'\" | ? { \$_.CommandLine -match 'ModelContextProtocolPort=8001' }).ProcessId" | tr -d '\r')
[ -n "$PID" ] || { echo "no 8001 editor"; exit 1; }
timeout 15 python - <<'P' || exit 1
import sys; sys.path.insert(0,"Tools/board"); import mcp
d = mcp.py("import unreal\nq=unreal.EditorLoadingAndSavingUtils\nlen(unreal.EditorLevelLibrary.get_pie_worlds(False))+len(q.get_dirty_content_packages())+len(q.get_dirty_map_packages())")
if str(d) != "0": sys.exit("playing or unsaved: %s" % d)
try: mcp.py("import unreal\nunreal.SystemLibrary.quit_editor()\n0")
except Exception: pass
P
for i in $(seq 1 15); do powershell -NoProfile -Command "if (Get-Process -Id $PID -ErrorAction SilentlyContinue) {exit 1}" && break; sleep 1; done
powershell -NoProfile -Command "if (Get-Process -Id $PID -ErrorAction SilentlyContinue) {exit 1}" || { echo "still open"; exit 1; }
powershell -NoProfile -Command "(Start-Process -PassThru -FilePath 'G:\Programs\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList '\"G:/Documents/Projects/BallMania/BallMania.uproject\"','/Game/BallMania/Lobby/Lobby','-ModelContextProtocolStartServer','-ModelContextProtocolPort=8001','-saveddirsuffix=HUD1','-NoSplash').Id"
