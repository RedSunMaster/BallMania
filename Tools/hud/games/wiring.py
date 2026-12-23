"""The real wiring of a Blueprint, from its T3D export (ObjectExporterT3D), not from the Blueprint reader, which can print a statement one level
too far out of its branch. One indented text per event or function, following the pin links:

    python Tools/hud/games/wiring.py old.t3d new.t3d              what differs, event by event (exit 1 if anything does)
    python Tools/hud/games/wiring.py new.t3d --print Resolve      one event

A node is its class, what it calls and every input: a value, or the node it comes from. Node names, places and ids are left out. A node reached a
second time is written once and then pointed at, so a line that leaves its branch shows as a moved line."""
import difflib, re, sys

SKIP = re.compile(r"NodePos|NodeGuid|NodeWidth|NodeHeight|bIsIntermediateNode|ErrorMsg|ErrorType|bHasCompilerMessage|AdvancedPinDisplay|NodeComment|bCommentBubble|"
                  r"EnabledState|bUserSetEnabled|bIsPureFunc|bDefaultsToPure|FunctionFlags|bUserDeclared|UserDefinedPins|EnumEntries|NumAdditional|MemberGuid|CustomProperties|bAdvancedView|bAllowDeletion")


def value(s, k):
    m = re.search(r'[(,]%s=("(?:[^"\\]|\\.)*"|\((?:[^()"]|"(?:[^"\\]|\\.)*")*\)|[^,)]*)' % re.escape(k), s)
    return m.group(1).strip('"') if m else ""


def load(path):
    raw = open(path, "rb").read()
    t = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8", "replace")
    pages = set(re.findall(r"(?:UbergraphPages|FunctionGraphs|MacroGraphs|DelegateSignatureGraphs)\(\d+\)=\"?[^\n']*'(?:[^\n']*:)?([\w ]+)'", t))
    nodes, stack = {}, []
    for line in t.splitlines():
        s = line.strip()
        if s.startswith("Begin Object"):
            m = re.search(r"ExportPath=\"([^'\"]+)'[^:']*:([^']+)'\"", s)
            stack.append((m.group(1).split(".")[-1], m.group(2)) if m else ("", ""))
        elif s.startswith("End Object"):
            stack and stack.pop()
        elif stack:
            c, p = stack[-1]
            if "." not in p or not re.match(r"K2Node|EdGraphNode", c): continue
            graph, name = p.rsplit(".", 1)
            if graph.split(".")[0] not in pages: continue
            n = nodes.setdefault((graph, name), dict(cls=c, props=[], pins={}, order=[]))
            if s.startswith("CustomProperties Pin"):
                q = dict(id=value(s, "PinId"), name=value(s, "PinName"), out="EGPD_Output" in s, kind=value(s, "PinType.PinCategory"),
                         val=value(s, "DefaultValue") or value(s, "DefaultObject") or re.sub(r'^.*?"((?:[^"\\]|\\.)*)"\)?$', r"\1", value(s, "DefaultTextValue")) or "",
                         type=value(s, "PinType.PinSubCategoryObject"), orphan="bOrphanedPin=True" in s,
                         links=re.findall(r"([\w]+) ([0-9A-F]{32})", value(s, "LinkedTo")))
                if q["id"] not in n["pins"]: n["order"].append(q["id"])
                n["pins"][q["id"]] = q
            elif "=" in s and not SKIP.match(s):
                s = re.sub(r"MemberGuid=[0-9A-F]+,?|(?:Persistent)?Guid=[0-9A-F]{32},?", "", s)
                if s not in n["props"]: n["props"].append(s)
    return nodes


class Text:
    def __init__(self, nodes): self.n = nodes

    def what(self, k):
        n = self.n[k]
        p = " ".join(n["props"])
        got = re.findall(r'Member(?:Name|Parent)="?([^",)]+)', p)
        if got: names = " ".join(re.sub(r".*[./](\w+)'?$", r"\1", g) for g in got)
        else: names = re.sub(r"/[\w/]+/", "", p)[:300]
        rest = "" if not got else " ".join(x for x in n["props"] if not re.match(r"(Function|Variable|Event|Delegate)Reference", x))
        return (n["cls"].replace("K2Node_", "") + " " + names + (" {" + re.sub(r"/[\w/]+/", "", rest) + "}" if rest else "")).strip()

    def data(self, k, pin, depth=0):
        """Where an input comes from, written out in full"""
        q = self.n[k]["pins"][pin]
        if not q["links"]: return q["val"]
        out = []
        for name, pid in q["links"]:
            s = (k[0], name)
            if s not in self.n: out.append("?" + name); continue
            sp = self.n[s]["pins"].get(pid, {}).get("name", "?")
            if self.n[s]["cls"] == "K2Node_Knot":
                i = next(x for x in self.n[s]["order"] if not self.n[s]["pins"][x]["out"]); out.append(self.data(s, i, depth)); continue
            ex = any(self.n[s]["pins"][x]["kind"] == "exec" for x in self.n[s]["order"])
            out.append("<%s>.%s" % (self.what(s), sp) if ex or depth > 40 else "%s.%s" % (self.call(s, depth + 1), sp))
        return " & ".join(sorted(out))

    def call(self, k, depth=0):
        n = self.n[k]
        a = []
        for i in n["order"]:
            q = n["pins"][i]
            if q["out"] or q["kind"] == "exec": continue
            v = self.data(k, i, depth)
            if v or q["links"]: a.append("%s=%s" % (q["name"], v))
        return self.what(k) + "(" + ", ".join(a) + ")"

    def event(self, k):
        lines, seen = [], {}

        def walk(k, pin, ind, label):
            while True:
                if self.n[k]["cls"] == "K2Node_Knot":
                    nx = [l for i in self.n[k]["order"] if self.n[k]["pins"][i]["out"] for l in self.n[k]["pins"][i]["links"]]
                    if not nx: return
                    k, pin = (k[0], nx[0][0]), nx[0][1]; continue
                into = self.n[k]["pins"].get(pin, {}).get("name", "")
                into = "" if into in ("execute", "Exec", "") else " @" + into
                if k in seen:
                    lines.append(" " * ind + label + "-> back to #%d%s %s" % (seen[k], into, self.call(k)[:160])); return
                seen[k] = len(seen)
                outs = [q for i in self.n[k]["order"] for q in [self.n[k]["pins"][i]] if q["out"] and q["kind"] == "exec"]
                lines.append(" " * ind + label + "#%d%s " % (seen[k], into) + self.call(k)); label = ""
                live = [q for q in outs if q["links"]]
                if len(outs) == 1 and live:
                    k, pin = (k[0], live[0]["links"][0][0]), live[0]["links"][0][1]
                    if k not in self.n: return
                    continue
                for q in live: walk((k[0], q["links"][0][0]), q["links"][0][1], ind + 2, "[%s] " % q["name"])
                return
        walk(k, "", 0, "")
        return lines

    def all(self):
        out = {}
        for k, n in self.n.items():
            has_in = any(q["kind"] == "exec" and not q["out"] for q in n["pins"].values())
            has_out = any(q["kind"] == "exec" and q["out"] for q in n["pins"].values())
            if has_out and not has_in: out[k[0] + "/" + self.what(k).split(" {")[0]] = self.event(k)
        for k, n in self.n.items():      # what a function gives back, even with no exec of its own
            if n["cls"] == "K2Node_FunctionResult": out.setdefault(k[0] + "/result", []).append(self.call(k))
        return out

    def loose(self): return sorted(self.what(k) for k, n in self.n.items() if any(q["orphan"] for q in n["pins"].values()))


def number(lines): return [re.sub(r"#\d+", "#", l) for l in lines]


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a.endswith(".t3d")]
    texts = [Text(load(a)) for a in args]
    if "--short" in sys.argv:                                   # only the order and the branches, to hold against the source
        Text.call = lambda self, k, depth=0: self.what(k).split(" {")[0]
    if "--print" in sys.argv:
        want = sys.argv[sys.argv.index("--print") + 1]
        for k, v in texts[0].all().items():
            if want in k: print("==", k); print("\n".join(v))
        sys.exit()
    a, b = [t.all() for t in texts]
    print("%s: %d nodes, %d events; %s: %d nodes, %d events" % (args[0], len(texts[0].n), len(a), args[1], len(texts[1].n), len(b)))
    same = [k for k in a if k in b and a[k] == b[k]]
    print("wired the same: %d" % len(same))
    print("gone:", [k for k in a if k not in b]); print("new:", [k for k in b if k not in a])
    for t, n in zip(texts, args): print("pins without a home in", n, t.loose())
    for k in a:
        if k in b and a[k] != b[k]:
            print("\n== CHANGED", k)
            for l in difflib.unified_diff(number(a[k]), number(b[k]), lineterm="", n=2):
                if l[:3] not in ("---", "+++"): print(l[:700])
    sys.exit(len(same) != len(a) or len(a) != len(b))
