"""The lobby's party card, bottom strip, countdown title and ready marks (docs/lobby.md, "Party card"). Widgets in
/Game/BallMania/Lobby/UI/: WBP_ReadyMark, WBP_LobbyTag, WBP_PartyRow, WBP_PartyCard, WBP_StripButton, WBP_LobbyStrip, the material
M_UI_CoverPicture, and BP_Lobby_GS, the game state that tells guests which game the host chose and who the host is. WBP_Lobby holds the pieces.
It is the twin of the results card and uses its parts: WBP_SideTag, and the build helpers in Tools/results_card_editor.py.

From a terminal, editor open and not playing, UE_MCP_URL set to the editor's address (http://127.0.0.1:8000/mcp):

    python Tools/lobby_card.py icons                 imports the new key icons (H, D-pad down), the tick, and makes the picture material
    python Tools/lobby_card.py cover                 makes the picture material anew and sets the slots of the game picture and the rows' portraits
    python Tools/lobby_card.py state                 makes BP_Lobby_GS and its replicated variables, and gives it to BP_Lobby_GM
    python Tools/lobby_card.py graphs [mark tag row card button strip lobby]
        writes the graphs from Tools/lobby/*.bp and adds missing variables. Leaves the layouts alone, and stops if a graph
        was changed in the editor since it was last written here (add --force once the change is in the .bp file)
    python Tools/lobby_card.py rebuild --force [names]
        throws the layouts away, hand edits included, and lays them out as in Tools/lobby_card_editor.py (in WBP_Lobby only Party, Strip and Title)
    python Tools/lobby_card.py edits
        the few changes in BP_Lobby_PC, BP_Lobby_GM and WBP_StationPrompt, if they are not there yet

It saves only the assets it changes, one by one.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv
    if not args or args[0] not in ("icons", "cover", "state", "graphs", "rebuild", "edits"):
        sys.exit(__doc__)
    if args[0] == "rebuild" and not force:
        sys.exit("Rebuilding throws away the layout made by hand in the Designer. Add --force if that is what you want.")
    if not os.environ.get("UE_MCP_URL"):
        sys.exit("Set UE_MCP_URL first: which editor is not guessed.")
    if args[0] == "icons":
        tick_picture()
    sys.path.insert(0, os.path.join(HERE, "board"))
    import mcp
    head = "MODE, FORCE, ONLY = %r\n" % ((args[0], force, args[1:]),)
    out = mcp.py(head + open(os.path.join(HERE, "lobby_card_editor.py"), encoding="utf-8").read())
    print(out if isinstance(out, str) else "\n".join(map(str, out)))
    if "FAILED" in str(out):
        sys.exit(1)


def tick_picture():
    """Imports/UI/T_UI_CheckGlyph.png: a bare white tick (T_UI_TickGlyph has a ring round it)."""
    from PIL import Image, ImageDraw
    big = Image.new("L", (1024, 1024), 0)
    d = ImageDraw.Draw(big)
    pts = [(190, 530), (420, 750), (840, 290)]
    w = 170
    d.line(pts, fill=255, width=w, joint="curve")
    for x, y in pts:
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
    out = Image.new("RGBA", (256, 256), (255, 255, 255, 0))
    out.putalpha(big.resize((256, 256), Image.LANCZOS))
    out.save(os.path.join(HERE, "..", "Imports", "UI", "T_UI_CheckGlyph.png"))


if __name__ == "__main__":
    main()
