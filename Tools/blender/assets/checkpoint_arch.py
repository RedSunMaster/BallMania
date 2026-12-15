"""Checkpoint / finish arch: two chunky striped posts and a beam with a front panel.

Arch faces +/-X (racers run along +X); the beam runs along Y. Origin = ground level, centred.
Split into parts because the gate's width varies: posts are placed at +/- Width/2 and the beam
is scaled in Y only (modelled for a gate 800 wide: scale Y = (Width + 100) / 900).
Slots: Post, Stripe (post);  Trim, Panel (beam);  Trim, CheckA, CheckB (finish beam).
TUNE values are at the top.
"""
from kit_lib import *

POST_H = 4.1        # TUNE: post height (m). Beam bottom sits at 4.05
POST_R = 0.46       # TUNE: shaft radius
BEAM_LEN = 9.0      # modelled length; scale Y at placement
BEAM_A, BEAM_B, BEAM_C = 0.38, 0.36, 0.10   # TUNE: half depth, half height, chamfer
PANEL_H = 0.5       # TUNE: panel height
CHECK_COLS = 32     # TUNE: finish checker squares along the beam

POST_SLOTS = {"Post": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Cream",
              "Stripe": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Mint"}
BEAM_SLOTS = {"Trim": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Cream",
              "Panel": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Mint"}
FINISH_SLOTS = {"Trim": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Cream",
                "CheckA": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Chocolate",
                "CheckB": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Cream"}


def build_post(name, seed):
    m = Mesh(name, ["Post", "Stripe"], seed)
    r, rn = POST_R, m.rnd
    # (radius, z, slot of the band ABOVE this ring)
    prof = [
        (0.70, 0.00, None),
        (0.70, 0.16, "Post"),       # plinth
        (0.56, 0.26, "Post"),       # plinth bevel
        (r + 0.04, 0.28, "Post"),   # step to the shaft
        (r + 0.02, 1.15, "Post"),
        (r + 0.06, 1.20, "Stripe"),  # lower band
        (r + 0.06, 1.65, "Stripe"),
        (r + 0.02, 1.70, "Post"),
        (r - 0.03, 2.55, "Post"),    # shaft tapers up
        (r + 0.01, 2.60, "Stripe"),  # upper band
        (r + 0.01, 3.05, "Stripe"),
        (r - 0.03, 3.10, "Post"),
        (r - 0.05, 3.75, "Post"),
        (r + 0.10, 3.82, "Stripe"),  # flared collar under the beam
        (r + 0.10, POST_H, "Stripe"),
    ]
    rings = [add_ring(m, poly_ring(8, rad, rad, z, 22.5, rn, 0.008)) for rad, z, _ in prof]
    cap(m, rings[0], "Post", up=False)
    for k in range(len(prof) - 1):
        bridge(m, rings[k], rings[k + 1], prof[k + 1][2])
    cap(m, rings[-1], "Stripe")
    ob = m.finish()
    col = collision_box(name, (0.95, 0.95, POST_H), (0, 0, POST_H / 2))
    return [ob, col]


def build_beam(name, seed, finish):
    slots = ["Trim", "CheckA", "CheckB"] if finish else ["Trim", "Panel"]
    m = Mesh(name, slots, seed)
    h = BEAM_LEN / 2
    ys = [(-h, 0.78), (-h + 0.22, 1.0), (h - 0.22, 1.0), (h, 0.78)]
    rings = [add_ring(m, section_ring(BEAM_A, BEAM_B, BEAM_C, y, sc)) for y, sc in ys]
    cap(m, rings[0], "Trim", up=False)
    for k in range(3):
        bridge(m, rings[k], rings[k + 1], "Trim")
    cap(m, rings[-1], "Trim")

    # front and back panels, proud of the beam by 3 cm
    length = BEAM_LEN - 0.9
    for sx in (1, -1):
        x1 = sx * (BEAM_A + 0.03)
        cols = CHECK_COLS if finish else 1
        rows = 2 if finish else 1
        cw, rh = length / cols, PANEL_H / rows
        for c in range(cols):
            for rr in range(rows):
                ya, yb = -length / 2 + c * cw, -length / 2 + (c + 1) * cw
                za, zb = -PANEL_H / 2 + rr * rh, -PANEL_H / 2 + (rr + 1) * rh
                slot = ("CheckA" if (c + rr) % 2 else "CheckB") if finish else "Panel"
                v = [m.bm.verts.new(p) for p in ((x1, ya, za), (x1, yb, za), (x1, yb, zb), (x1, ya, zb))]
                m.face(v if sx > 0 else v[::-1], slot)
    ob = m.finish()
    col = collision_box(name, (BEAM_A * 2, BEAM_LEN, BEAM_B * 2), (0, 0, 0))
    return [ob, col]


ASSETS = [
    Asset("SM_Arch_Post", lambda: build_post("SM_Arch_Post", 5), POST_SLOTS),
    Asset("SM_Arch_Beam", lambda: build_beam("SM_Arch_Beam", 5, False), BEAM_SLOTS),
    Asset("SM_Arch_Beam_Finish", lambda: build_beam("SM_Arch_Beam_Finish", 5, True), FINISH_SLOTS),
]
