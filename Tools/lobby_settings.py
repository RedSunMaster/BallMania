"""The lobby's GAME SETTINGS screen (docs/lobby.md, "Game settings screen"): the Setup part of /Game/BallMania/Lobby/WBP_HostMenu, its two
widgets in Lobby/UI/ (WBP_SettingsChoice, WBP_GameTile), the material M_UI_PictureTile, and what BP_Lobby_GS sends guests for it.
Built with the party card's helpers (Tools/lobby_card_editor.py). The minigame catalogue in the same WBP_HostMenu is not laid out here.

From a terminal, editor open and not playing, UE_MCP_URL set to the editor's address (http://127.0.0.1:8000/mcp):

    python Tools/lobby_settings.py state             the replicated variables on BP_Lobby_GS, and the material
    python Tools/lobby_settings.py edits             the changes in BP_Lobby_GM and BP_Lobby_PC (Tools/lobby/settings_edits.py), and guests' key hint
    python Tools/lobby_settings.py graphs [choice tile menu]
        writes the graphs from Tools/lobby/*.bp. Leaves the layouts alone, and stops if one of these graphs was changed in the
        editor since it was last written here (add --force once the change is in the .bp file)
    python Tools/lobby_settings.py rebuild --force [choice tile menu]
        throws the layouts away, hand edits included, and lays them out as in Tools/lobby_settings_editor.py

It saves only the assets it changes, one by one.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv
    if not args or args[0] not in ("state", "graphs", "rebuild", "edits"):
        sys.exit(__doc__)
    if args[0] == "rebuild" and not force:
        sys.exit("Rebuilding throws away the layout made by hand in the Designer. Add --force if that is what you want.")
    if not os.environ.get("UE_MCP_URL"):
        sys.exit("Set UE_MCP_URL first: which editor is not guessed.")
    sys.path.insert(0, os.path.join(HERE, "board"))
    import mcp
    head = "MODE, FORCE, ONLY = %r\n" % ((args[0], force, args[1:]),)
    out = mcp.py(head + open(os.path.join(HERE, "lobby_settings_editor.py"), encoding="utf-8").read())
    print(out if isinstance(out, str) else "\n".join(map(str, out)))
    if "FAILED" in str(out):
        sys.exit(1)


if __name__ == "__main__":
    main()
