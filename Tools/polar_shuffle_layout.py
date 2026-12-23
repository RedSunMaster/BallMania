"""Polar Shuffle scenery, placed by polar_shuffle_scenery.py. Everything the dressing adds, swaps and lights. Unreal cm; z is measured from the floor (world Z 2000).
Tags do the work: Extension / NoExtension follow the sheet width, PSh_* are read by BP_PSh_Sheet every frame."""
E = 'SM_FjordEnv_'
PINE, POLE, FLAG, BERG = 'SM_Frost_SnowPine', 'SM_Fjord_FlagPole', 'SM_Fjord_Pennant', 'SM_Fjord_Berg'
HIDE = ('SM_Fjord_Sea',)
HIDE_AT = (('SM_Fjord_Berg', 900, -3150), ('SM_Fjord_Berg', 2000, 3480))      # they would stand inside the new land
# colours of pieces already in the map, set as overrides on their actors (no shared material changes)
SNOW, BERGY = {'Snow': 'FjordSnow'}, {'Ice': 'FjordBerg'}
BANDS = dict(B1='FjordBand1', B2='FjordBand2', B3='FjordBand3', B5='FjordBand5', Num='FjordNumber')
RECOLOUR = {'SM_Fjord_Snow': SNOW, 'SM_Fjord_Ice': dict(Ice='FjordIce', Side='FjordBerg'), 'SM_Fjord_Strip': dict(Snow='FjordSnow', Ice='FjordIce', Side='FjordBerg'),
            'SM_Fjord_Floe': dict(Ice='FjordIce', Side='FjordBerg'), 'SM_Fjord_BandsLong': BANDS, 'SM_Fjord_BandsShort': BANDS,
            'SM_Fjord_Bank': dict(Snow='FjordSnow', Ice='FjordBerg'), 'SM_Fjord_Cliff': dict(Rock='FjordRock', Snow='FjordSnowLight'),
            'SM_Fjord_Chunk': BERGY, 'SM_Fjord_Berg': {'Berg': 'FjordBerg'}, 'SM_Fjord_FlagPole': {'Wood': 'PropWoodDark'}}
LIGHT = dict(
    DirectionalLight=dict(pitch=-41, yaw=-62, intensity=5.2, colour=(1, .85, .64)),
    FillLight=dict(pitch=-30, yaw=128, intensity=1.0, colour=(.62, .74, 1), shadows=False),
    SkyLight=dict(intensity=1.5, colour=(.82, .88, 1)),
    ExponentialHeightFog=dict(z=-600, density=.004, falloff=.06, start=9000, opacity=.45, colour=(.74, .79, .80)))
SKY = dict(horizon=(.74, .78, .76), top=(.20, .42, .60), radius=60000)

# height of the snow under pieces that stand on it, measured on the meshes: 'x,y' -> z
GROUND = {"1180,3420": -4, "560,3010": 3, "1560,3180": -6, "1840,3560": 37, "900,-3480": 44, "1620,-3720": 49, "180,-3240": 41, "1300,-3270": 7, "-760,3060": 25, "-1080,3260": 23, "-560,3480": 11, "-1500,3040": 20, "-1750,3350": 23, "120,3120": 5, "-930,3900": 20, "640,3680": -14, "-2100,3100": 51, "1500,3900": 18, "900,4080": 42, "2050,3950": 27, "250,3950": 3, "-1260,-2760": 25, "-1530,-3200": 13, "-600,-2740": 15, "-1880,-2720": 34, "-1150,-4080": 17, "560,-4060": 48, "-2150,-3380": 11, "1250,-4150": 24, "-420,-3500": 4, "2080,-4080": 12, "2000,-3420": 23, "-120,-3950": -9, "330,2820": 4, "860,3080": 13, "-480,3010": 35, "420,-2920": 8, "1180,-3150": -4, "-1010,-2540": 7, "-1850,2560": 3, "1950,3260": -181, "-330,2520": -7, "-1290,2530": 9, "-430,-2520": 8, "-1660,-2510": 1, "1400,3560": 28, "640,-3180": 27}


def rows():
    out = []

    def add(mesh, x=0, y=0, z=0, yaw=0, scale=1, tags=(), over=None, shadow=True):
        out.append(dict(mesh=mesh, x=x, y=y, z=z, yaw=yaw, scale=scale, tags=tuple(tags), over=over or {}, shadow=shadow))
    # --- floors: flat paint, never thicker than 2 cm
    add(E+'SnowFloor', shadow=False); add(E+'IceFloor', shadow=False)
    for s in (-1, 1):
        for k in ('SnowFloorSide', 'IceFloorSide'): add(E+k, 0, 1600*s, scale=(1, -s, 1), tags=('Extension',), shadow=False)
    for wide, tag in ((1, 'PSh_Narrow'), (1.375, 'PSh_Wide')):
        for k in ('Long', 'Short'): add(E+'Paint'+k, scale=(1, wide, 1), tags=(tag, 'PSh_Bands'+k), shadow=False)
        half = 1675 if wide == 1 else 2275
        for s in (-1, 1): add(E+'BankEnd', 0, s*half, scale=(1, -s, 1), tags=(tag, 'PSh_Floe'))   # sinks with the floe
    # --- low flags: the tall ones leave the top of the screen inside 40 m. On the bank's outer slope, so no cloth hangs over the ice
    for half, tag in ((1600, 'NoExtension'), (2200, 'Extension')):
        for s in (-1, 1):
            for x in (-1050, -380, 520, 1050, 1950, 2430):
                add(POLE, x, s*(half+158), 0, 0, (1, 1, .62), (tag,), {'Wood': 'PropWoodDark'})
                add(FLAG, x, s*(half+158), 243, 90, 1, (tag, 'PSh_Flag'))
            y = s*(half+75+98)
            for x in range(200, 3400, 400): add(E+'IceFoot', x, y, -300, 0, (1, -s, 1), (tag,), shadow=False)
        for i in range(8 if half == 1600 else 11):
            y = -half+200+i*400
            add(E+'IceFoot', 3195, y, -300, -90, 1, (tag,), shadow=False)
    # --- the run-up is cut through a snowfield
    add(E+'Shore_L'); add(E+'Shore_R')
    # +Y (right on screen): igloo, snowman, sled. -Y (left): cabins and a boat. So the two sides never look alike
    add('SM_Frost_Igloo', 1180, 3420, 0, -150, 1.6)
    add('SM_Frost_Snowman', 560, 3010, 0, -150, 1.5); add('SM_Frost_Sled', 1560, 3180, 0, 35, 1.5); add('SM_Frost_Snowman', 1840, 3560, 0, 170, 1.25)
    for x, y, yaw, s in ((900, -3480, 100, 1), (1620, -3720, 118, 1.1), (180, -3240, 92, .95)): add(E+'Cabin', x, y, 0, yaw, s)
    add('SM_Harbour_Rowboat', 1300, -3270, 0, 30, 1.25)
    for i, (x, y) in enumerate(((-760, 3060), (-1080, 3260), (-560, 3480), (-1500, 3040), (-1750, 3350), (120, 3120), (-930, 3900), (640, 3680), (-2100, 3100), (1500, 3900), (900, 4080), (2050, 3950), (250, 3950),
                                (-1260, -2760), (-1530, -3200), (-600, -2740), (-1880, -2720), (-1150, -4080), (560, -4060), (-2150, -3380), (1250, -4150), (-420, -3500), (2080, -4080), (2000, -3420), (-120, -3950))):
        add(PINE, x, y, 0, 47*i, 1.0+.22*((i*5) % 4))
    for i, (x, y) in enumerate(((330, 2820), (860, 3080), (-480, 3010), (420, -2920), (1180, -3150), (-1010, -2540), (-1850, 2560), (1950, 3260))):
        add('SM_Frost_SnowRock_'+'AB'[i % 2], x, y, -12, 71*i, 1.0+.3*(i % 3))
    for i, (x, y) in enumerate(((-330, 2520), (-1290, 2530), (-430, -2520), (-1660, -2510), (1400, 3560), (640, -3180))): add('SM_Frost_Drift_'+'AB'[i % 2], x, y, -8, 60*i, 1.7)
    # --- the bay. From the start row the ice hides all water nearer than about 97 m
    add(E+'Sea', z=-300, shadow=False)
    for i, (x, y, s) in enumerate(((4300, -900, 1.1), (4750, 700, .9), (5400, -2100, 1.3), (5300, 1900, 1.2), (6300, -300, 1.4), (7000, 1500, 1.1), (7600, -1500, 1.5),
                                   (9200, 600, 1.7), (10800, -900, 1.9), (12600, 1700, 2.0), (1500, -2600, .7), (2900, -3150, 1.1), (3000, 3050, .9), (2300, 2750, .7))):
        add(E+'Drift', x, y, -300, 53*i, s)
    for i, (x, y, s) in enumerate(((9300, -3300, (1.5, 1.3, .62)), (10100, -2500, (.9, .9, .4)), (12800, 2400, (1.9, 1.6, .7)), (16500, -900, (1.2, 1.2, .5)), (17500, 5600, (1.6, 1.5, .95)), (18500, 6900, (1.2, 1.2, .5)), (15500, -6300, (2.2, 1.7, .8)))):
        add(BERG, x, y, -315, 67*i, s, over={'Berg': 'FjordBerg'})
    add(E+'Skerry', 25500, 2300, -300, 20, 1.3, shadow=False)
    add('SM_Harbour_Lighthouse', 25500, 2300, -45, 180, .72, shadow=False)
    for x, y, yaw, s in ((22000, -11500, 65, (1.2, 1.3, .5)), (31500, -9000, 35, (1.4, 1.3, .62)), (22500, 12200, 110, (1.3, 1.4, .55)), (32500, 12300, 145, (1.3, 1.2, .6))): add(E+'Headland', x, y, -300, yaw, s, shadow=False)
    for i, (x, y, z) in enumerate(((14000, -5200, 5200), (17500, 2500, 6300), (11000, 8800, 5600), (-9000, -6500, 6000), (-10500, 5200, 5400))):
        add('SM_Vista_CloudPuff_'+'AB'[i % 2], x, y, z, 80*i, 1.9, over={'Cloud': 'FjordSnowLight'}, shadow=False)
    for r in out:
        k = '%d,%d' % (r['x'], r['y'])
        if k in GROUND: r['z'] = GROUND[k]
    return out
