"""Add tickets to the Ball Mania board (a private GitHub Project).

Board: https://github.com/users/RedSunMaster/projects/2
Tickets are draft cards, so they stay private although the repo is public.
Needs the gh CLI signed in with the "project" scope (gh auth refresh -s project).

    python Tools/board.py add "Balloon Pop" --kind Minigame --pitch "Pop the most balloons"
    python Tools/board.py add "Dash pad" --kind Ability --status Designing --priority High
    python Tools/board.py seed tickets.json      # a list of {title, kind, status, priority, pitch, fields, done, was}

seed rewrites a ticket that already has that title (or the old title in "was"),
replacing its whole body, so don't seed over a card that was edited by hand.

Each ticket gets the design sheet for its kind (SHEETS below). Change a sheet
here and new tickets pick it up; existing cards are edited on the board.
"""
import argparse
import json
import subprocess
import sys

OWNER = "RedSunMaster"
NUMBER = "2"
PROJECT = "PVT_kwHOAskOpM4BwDzj"
FIELDS = {
    "status": ("PVTSSF_lAHOAskOpM4BwDzjzhuBlkM", {
        "Ideas": "696b1808", "Designing": "d65cad84", "Ready to build": "a8ee6943",
        "Building": "c16ca1b2", "Testing": "3c31fbd7", "Playtest bugs": "8f7686b0", "Done": "1b37080b"}),
    "kind": ("PVTSSF_lAHOAskOpM4BwDzjzhuBluk", {
        "Minigame": "eb16fbf1", "Ability": "5f97b262", "Level": "64206b9e", "Art": "1a43d0a3",
        "Audio": "dd6934d5", "UI": "e9a35642", "Feature": "833678a6", "Bug": "3e3179ad"}),
    "priority": ("PVTSSF_lAHOAskOpM4BwDzjzhuBlwY", {
        "High": "e2f5f021", "Normal": "0d9a765f", "Low": "aa4de357"}),
}

# kind -> (sections as (heading, hint), checklist)
SHEETS = {
    "Minigame": ([
        ("Win condition", "Who wins, and exactly when the round ends. What finishing order goes back to the match?"),
        ("Scoring and knockouts", "How points are earned or how players go out. What do knocked-out players do while they wait?"),
        ("Players and teams", "Fewest and most players (up to 12). Free for all or teams? Is it still fun with 2?"),
        ("Round length", "Target seconds per round, how many rounds, what happens on a timeout or a tie."),
        ("Abilities and controls", "What jump, boost and bump do here. Anything new, with its cooldown and counter."),
        ("Arena", "Shape, size, heights, spawn spots, what happens when a ball falls off."),
        ("Obstacles and hazards", "What moves, crumbles, pushes or blocks. Kept the same across themes."),
        ("Pickups and power-ups", "What can be collected, where it spawns and how often."),
        ("Catch-up and tension", "What keeps last place in the game? What stops the round being decided early?"),
        ("Free play, showdown and board game", "Anything that changes per mode. Is there a showdown variant?"),
        ("Camera and spectating", "Intro camera, winner camera, what eliminated players watch."),
        ("HUD", "What players must see: timer, places, score, role. Sticker style."),
        ("Framework modules", "Which optional modules it uses and anything new it needs from the framework."),
        ("Theme and art", "Theme, kit pieces to reuse, new meshes needed."),
        ("Sound and music", "Key sounds: hits, pickups, countdown, win."),
        ("Risks and open questions", "What might not be fun, hard networking, things to decide."),
        ("Playtest notes", "What happened when it was played, and what to change."),
    ], [
        "Rules written in this ticket", "Created with Tools/new_minigame.py", "Definition data asset registered",
        "Blockout playable", "Returns a finishing order", "Works in free play", "Works in showdown",
        "Network test with clients", "Intro and winner cameras", "HUD in the sticker style", "Art pass",
        "Sound pass", "Played by hand with real players", "Lessons added to the docs"]),
    "Ability": ([
        ("What it does", "The effect in one or two sentences, with numbers if known."),
        ("How it is triggered", "Button, pickup, automatic, charge-up."),
        ("Cooldown and cost", "Cooldown, charges, what the player gives up to use it."),
        ("Counterplay", "How another player avoids or punishes it."),
        ("Where it appears", "Which minigames have it, and whether it is a pickup or always on."),
        ("Feel", "Effects, sound, camera shake. Keep effects subtle."),
        ("Networking", "What runs on the server, what clients predict."),
        ("Risks and open questions", ""),
    ], ["Rules written in this ticket", "Works for the host", "Works for clients", "Effects and sound", "Tuned by hand"]),
    "Level": ([
        ("Minigame", "Which minigame this level is for."),
        ("The idea", "What makes this level different from the others."),
        ("Layout", "Sections in order, with rough lengths and heights."),
        ("Obstacles", "Which obstacles appear and where they get harder."),
        ("Shortcuts and choices", "Forks, risky lanes, places to bump rivals."),
        ("Kit pieces", "Pieces from the art kit, and any new ones needed."),
        ("Theme", "Desserts or another theme, colours, set dressing."),
        ("Target time", "How long one run should take."),
        ("Playtest notes", ""),
    ], ["Paper design", "Checked against docs/level-design.md", "Blockout", "Kit pieces placed",
        "Spawn spots and cameras", "Played by hand", "Art pass"]),
    "Art": ([
        ("What is needed", "The asset or set of assets."),
        ("Where it is used", "Maps and minigames that need it."),
        ("Look", "Cel-shaded low poly. References, colours, size next to a ball."),
        ("Pieces", "List of meshes, materials and textures."),
        ("Pipeline", "Blender script or hand made, import settings, naming."),
        ("Notes", ""),
    ], ["Reference gathered", "Modelled", "Materials", "Imported and named", "Placed in a map"]),
    "Audio": ([
        ("What is needed", "Sound, music track or mix change."),
        ("Where it plays", "The event or screen that triggers it."),
        ("Mood and references", ""),
        ("Technical", "Looping, variations, attenuation, who hears it online."),
        ("Notes", ""),
    ], ["Source found or made", "Imported", "Hooked up", "Heard in a real round"]),
    "UI": ([
        ("Screen or widget", "What it is and when it shows."),
        ("What it shows", "Every piece of information and every button."),
        ("Flow", "Where the player came from and where each button goes."),
        ("Style", "Sticker textures, colours, tilt. No engine defaults left on screen."),
        ("Input", "Gamepad, keyboard and split screen."),
        ("Notes", ""),
    ], ["Layout sketched", "Built in the sticker style", "Works with a gamepad", "Works for clients", "Works in split screen"]),
    "Feature": ([
        ("Goal", "What the player can do once this exists."),
        ("How it works", "Rules and behaviour."),
        ("What it touches", "Blueprints, maps, the BallSession plugin, the framework."),
        ("Networking", "Server and client parts, Steam."),
        ("Done when", "The test that proves it works."),
        ("Risks and open questions", ""),
    ], ["Designed", "Built", "Tested by script", "Tested by hand", "Docs updated"]),
    "Bug": ([
        ("What happens", ""),
        ("What should happen", ""),
        ("Steps to see it", "Map, mode, host or client, number of players."),
        ("Suspected cause", ""),
        ("Fix", ""),
    ], ["Reproduced", "Fixed", "Checked for the host", "Checked for clients"]),
}


# every kind of ticket ends with this section, just above its checklist
TEST = ("How to test", "Steps to check it alone with the dev menu (F6, docs/testing.md), what counts as a pass, "
        "and what still needs real players.")


def body(kind, pitch="", fields=None, done=()):
    """Markdown design sheet. Hints are HTML comments: seen when editing, hidden when reading."""
    fields = fields or {}
    sections, checklist = SHEETS[kind]
    sections = sections + [TEST]
    out = [pitch.strip() or "<!-- The idea in a sentence or two. -->", ""]
    for heading, hint in sections:
        out.append("## " + heading)
        if hint:
            out.append("<!-- " + hint + " -->")
        out += [fields.get(heading, "").strip(), ""]
    unknown = set(fields) - {h for h, _ in sections}
    if unknown:
        raise SystemExit("No such section for %s: %s" % (kind, ", ".join(sorted(unknown))))
    out.append("## Checklist")
    out += ["- [%s] %s" % ("x" if step in done else " ", step) for step in checklist]
    return "\n".join(out)


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit(r.stderr.strip())
    return r.stdout


def set_fields(item, status, kind, priority):
    parts = []
    for i, (name, value) in enumerate((("status", status), ("kind", kind), ("priority", priority))):
        field, options = FIELDS[name]
        parts.append('f%d: updateProjectV2ItemFieldValue(input:{projectId:"%s",itemId:"%s",fieldId:"%s",'
                     'value:{singleSelectOptionId:"%s"}}){clientMutationId}' % (i, PROJECT, item, field, options[value]))
    gh("api", "graphql", "-f", "query=mutation{%s}" % " ".join(parts))


def existing():
    """Tickets on the board now, by title."""
    items = json.loads(gh("project", "item-list", NUMBER, "--owner", OWNER, "--limit", "1000", "--format", "json"))["items"]
    return {i["title"]: i for i in items}


def add(title, kind="Minigame", status="Ideas", priority="Normal", pitch="", fields=None, done=(), was=None, have=None):
    """Add a ticket. With `have` (from existing()), a ticket of the same title, or of
    the old title `was`, is rewritten instead: its whole body is replaced."""
    text = body(kind, pitch, fields, done)
    old = (have or {}).get(title) or (have or {}).get(was)
    if old:
        if old["content"].get("type") != "DraftIssue":
            raise SystemExit("%s is not a draft card; edit it on the board" % title)
        gh("project", "item-edit", "--id", old["content"]["id"], "--title", title, "--body", text)
        item, verb = old["id"], "updated"
    else:
        item = json.loads(gh("project", "item-create", NUMBER, "--owner", OWNER, "--title", title,
                             "--body", text, "--format", "json"))["id"]
        verb = "added"
    set_fields(item, status, kind, priority)
    print("%-8s %-15s %-9s %s" % (verb, status, kind, title))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="add one ticket")
    a.add_argument("title")
    a.add_argument("--kind", default="Minigame", choices=list(SHEETS))
    a.add_argument("--status", default="Ideas", choices=list(FIELDS["status"][1]))
    a.add_argument("--priority", default="Normal", choices=list(FIELDS["priority"][1]))
    a.add_argument("--pitch", default="")
    s = sub.add_parser("seed", help="add every ticket in a JSON file")
    s.add_argument("file")
    args = p.parse_args()
    if args.cmd == "add":
        add(args.title, args.kind, args.status, args.priority, args.pitch)
    else:
        with open(args.file, encoding="utf-8") as f:
            have = existing()
            for t in json.load(f):
                add(have=have, **t)


if __name__ == "__main__":
    sys.exit(main())
