"""Set how many players Play In Editor starts, for testing alone (docs/testing.md).

In the Output Log command box, switched to Python:

    import sys; sys.path.append(r"G:/Documents/Projects/BallMania/Tools")
    import dev_play
    dev_play.players(4)    # a host window (you) and 3 test-player windows
    dev_play.players(1)    # back to one

Then press Play. In the host window, F6 opens the dev menu; TEST PLAYERS there
makes the other windows drive themselves.

The same setting is in the editor under the Play button's menu:
Multiplayer Options > Number of Players, with Net Mode "Play As Listen Server".
This script doesn't save it to the config file, so it lasts until the editor closes.
"""
import unreal


def players(count=4):
    count = max(1, min(int(count), 12))
    settings = unreal.get_default_object(unreal.LevelEditorPlaySettings)
    settings.set_editor_property("play_number_of_clients", count)
    settings.set_editor_property("play_net_mode", unreal.PlayNetMode.PIE_LISTEN_SERVER)
    settings.set_editor_property("run_under_one_process", True)
    print("Play In Editor: %d player%s (listen server)" % (count, "" if count == 1 else "s"))
    return count
