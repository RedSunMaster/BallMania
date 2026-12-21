"""Two-piece biscuit crock, pivot at foot and lid seam respectively."""
import math
from kit_lib import Mesh, Asset, add_ring, bridge, cap
from dock import loft

KIT = "/Game/BallMania/Art/Stylised/Kit/MI_Kit_"
SLOTS = {k: KIT+v for k,v in dict(Cream="BoardRim", Berry="BoardRed", Honey="BoardYellow",
         Dough="JarCookie", Cocoa="JarChip", Milk="BoardIcon").items()}


SLOTS["Glass"]="/Game/BallMania/Board/Materials/M_BakeryGlass"


def body():
    m=Mesh("SM_Board_BiscuitCrock",SLOTS)
    loft(m,16,[(.64,-.135,"Honey"),(.78,-.08,"Cream"),(.89,.06,"Cream"),(.91,.21,"Honey"),
               (.92,.32,"Honey"),(.90,.37,"Cream"),(.78,.385,"Cream")])
    # An annular collar leaves the mouth open when the lid flies away.
    profile=[(.85,1.38,"Honey"),(.92,1.41,"Honey"),(.92,1.51,"Cream"),(.78,1.59,"Cream"),
             (.72,1.63,"Honey"),(.72,1.68,"Cream"),(.61,1.68,"Dough"),(.61,1.57,"Cream"),(.80,1.38,"Cream")]
    rim=[add_ring(m,[(r*math.cos(i*math.pi/8),r*math.sin(i*math.pi/8),z) for i in range(16)]) for r,z,_ in profile]
    for i,(_,_,slot) in enumerate(profile):
        bridge(m,rim[i],rim[(i+1)%len(rim)],slot)
    # Single convex skin. The back faces are culled by the glass material.
    rings=[add_ring(m,[(r*math.cos(i*math.pi/8),r*math.sin(i*math.pi/8),z) for i in range(16)])
           for r,z in [(.86,.35),(.985,.59),(1,.94),(.96,1.23),(.85,1.42)]]
    for a,b in zip(rings,rings[1:]):bridge(m,a,b,"Glass")
    return [m.finish(True,recalc=False)]


def lid():
    m=Mesh("SM_Board_BiscuitLid",SLOTS)
    loft(m,16,[(.56,-.05,"Dough"),(.73,0,"Honey"),(.89,.04,"Honey"),(.895,.19,"Cream"),
               (.82,.255,"Cream"),(.65,.335,"Cream"),(.39,.412,"Cream"),(.16,.43,"Honey")])
    loft(m,12,[(.13,.41,"Dough"),(.15,.47,"Honey"),(.225,.55,"Honey"),(.25,.66,"Honey"),
               (.22,.78,"Honey"),(.13,.87,"Honey"),(.06,.895,"Honey")])
    return [m.finish(True)]


def filling():
    from mathutils import Matrix, Vector
    m=Mesh("SM_Board_BiscuitFill",SLOTS)
    for layer in range(2):
        for i in range(6):
            a=math.tau*i/6+layer*.49
            start=set(m.bm.verts)
            loft(m,12,[(.25,-.075,"Dough"),(.305,-.042,"Dough"),(.31,.045,"Honey"),(.26,.09,"Honey")])
            for x,y in [(-.145,.055),(.015,.16),(.16,.028),(-.055,-.072),(.10,-.15)]:
                loft(m,6,[(.054,.084,"Cocoa"),(.042,.12,"Cocoa")],(x,y))
            rot=Matrix.Rotation(a,3,'Z') @ Matrix.Rotation(1.32+.14*math.sin(5*a),3,'Y') @ Matrix.Rotation(i*1.3,3,'Z')
            for v in set(m.bm.verts)-start:
                v.co=rot@v.co+Vector((.688*math.cos(a),.688*math.sin(a),.66+layer*.49+.034*math.cos(a*3)))
    for i in range(5):
        loft(m,12,[(.41,.39+i*.19,"Dough"),(.44,.51+i*.19,"Honey"),(.39,.56+i*.19,"Honey")])
    return [m.finish(True)]


def halo():
    m=Mesh("SM_Board_CookieHalo",["Shine"])
    loft(m,20,[(.215,-.015,"Shine"),(.222,0,"Shine"),(.215,.015,"Shine")])
    return [m.finish(True)]


ASSETS=[Asset("SM_Board_BiscuitFill",filling,SLOTS),Asset("SM_Board_CookieHalo",halo,{"Shine":"/Game/BallMania/Art/Stylised/Kit/M_Kit_SparkCore"}),Asset("SM_Board_BiscuitCrock",body,SLOTS),Asset("SM_Board_BiscuitLid",lid,SLOTS)]
