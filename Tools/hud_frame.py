"""The shared in-round HUD frame (docs/minigame-framework.md, "HUD frame"): WBP_HudFrame and its parts WBP_HudScoreRow,
WBP_HudMeter, WBP_HudRing and WBP_HudFeedLine in UI/Widgets.

To move, resize, recolour or reword something for every game, don't use this: open WBP_HudFrame in the editor, change it in
the Designer or its Class Defaults, compile and save. That layout is the truth. This script never changes it. From a terminal,
editor open and not playing, with UE_MCP_URL set to the editor's address (http://127.0.0.1:8000/mcp or 8001):

    python Tools/hud_frame.py graphs [ring meter feed_line score_row frame]
        writes the graphs from Tools/hud/*.bp and adds variables and parts that are missing. Leaves everything in the layout
        and every changed default alone, and stops if a graph was changed in the editor since it was last written here
    python Tools/hud_frame.py rebuild --force
        throws the layouts away, hand edits included, and lays them out as they were first built (Tools/hud_frame_editor.py)
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv
    if not args or args[0] not in ("graphs", "rebuild"):
        sys.exit(__doc__)
    if args[0] == "rebuild" and not force:
        sys.exit("Rebuilding throws away the layout made by hand in the Designer. Add --force if that is what you want.")
    if not os.environ.get("UE_MCP_URL"):
        sys.exit("Set UE_MCP_URL first: which editor is not guessed.")
    sys.path.insert(0, os.path.join(HERE, "board"))
    import mcp
    head = "MODE, FORCE, ONLY, NOSAVE = %r\n" % ((args[0], force, args[1:], bool(os.environ.get('HUD_NOSAVE'))),)
    out = mcp.py(head + open(os.path.join(HERE, "hud_frame_editor.py"), encoding="utf-8").read())
    print(out if isinstance(out, str) else "\n".join(map(str, out)))
    if "FAILED" in str(out):
        sys.exit(1)


if __name__ == "__main__":
    main()
