"""The results screen: side card, title and tie-break tiles (docs/minigame-framework.md, "Results card"). Widgets in
/Game/BallMania/UI/Results/: WBP_SideTag, WBP_ResultDie, WBP_SideRow, WBP_TieTile, WBP_SideCard, WBP_ResultsScreen, and
BP_ResultsShift, which turns the results camera. WBP_MinigameHUD holds one WBP_ResultsScreen and feeds it every tick.

From a terminal, editor open and not playing, UE_MCP_URL set to the editor's address (http://127.0.0.1:8000/mcp):

    python Tools/results_card.py graphs [tag die row tile card shift screen]
        writes the graphs from Tools/results/*.bp and adds missing variables. Leaves the layouts alone, and stops if a graph
        was changed in the editor since it was last written here (add --force once the change is in the .bp file)
    python Tools/results_card.py rebuild --force [names]
        throws the layouts away, hand edits included, and lays them out as in Tools/results_card_editor.py
    python Tools/results_card.py hook
        puts the screen into WBP_MinigameHUD if it isn't there

It saves only the assets named above (and WBP_MinigameHUD with hook), one by one.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv
    if not args or args[0] not in ("graphs", "rebuild", "hook"):
        sys.exit(__doc__)
    if args[0] == "rebuild" and not force:
        sys.exit("Rebuilding throws away the layout made by hand in the Designer. Add --force if that is what you want.")
    if not os.environ.get("UE_MCP_URL"):
        sys.exit("Set UE_MCP_URL first: which editor is not guessed.")
    sys.path.insert(0, os.path.join(HERE, "board"))
    import mcp
    head = "MODE, FORCE, ONLY = %r\n" % ((args[0], force, args[1:]),)
    out = mcp.py(head + open(os.path.join(HERE, "results_card_editor.py"), encoding="utf-8").read())
    print(out if isinstance(out, str) else "\n".join(map(str, out)))
    if "FAILED" in str(out):
        sys.exit(1)


if __name__ == "__main__":
    main()
