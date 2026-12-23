"""Print events as the editor reads them back: python show.py BPC FeedHud FeedYarn"""
import sys
from kit import P, entries, read
e = entries(read(P[sys.argv[1]]))
for n, t in e.items():
    if n in sys.argv[2:] or n.replace("self.", "") in sys.argv[2:]:
        print(t.replace("/Game/BallMania/", ""), "\n")
