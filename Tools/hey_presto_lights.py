"""Hey Presto's lighting plan: a dim blue house, warm pools on the stage. Plain Python, shared by the Blender mock-up
and the map script. Positions in cm from the stage top. `mock_watts` is only for Blender; `candela` is the Unreal
strength, tuned against captures. Only a few lights cast shadows."""

AMBIENT, AMBIENT_MOCK = (.16, .17, .42), .16          # Blender only
SKY = (1, .9, .62), 1.7                     # sky light colour and strength, over the flat blue of M_HP_HouseDark
WARM, GOLD, RED, BLUE = (1, .79, .60), (1, .64, .34), (1, .42, .34), (.42, .48, 1)


def lights(lay, wings=None):
    wings = lay["use_wings"] if wings is None else wings
    k = 1.3 if wings else 1.0
    out = []

    def add(kind, name, at, to=None, colour=WARM, watts=1000, candela=100, inner=20, outer=30, shadow=False, radius=4000, group="Key", shine=.3):
        d = dict(kind=kind, name=name, at=at, colour=colour, mock_watts=watts, candela=candela, inner=inner, outer=outer,
                 shadow=shadow, radius=radius, group=group, shine=shine)
        if to:
            d["to"] = to
        out.append(d)

    # two broad warm keys from the balcony line light the boards; one casts the shadows that ground the balls
    add("spot", "KeyLeft", (1150, -1500, 2100), (150, -60, 0), WARM, 17000 * k, 850, 6 * k, 25 * k, True)
    add("spot", "KeyRight", (-1150, -1500, 2100), (-150, -60, 0), WARM, 15000 * k, 700, 6 * k, 25 * k)
    # the curtains get their own red-warm wash, brightest low down
    add("spot", "CurtainWash", (0, -900, 1100), (0, 760, 330), RED, 3000, 480, 20, 48)
    # three down-lights hang behind the swags and leave cones on the backdrop
    for x in (-560, 0, 560):
        add("spot", "Down%+d" % x, (x, 560, 455), (x, 790, 120), GOLD, 120, 60, 14, 36, group="Pools", radius=1200)
    # soft warm pools on the two panels and the runner, over the dimmer keys
    for x, y in ((-560, 0), (560, 0), (0, -120)):
        add("spot", "Pool%+d" % x, (x, y - 250, 1500), (x, y, 0), WARM, 900, 620 if x else 560, 3, 21, group="Pools", radius=2500)
    # footlights: a few low lights stand in for fifteen
    for x in (-1200, -800, -400, 0, 400, 800, 1200):
        add("point", "Foot%+d" % x, (x, {0: -600, 400: -590, 800: -540, 1200: -430}[abs(x)], 130), None, GOLD, 30, 9, group="Foot", radius=560, shine=0)
    # water, lit from inside so it always reads
    for x in (-800, 0, 800):
        add("point", "Water%+d" % x, (x, -800, 60), None, (.3, .9, 1), 25, 5, group="Water", radius=700, shine=0)
    # house: cool light on the balconies and front rows
    for s in (-1, 1):
        add("spot", "House%+d" % s, (s * 900, -1500, 1500), (s * 1900, 500, 250), BLUE, 3500, 600, 25, 45, group="House")
    add("spot", "Stalls", (0, 300, 1700), (0, -1500, -200), BLUE, 3000, 500, 30, 55, group="House")
    return out
