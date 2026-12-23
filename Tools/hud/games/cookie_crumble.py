"""Cookie Crumble on the HUD frame: it has no HUD of its own, so the switch is all. The frame shows who is still in, how
many are left, the clock, the controls and the SUDDEN DEATH! and finale shouts. Its sudden death (40 s) has no meter:
Richard to choose whether players should see it coming."""
from kit import *

defaults("CPC", bUseHudFrame=True)

if __name__ == "__main__": run()
