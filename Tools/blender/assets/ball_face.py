"""The thin shell a ball's face is drawn on. 1 unit = 1 m, origin = the ball's centre, forward +X.

  * SM_BallFace   a smooth patch of a sphere 4 mm outside the 0.25 m ball, SPAN degrees each way in azimuth and elevation.
                  UV: u = 0.5 + azimuth/100, image v = 0.5 - elevation/100 (Saved/Customise2/CONTRACT.md), so one cell of a face
                  sheet covers it. M_BallFace cuts the drawing out; BP_BallWear turns it a few degrees.

The only smooth mesh in the kit: it has to lie on the ball, which is round.
"""
import math
from kit_lib import *

RADIUS, SPAN, STEPS = 0.254, 48.0, 16


def build():
    m = Mesh("SM_BallFace", ["Face"])
    uv = m.bm.loops.layers.uv.new("UVMap")
    deg = [-SPAN + 2 * SPAN * i / STEPS for i in range(STEPS + 1)]
    where = {}
    grid = []
    for el in deg:
        row = []
        for az in deg:
            a, e = math.radians(az), math.radians(el)
            v = m.bm.verts.new((RADIUS * math.cos(e) * math.cos(a), RADIUS * math.cos(e) * math.sin(a), RADIUS * math.sin(e)))
            where[v] = (0.5 + az / 100, 0.5 + el / 100)         # Blender's v runs up
            row.append(v)
        grid.append(row)
    for r in range(STEPS):
        for c in range(STEPS):
            f = m.face((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]), "Face")
            for loop in f.loops:
                loop[uv].uv = where[loop.vert]
    ob = m.finish(recalc=False)
    for p in ob.data.polygons:
        p.use_smooth = True
    return [ob]


ASSETS = [Asset("SM_BallFace", build, {"Face": "/Game/BallMania/Art/Stylised/M_BallFace"})]
