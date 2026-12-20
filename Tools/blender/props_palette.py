"""Shared palette for the general prop packs (Tools/blender/assets/props_*.py).

Each entry becomes a material instance MI_Kit_<Name> of M_Kit_Master when Tools/props_import.py runs in the editor.
Spec: (linear colour, variation, glow strength, roughness[, glow colour]) -- the same format as magma_import.COLOURS.
Colours are LINEAR (sRGB 0.5 is about 0.21 linear). Daylight values: bright, saturated, toy-like (Peak / party game).

A pack that needs a colour that is not here adds it to its own module as
    EXTRA_COLOURS = {"PropPirateSail": ((0.8, 0.75, 0.6), 0.1, 0.0, 1.0)}
(name must start with "Prop" and be unique across packs: use the pack name in it).
Use mi("PropWoodMid") for a slot path. Existing kit instances (MI_Kit_Gold, MI_Kit_Rope ...) may also be used via
kit("Gold"), but their preview colour is only approximate.
"""

KIT = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return KIT + "MI_Kit_" + name


kit = mi

PALETTE = {
    # wood
    "PropWoodLight": ((0.52, 0.32, 0.15), 0.12, 0.0, 1.0),
    "PropWoodMid": ((0.3, 0.16, 0.07), 0.12, 0.0, 1.0),
    "PropWoodDark": ((0.12, 0.06, 0.03), 0.12, 0.0, 1.0),
    "PropBark": ((0.17, 0.09, 0.045), 0.15, 0.0, 1.0),
    "PropBarkBirch": ((0.8, 0.77, 0.7), 0.1, 0.0, 1.0),
    # foliage
    "PropLeafLight": ((0.25, 0.6, 0.08), 0.14, 0.0, 1.0),
    "PropLeafMid": ((0.09, 0.36, 0.05), 0.14, 0.0, 1.0),
    "PropLeafDark": ((0.03, 0.17, 0.04), 0.14, 0.0, 1.0),
    "PropLeafAutumn": ((0.85, 0.28, 0.03), 0.16, 0.0, 1.0),
    "PropLeafGold": ((0.9, 0.55, 0.04), 0.14, 0.0, 1.0),
    "PropBlossom": ((1.0, 0.45, 0.6), 0.1, 0.0, 1.0),
    "PropPine": ((0.03, 0.22, 0.12), 0.12, 0.0, 1.0),
    "PropGrass": ((0.18, 0.5, 0.06), 0.15, 0.0, 1.0),
    "PropGrassTip": ((0.55, 0.75, 0.12), 0.1, 0.0, 1.0),
    "PropMoss": ((0.15, 0.32, 0.05), 0.15, 0.0, 1.0),
    # flowers / accents
    "PropFlowerRed": ((0.9, 0.06, 0.05), 0.05, 0.0, 0.9),
    "PropFlowerYellow": ((1.0, 0.7, 0.05), 0.05, 0.0, 0.9),
    "PropFlowerBlue": ((0.15, 0.3, 1.0), 0.05, 0.0, 0.9),
    "PropFlowerWhite": ((0.95, 0.95, 0.9), 0.05, 0.0, 0.9),
    "PropFlowerPurple": ((0.45, 0.12, 0.85), 0.05, 0.0, 0.9),
    # stone / ground
    "PropStoneLight": ((0.5, 0.48, 0.44), 0.16, 0.0, 1.0),
    "PropStoneMid": ((0.24, 0.23, 0.22), 0.16, 0.0, 1.0),
    "PropStoneDark": ((0.09, 0.085, 0.09), 0.16, 0.0, 1.0),
    "PropStoneWarm": ((0.5, 0.36, 0.22), 0.16, 0.0, 1.0),
    "PropCobble": ((0.33, 0.3, 0.27), 0.18, 0.0, 1.0),
    "PropDirt": ((0.3, 0.16, 0.07), 0.18, 0.0, 1.0),
    "PropSand": ((0.85, 0.65, 0.35), 0.12, 0.0, 1.0),
    "PropSandDark": ((0.55, 0.38, 0.17), 0.12, 0.0, 1.0),
    "PropClay": ((0.62, 0.2, 0.08), 0.12, 0.0, 1.0),
    "PropSnow": ((0.9, 0.93, 1.0), 0.06, 0.05, 0.9),
    "PropIce": ((0.35, 0.7, 0.95), 0.08, 0.15, 0.35),
    "PropWater": ((0.03, 0.3, 0.55), 0.08, 0.05, 0.4),
    "PropWaterShallow": ((0.1, 0.6, 0.65), 0.08, 0.05, 0.4),
    # building
    "PropPlaster": ((0.9, 0.82, 0.66), 0.08, 0.0, 1.0),
    "PropPlasterWhite": ((0.92, 0.92, 0.9), 0.06, 0.0, 1.0),
    "PropBrick": ((0.55, 0.14, 0.06), 0.16, 0.0, 1.0),
    "PropRoofRed": ((0.7, 0.08, 0.04), 0.1, 0.0, 1.0),
    "PropRoofBlue": ((0.07, 0.2, 0.55), 0.1, 0.0, 1.0),
    "PropRoofTeal": ((0.03, 0.4, 0.38), 0.1, 0.0, 1.0),
    "PropRoofSlate": ((0.08, 0.09, 0.12), 0.1, 0.0, 1.0),
    "PropThatch": ((0.62, 0.44, 0.15), 0.15, 0.0, 1.0),
    "PropWindow": ((0.25, 0.55, 0.85), 0.04, 0.1, 0.3),
    "PropWindowLit": ((1.0, 0.75, 0.3), 0.0, 1.5, 1.0, (1.0, 0.7, 0.25)),
    "PropTrimWhite": ((0.95, 0.95, 0.93), 0.04, 0.0, 0.9),
    "PropDoor": ((0.35, 0.1, 0.05), 0.1, 0.0, 1.0),
    # metal
    "PropMetal": ((0.45, 0.47, 0.5), 0.06, 0.0, 0.45),
    "PropMetalDark": ((0.07, 0.075, 0.085), 0.06, 0.0, 0.5),
    "PropRust": ((0.4, 0.12, 0.04), 0.16, 0.0, 0.9),
    "PropBrass": ((0.8, 0.5, 0.12), 0.06, 0.0, 0.5),
    # cloth / paint (bright party colours)
    "PropRed": ((0.85, 0.05, 0.05), 0.05, 0.0, 0.85),
    "PropOrange": ((1.0, 0.3, 0.02), 0.05, 0.0, 0.85),
    "PropYellow": ((1.0, 0.72, 0.03), 0.05, 0.0, 0.85),
    "PropGreen": ((0.08, 0.6, 0.12), 0.05, 0.0, 0.85),
    "PropTeal": ((0.02, 0.55, 0.5), 0.05, 0.0, 0.85),
    "PropBlue": ((0.05, 0.25, 0.9), 0.05, 0.0, 0.85),
    "PropPurple": ((0.35, 0.08, 0.75), 0.05, 0.0, 0.85),
    "PropPink": ((1.0, 0.3, 0.5), 0.05, 0.0, 0.85),
    "PropWhite": ((0.9, 0.9, 0.88), 0.04, 0.0, 0.85),
    "PropBlack": ((0.02, 0.02, 0.025), 0.04, 0.0, 0.85),
    "PropCanvas": ((0.85, 0.78, 0.6), 0.08, 0.0, 1.0),
    "PropRope": ((0.55, 0.4, 0.2), 0.1, 0.0, 1.0),
    "PropRubber": ((0.03, 0.03, 0.035), 0.04, 0.0, 0.8),
    # glows
    "PropGlowWarm": ((1.0, 0.65, 0.2), 0.0, 3.0, 1.0, (1.0, 0.6, 0.2)),
    "PropGlowCyan": ((0.2, 0.85, 1.0), 0.0, 3.0, 1.0, (0.2, 0.8, 1.0)),
    "PropGlowPink": ((1.0, 0.25, 0.7), 0.0, 3.0, 1.0, (1.0, 0.2, 0.7)),
    "PropGlowGreen": ((0.3, 1.0, 0.25), 0.0, 3.0, 1.0, (0.3, 1.0, 0.2)),
    "PropFire": ((1.0, 0.35, 0.03), 0.0, 4.0, 1.0, (1.0, 0.3, 0.02)),
    # food / candy (party flavour)
    "PropPumpkin": ((0.95, 0.3, 0.02), 0.1, 0.0, 0.9),
    "PropMushroomRed": ((0.8, 0.04, 0.04), 0.06, 0.0, 0.8),
    "PropMushroomSpot": ((0.95, 0.93, 0.85), 0.04, 0.0, 0.9),
    "PropCrystalPink": ((0.9, 0.2, 0.6), 0.06, 0.8, 0.3, (1.0, 0.3, 0.7)),
    "PropCrystalBlue": ((0.1, 0.4, 0.95), 0.06, 0.8, 0.3, (0.2, 0.5, 1.0)),
    "PropCrystalGreen": ((0.1, 0.8, 0.4), 0.06, 0.8, 0.3, (0.2, 1.0, 0.5)),
}

# Approximate colours (linear) for existing kit instances, for previews only.
EXISTING = {
    "Gold": (1.0, 0.45, 0.02), "Silver": (0.55, 0.58, 0.64), "Rope": (0.5, 0.36, 0.17), "CandyRed": (0.8, 0.03, 0.04),
    "Cream": (0.95, 0.83, 0.6), "Chocolate": (0.12, 0.05, 0.02), "Mint": (0.2, 0.7, 0.35), "Sun": (1.0, 0.6, 0.02),
    "Frosting": (1.0, 0.36, 0.56), "Sponge": (0.75, 0.48, 0.18), "Iron": (0.06, 0.06, 0.07), "Brass": (0.7, 0.42, 0.1),
    "Copper": (0.6, 0.22, 0.08), "Glass": (0.5, 0.75, 0.9), "Hedge": (0.04, 0.25, 0.05), "Lawn": (0.15, 0.45, 0.06),
    "Straw": (0.75, 0.55, 0.2), "Sand": (0.85, 0.65, 0.35), "Cookie": (0.55, 0.3, 0.09), "Sugar": (0.9, 0.9, 0.88),
    "Lilac": (0.45, 0.28, 0.9), "Peach": (1.0, 0.5, 0.3), "Blueberry": (0.08, 0.15, 0.8),
}


def preview_colour(path, extra=None):
    """Linear RGB for a slot material path, used by preview_kit.py."""
    name = path.rsplit("/", 1)[-1].split(".")[0]
    if name.startswith("MI_Kit_"):
        name = name[len("MI_Kit_"):]
    spec = (extra or {}).get(name) or PALETTE.get(name)
    if spec:
        return tuple(spec[0])
    return EXISTING.get(name, (0.5, 0.5, 0.5))
