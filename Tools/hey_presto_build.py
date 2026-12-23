"""Rebuild the HeyPresto map from Tools/hey_presto_layout.json. Editor open on HeyPresto, play stopped, nothing unsaved:

    python Tools/board/mcp.py py Tools/hey_presto_build.py

It replaces everything in the Stage folder except actors under Stage/Game, checks the result and doesn't save.
To save: exec Tools/hey_presto_dress.py and call save(). The work is in hey_presto_dress.py, hey_presto_set.py (what stands
where) and hey_presto_lights.py. The first 36 m version of this script is in Saved/new_games/hey-presto/environment.
"""
exec(open("G:/Documents/Projects/BallMania/Tools/hey_presto_dress.py", encoding="utf-8").read())
str([dress(), check()])
