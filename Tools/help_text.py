"""Every minigame's help text in one place: writes it to the definitions (Minigames/Definitions/DA_MG_*).

Run in the editor's execute_python, outside Play In Editor:

    exec(open("G:/Documents/Projects/BallMania/Tools/help_text.py").read()); apply()

The format (Richard, 22 December 2026; docs/minigame-framework.md, "Help text"):
  WinRule    the badge on the briefing
  HowToPlay  up to three plain second-person rule lines, one per line, each ending with a full stop
  Tagline    a few words for the countdown and the host menu; never on the briefing
  Controls   action -> label. Empty: every action the player's controller allows, under its usual name.
             Otherwise only the actions listed are shown, under the names given (Move, Look, Jump, Boost).
"""
import unreal

DEFS = "/Game/BallMania/Minigames/Definitions/DA_MG_"

TEXT = {
    "CookieCrumble": ("Last ball wins", "Stay out of the milk",
                      ["Cookies crumble under you. Keep moving.", "Fall in the milk and you're out."],
                      {"Move": "Move", "Jump": "Jump"}),
    "Sumo": ("Last ball wins", "Knock them off the platform",
             ["Knock rivals off the platform.", "Boost into a rival to hit harder."], {}),
    "HotCookie": ("Last ball wins", "Pass the bomb before it blows",
                  ["Bump a rival to pass the bomb.", "Holding it when it blows? You're out."],
                  {"Move": "Move", "Jump": "Jump"}),
    "ZombieTag": ("Last survivor wins", "Don't get infected",
                  ["Zombies infect you with a touch.", "Bitten? You're a zombie. Catch the living."],
                  {"Move": "Move"}),
    "LightningRod": ("Most points wins", "Climb high, but not highest",
                     ["Be high up when lightning strikes to score.", "Don't be the highest! That ball is hit and only gets half points.",
                      "The last strike is worth double."], {}),
    "HighAndDry": ("Most points wins", "Beat the wave",
                   ["Be on a numbered spot when the wave hits.", "The number is your score.",
                    "Swept away? You score nothing this wave."], {}),
    "RockPaperStampede": ("Most points wins", "Chase, flee, switch",
                          ["Rock beats scissors beats paper beats rock.", "Catch the type you beat to score.",
                           "Caught? You switch type."], {}),
    "MoleInOne": ("Most points wins", "Sink the molehill",
                  ["Putt gently to drop into a hole.", "First ball in gets the most.",
                   "Putt into the hard hat to steal 3."],
                  {"Move": "Move", "Boost": "Putt"}),
    "ShadeParade": ("Most points wins", "Chase the shade",
                    ["Stand in the shade to score.", "Nearest the middle scores most.",
                     "Twisters leave you dizzy. Dizzy balls score nothing."], {}),
    "ButtonIt": ("Most points wins", "Flatten your friends",
                 ["Hit the yarn fast, or it flattens you.", "Score every second it's your colour.",
                  "Score 3 more when it flattens a rival."],
                 {"Move": "Move", "Boost": "Boost"}),
    "RedRagRodeo": ("Most points wins", "Keep the rag",
                    ["Hold the rag to score.", "Boost into the holder to steal it.",
                     "The bull charges ahead of the holder. Turn when the lane goes red."], {}),
    "GateCrashers": ("Most points wins", "Pick a gate",
                     ["Get through gates from either end.", "The number is how many balls still fit.", "Gold gates score double."], {}),
    "PolarShuffle": ("Most points wins", "Slide, stop, score",
                     ["Speed up, then slide. You can't steer on ice.", "You score the number you stop on.",
                      "Hit rivals and their stones to score theirs."], {}),
    "Meltdown": ("Most points wins", "Stay close to the hole",
                 ["The closer to the hole, the more you score.", "Fall in and you lose 5."], {}),
    "UpAndAway": ("Last balloon wins", "Grab a seat",
                  ["Be in a balloon when it lifts off.", "The later you leave, the better you place.",
                   "Basket full? Jump in to throw a rival out."], {}),
    "HeyPresto": ("Last ball wins", "Get in the light",
                  ["When the spotlights stop, roll into one.", "Stay in until its ring is full to be safe.",
                   "One light too few. Left without? You're out."],
                  {"Move": "Move", "Jump": "Jump", "Boost": "Boost"}),
}


def apply(only=None):
    """Write and save the text. only: a list of names from TEXT, to leave the other definitions alone."""
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Play In Editor is running: stop it first")
    done = []
    for name, (win, tag, rules, controls) in TEXT.items():
        if only and name not in only:
            continue
        d = unreal.load_asset(DEFS + name)
        for key, value in (("WinRule", win), ("Tagline", tag), ("HowToPlay", "\n".join(rules)), ("Controls", controls)):
            d.set_editor_property(key, value)
        done.append((name, unreal.EditorAssetLibrary.save_loaded_asset(d, False), str(d.get_editor_property("Controls"))))
    return done
