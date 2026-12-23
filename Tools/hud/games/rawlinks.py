"""python rawlinks.py before.t3d after.t3d
Compares two exports of one Blueprint node by node and pin by pin (by name and pin id, so only for small edits, not an event written afresh)."""
import re
import sys


def load(f):
    raw = open(f, "rb").read()
    t = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8", "replace")
    nodes, stack = {}, []
    for line in t.splitlines():
        s = line.strip()
        m = re.match(r'Begin Object .*?Name="([^"]+)"(?: ExportPath="[^\']*\'([^"]*)\'")?', s)
        if m:
            stack.append((m[2] or ".".join([x[0] for x in stack] + [m[1]])).split(":")[-1])
            nodes.setdefault(stack[-1], dict(pins={}, rest=[]))
        elif s.startswith("End Object"):
            stack.pop()
        elif stack:
            p = re.match(r"CustomProperties Pin \(PinId=(\w+),(.*)\)$", s)
            if p:
                l = re.search(r"LinkedTo=\(([^)]*)\)", p[2])
                name = re.search(r'PinName="([^"]*)"', p[2])
                nodes[stack[-1]]["pins"][p[1]] = (name[1] if name else "", frozenset(x.strip() for x in l[1].split(",") if x.strip()) if l else frozenset(), re.sub(r"LinkedTo=\([^)]*\),?", "", p[2]))
            else:
                nodes[stack[-1]]["rest"].append(s)
    # one-event graphs the compiler makes afresh each time (they only jump into the event graph)
    stubs = {n.split(".")[0] for n, v in nodes.items() if any(q[0] == "EntryPoint" for q in v["pins"].values())}
    nodes = {n: v for n, v in nodes.items() if n.split(".")[0] not in stubs and not re.match(r"(EdGraph_\d+|\w+_MERGED)(\.|$)", n)}    # EdGraph_N: loop macros it opened out
    # a pin goes by its node, name and side: the engine gives some hidden pins (ErrorTolerance) a new id at every load
    side = lambda v: "out" if 'Direction="EGPD_Output"' in v[2] else "in"
    name = {(n.split(".")[-1], i): "%s.%s" % (n.split(".")[-1], v[0]) for n, x in nodes.items() for i, v in x["pins"].items()}
    return {n: dict(rest=x["rest"], pins={(v[0], side(v)): (v[0], frozenset(name.get(tuple(l.split()), l) for l in v[1]), v[2]) for v in x["pins"].values()}) for n, x in nodes.items()}


def main():
    a, b = load(sys.argv[1]), load(sys.argv[2])
    print("%d objects before, %d after; %d and %d pins" % (len(a), len(b), sum(len(n["pins"]) for n in a.values()), sum(len(n["pins"]) for n in b.values())))
    for n in sorted(set(a) - set(b)):
        print("GONE ", n)
    for n in sorted(set(b) - set(a)):
        print("NEW  ", n, "; ".join("%s = %s" % (v[0], ", ".join(v[1])) for v in b[n]["pins"].values() if v[1]))
    same = 0
    for n in sorted(set(a) & set(b)):
        x, y, d = a[n], b[n], []
        for p in sorted(set(x["pins"]) | set(y["pins"])):
            u, v = x["pins"].get(p), y["pins"].get(p)
            if u is None or v is None:
                d.append("pin %s %s" % (p[0], "gone" if u else "new"))
            elif u[1] != v[1]:
                d.append("%s: lost %s, got %s" % (p[0], sorted(u[1] - v[1]), sorted(v[1] - u[1])))
            elif u[2] != v[2]:
                d.append("%s: other than its links" % p[0])
        if x["rest"] != y["rest"]:
            d.append("properties: %s" % [q[:110] for q in set(x["rest"]) ^ set(y["rest"])][:4])
        same += not d
        if d:
            print("DIFF ", n, "; ".join(d))
    print("%d objects identical" % same)


main()
