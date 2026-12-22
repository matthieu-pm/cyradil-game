"""Briarwell and the west. Layout is in metres east and north of the well."""
import math
import random
from collections import defaultdict

import bpy
import numpy as np
from blocks import scene, box, block, mesh, pick, rand, rgba, verts, faces, colors, teal, brass, gold, iron

CELL = 48
# The walkable country, and the wooded fringe the camera sees past it.
WEST, EAST, SOUTH, NORTH = -432, 192, -192, 240
X0, X1, Y0, Y1 = WEST-CELL, EAST+CELL, SOUTH-CELL, NORTH+CELL
BRIDGE = -7
ISLE = 45
fords = [-110, 105]
rock = ['737375','8d897d','999182','817d76']
stone = ['998f7d','bfb399','b6a387','918982','ada18d']
leaf = ['54813b','799647','95aa4c','6b943d']
soil = ['ac8153','ba905d','b88750','ad8658']
groups = defaultdict(list)


def ramp(v, a, b):
    t = np.clip((v-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def spine(y):
    """The river's middle, before it parts around the island."""
    for f in fords:
        if abs(y-f) <= 5:
            return spine_at(f)
        if abs(y-f) < 17:
            return spine_at(f)+(spine_at(y)-spine_at(f))*(abs(y-f)-5)/12
    return spine_at(y)


def spine_at(y):
    return float(ramp(abs(y), 62, 130)*(17*math.sin(y/37)+5*math.sin(y/15)))


def channels(y):
    """West centre, half width, east centre, half width."""
    def side(s, v):
        return spine(v)+s*ISLE*(1-float(ramp(abs(v), 33, 88)))
    found = []
    for s in (-1, 1):
        slope = (side(s, y+1)-side(s, y-1))/2
        found += [side(s, y), 6*math.sqrt(1+slope*slope)]
    return found


banks = {y: channels(y) for y in range(Y0, Y1+2)}


def bend(x):
    return 2.4*np.sin((np.abs(x)+10)/15)*np.clip((np.abs(x)-55)/12, 0, 1)


west_lanes = {-45: 4, -26: -2, -7: 0, 12.5: 2, 32: -3, 51.5: 2}
east_lanes = {-26: 2, -7: 0, 12.5: -1, 32: 3}
west_columns = [-66, -80.5, -97, -111.5, -126]
east_columns = [67, 81.5, 98, 112.5]


def lot(lane, column):
    """Centre of the lot north of a lane."""
    x = (west_columns if column < 0 else east_columns)[abs(column)-1] + (west_lanes if column < 0 else east_lanes)[lane]
    x = round(x)
    return x, round(lane+8+float(bend(x)))


# Lots are numbered from the bridges outward: the guild's parcels first, then the family cottages.
parcels = [(-26,-2),(12.5,-1),(12.5,-2),(-26,-3),(32,-1),(32,-2),(-7,-3),(12.5,-3),(-26,-4),(-45,-1),(32,-3),(-7,-4),(51.5,-1),(12.5,-4),
           (-7,2),(12.5,2),(-26,1),(-26,2),(32,1),(32,2),(12.5,3),(-7,3),(-26,4)]
homes = [(-45,-2),(-7,-5),(32,-4),(51.5,-3),(-26,-5),(-45,-4),(32,-5),(51.5,-5),(-26,3),(12.5,4),(32,4)]
plots = [(*lot(*p), 12, 12) for p in parcels+homes]
fixed_lots = {'Forge': lot(-26,-1), 'West': lot(12.5,-5), 'South': lot(-45,-3), 'Home': lot(12.5,1), 'Garden': lot(-7,1)}
GATE = (-142, round(-7+float(bend(-142))))

# Named places: east, north, radius of level ground, change in height.
places = {
    'BrambleKiln': (-185, -106, 17, 1),
    'SwallowPit': (-325, -132, 11, -9),
    'CrockMeadow': (-346, -4, 26, 0),
    'BuriedOven': (-270, 104, 13, 0),
    'TallowCopse': (-136, 160, 13, 3),
    'WhiteDen': (-166, 214, 9, 6),
    'TollCamp': (128, 152, 15, 2),
    'HermitHut': (-398, 118, 9, 4),
    'OldTower': (-240, -26, 9, 6),
    'StandingStones': (-398, -106, 11, 7),
    'FallenChapel': (112, -142, 12, 2),
    'MirrorMere': (-222, 44, 15, 0),
    'LoneOak': (-338, 190, 8, 7),
    'BeeField': (132, -78, 10, 1),
    'Rockfall': (182, 0, 7, 0),
    'QuarryYard': (-290, -118, 7, 0),
}
MERE = places['MirrorMere']
nodes = {
    'square': (0, -7), 'hall': (0, 19), 'town': (-16, -36), 'shrine': (19, -32),
    'westisle': (-37, BRIDGE), 'westbank': (-56.5, BRIDGE), 'eastisle': (37, BRIDGE), 'eastbank': (56.5, BRIDGE),
    'gate': GATE, 'fork': (-192, -32), 'kiln': (-185, -92), 'pit': (-297, -126), 'meadow': (-324, -8),
    'oven': (-270, 96), 'copse': (-138, 152), 'den': (-165, 205), 'hermit': (-396, 110), 'stones': (-390, -98),
    'camp': (120, 142), 'chapel': (110, -132), 'mere': (-205, 36), 'tower': (-237, -36), 'rocks': (176, -1),
    'fordw': (-24, 104), 'forde': (30, 106), 'southw': (-22, -111), 'southe': (30, -109), 'oak': (-334, 182), 'bees': (124, -84),
}
exits = {'north': (-60,Y1), 'south': (-45,Y0), 'east': (X1,-3)}
paths = []


def road(width, kind, *points, gate='-'):
    """A smoothed way through the control points. Shared points become crossroads."""
    p = [np.array(nodes[q] if isinstance(q, str) else q, float) for q in points]
    line = [tuple(p[0])]
    for i in range(len(p)-1):
        a, b, c, d = p[max(0,i-1)], p[i], p[i+1], p[min(len(p)-1,i+2)]
        steps = max(1, round(np.linalg.norm(c-b)/4))
        for k in range(1, steps+1):
            t = k/steps
            q = .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
            line.append(tuple(np.round(q if k < steps else c, 2)))
    paths.append((width, kind, gate, line))


def on(lane, x):
    return x, round(lane+float(bend(x)), 2)


def streets():
    links = {-1: [-56.5, -89, -135], 1: [56.5, 90, 121]}
    for s, lanes, columns in [(-1, west_lanes, west_columns), (1, east_lanes, east_columns)]:
        cross = {n: [links[s][0], links[s][1]+off, links[s][2]+off/2] for n, off in lanes.items()}
        cross[-7] = links[s]
        for n in lanes:
            marks = cross[n]
            for a, b in zip(marks, marks[1:]):
                inner = [x for x in range(math.ceil(min(a,b))+4, math.floor(max(a,b))-3) if x % 6 == 0]
                inner.sort(reverse=s < 0)
                road(2.1 if n == -7 else 1.6, 'paved' if n == -7 else 'dirt', on(n,a), *[on(n,x) for x in inner], on(n,b))
        order = sorted(lanes)
        for low, high in zip(order, order[1:]):
            for k in range(3):
                a, b = on(low,cross[low][k]), on(high,cross[high][k])
                middle = links[s][k]+lanes[low]*(k > 0)*(1 if k < 2 else .5)
                road(1.5, 'dirt', a, (middle, (a[1]+b[1])/2+1), b)
    return links


def survey_roads():
    streets()
    road(2.3, 'paved', 'square', (-20,-7.5), 'westisle')
    road(2.3, 'paved', 'square', (20,-7.5), 'eastisle')
    road(2, 'bridge', 'westisle', 'westbank', gate='WestBridge')
    road(2, 'bridge', 'eastisle', 'eastbank', gate='EastBridge')
    # The bank streets bend a hand's width away from the bridge ends.
    road(2, 'paved', 'westbank', on(-7,-56.5))
    road(2, 'paved', 'eastbank', on(-7,56.5))
    road(2.4, 'paved', 'square', (-5.6,-2), (-5,5), (0,11), 'hall')
    road(2.4, 'paved', 'square', (5.6,-2), (5,5), (0,11))
    road(1.8, 'paved', 'square', (-3,-18), (-5,-30), (-9,-36), 'town')
    road(1.6, 'paved', 'square', (9,-17), (12,-28), 'shrine')
    road(1.4, 'dirt', (-20,-7.5), (-25,-3), (-30,2))
    road(1.4, 'dirt', (20,-7.5), (27,4), (31,16), (24,34), (10,40))
    road(2, 'dirt', on(-7,-135), 'gate', (-160,-13), (-177,-22), 'fork')
    road(1.5, 'dirt', 'fork', (-196,-55), (-189,-76), 'kiln')
    road(1.3, 'trail', 'kiln', (-209,-104), (-237,-126), (-268,-131), 'pit')
    road(1.6, 'dirt', 'fork', (-215,-46), (-237,-48), (-268,-38), (-297,-18), 'meadow')
    road(1.2, 'trail', (-237,-48), 'tower')
    road(1.2, 'trail', 'pit', (-303,-88), (-331,-72), (-344,-45), 'meadow')
    road(1.2, 'trail', (-331,-72), (-362,-80), 'stones')
    road(1.4, 'dirt', 'meadow', (-326,35), (-311,65), (-290,84), 'oven')
    road(1.2, 'trail', 'meadow', (-362,38), (-388,75), 'hermit')
    road(1.2, 'trail', 'hermit', (-385,142), (-360,166), 'oak')
    road(1.2, 'trail', 'oak', (-310,165), (-296,130), (-289,102), 'oven')
    road(1.4, 'dirt', 'oven', (-244,95), (-208,112), (-172,136), 'copse')
    road(1.2, 'trail', 'fork', (-201,-2), 'mere', (-206,72), (-208,112))
    road(1.3, 'dirt', 'copse', (-112,131), (-98,98), on(51.5,-87))
    road(1.2, 'trail', 'copse', (-126,178), (-142,196), 'den')
    road(1.5, 'dirt', on(51.5,-56.5), (-53,78), (-42,98), 'fordw')
    road(1.5, 'ford', 'fordw', 'forde')
    road(1.5, 'dirt', 'forde', (47,92), (56,68), on(32,56.5))
    road(1.4, 'dirt', 'forde', (66,111), (96,122), 'camp')
    road(1.5, 'dirt', on(-26,56.5), (60,-52), (74,-84), (98,-114), 'chapel')
    road(1.2, 'trail', (74,-84), (98,-80), 'bees')
    road(1.4, 'dirt', 'chapel', (74,-128), (50,-112), 'southe')
    road(1.5, 'ford', 'southe', 'southw')
    road(1.4, 'dirt', 'southw', (-58,-104), (-88,-92), (-130,-98), (-160,-100), 'kiln')
    road(1.4, 'dirt', on(-45,-85), (-86,-68), (-88,-92))
    road(2, 'dirt', on(-7,121), (140,-6), (160,-3), 'rocks')
    # Three ways out into the wider world.
    road(1.8, 'dirt', 'fordw', (-38,146), (-58,192), (-64,242), exits['north'])
    road(1.8, 'dirt', 'southw', (-28,-146), (-42,-192), exits['south'])
    road(2, 'dirt', 'rocks', (206,-4), exits['east'])


survey_roads()


def grid():
    y, x = np.mgrid[Y0:Y1+1, X0:X1+1]
    return x.astype(float), y.astype(float)


def distances(px, py, kinds=None):
    """Distance past the edge of the nearest road at every point."""
    best = np.full(px.shape, 99.)
    west, south = px[0,0], py[0,0]
    for width, kind, _, line in paths:
        if kinds and kind not in kinds:
            continue
        for (ax,ay),(bx,by) in zip(line, line[1:]):
            i0, i1 = [int(np.clip(f(v)-west+s*14, 0, px.shape[1])) for f,v,s in [(math.floor,min(ax,bx),-1),(math.ceil,max(ax,bx),1)]]
            j0, j1 = [int(np.clip(f(v)-south+s*14, 0, px.shape[0])) for f,v,s in [(math.floor,min(ay,by),-1),(math.ceil,max(ay,by),1)]]
            if i0 >= i1 or j0 >= j1:
                continue
            area = np.s_[j0:j1, i0:i1]
            ux, uy = bx-ax, by-ay
            t = np.clip(((px[area]-ax)*ux+(py[area]-ay)*uy)/max(1e-6, ux*ux+uy*uy), 0, 1)
            gap = np.hypot(px[area]-ax-ux*t, py[area]-ay-uy*t)-width
            best[area] = np.minimum(best[area], gap)
    return best


def wetness(px, py):
    """Distance from the nearest channel's middle, measured across the current."""
    rows = np.clip(np.floor(py).astype(int), Y0, Y1)
    table = np.array([banks[r] for r in range(Y0, Y1+1)])[rows-Y0]
    return np.minimum(np.abs(px-table[...,0])/(table[...,1]/6), np.abs(px-table[...,2])/(table[...,3]/6))


def village(px, py):
    """Zero across Briarwell, rising to one in open country."""
    return ramp(np.maximum.reduce([px-124, -146-px, py-70, -52-py]), 0, 34)


def layout():
    x, y = grid()
    bank = wetness(x, y)
    base = 7+5*np.sin(x/34+y/39)+3*np.sin(y/16)*np.cos(x/22)+2*np.sin(x/14)
    base += 6*ramp(-x, 180, 400)+3*np.sin(x/57-y/41)
    for a, b, h, r in [(-274,144,15,27),(-172,240,13,34),(-398,-122,9,30),(-398,150,9,34),(-338,206,7,26),(140,186,11,34),
                       (-240,-14,5,20),(-430,10,9,40),(124,-172,8,30),(-90,215,9,36),(-300,-180,10,36)]:
        base += h*np.exp(-((x-a)**2+(y-b)**2)/(r*r))
    base *= np.clip((bank-9)/52, 0, 1)*village(x, y)
    base = np.maximum(base, 0)
    a, b, r, _ = places['SwallowPit']
    pit = np.hypot((x-a)/1.15, y-b)
    base -= 10*(1-ramp(pit, r, 40))
    fixed = np.full(x.shape, np.nan)
    fixed[village(x, y) == 0] = 0
    fixed[bank <= 9] = 0
    level = {}
    for name, (a, b, r, lift) in places.items():
        level[name] = np.hypot(x-a, y-b) <= r
        fixed[level[name]] = base[b-Y0, a-X0]+(0 if name == 'SwallowPit' else lift*.5)
    z = np.where(np.isnan(fixed), base, fixed)
    for _ in range(26):
        z = np.where(np.isnan(fixed), (z*4+np.roll(z,1,0)+np.roll(z,-1,0)+np.roll(z,1,1)+np.roll(z,-1,1))/8, fixed)
        for view in (z, z.T):
            for rows in (view, view[::-1]):
                for i in range(1, len(rows)):
                    np.minimum(rows[i], rows[i-1]+.34, out=rows[i])
        for region in level.values():
            fixed[region] = z[region].min()
            z[region] = fixed[region]
    z -= np.clip((7-bank)*.415, 0, 1.66)
    for f in fords:
        z = np.where((np.abs(y-f) <= 3) & (bank < 7), np.maximum(z, -.87), z)
    a, b, r, _ = MERE
    pool = np.hypot(x-a, y-b)
    z -= .62*(1-ramp(pool, r-6, r-2))
    # Outside the walkable country the ground is drawn in two-metre cells, so its odd points must lie on them.
    outer = (x < WEST) | (x > EAST) | (y < SOUTH) | (y > NORTH)
    edge = (x <= WEST) | (x >= EAST) | (y <= SOUTH) | (y >= NORTH)
    odd = (x % 2 == 1) & (y % 2 == 0) & edge
    z = np.where(odd, (np.roll(z,1,1)+np.roll(z,-1,1))/2, z)
    odd = (x % 2 == 0) & (y % 2 == 1) & edge
    z = np.where(odd, (np.roll(z,1,0)+np.roll(z,-1,0))/2, z)
    odd = (x % 2 == 1) & (y % 2 == 1) & outer
    z = np.where(odd, (np.roll(np.roll(z,1,0),1,1)+np.roll(np.roll(z,-1,0),-1,1))/2, z)
    return np.round(z*100, 1), distances(x, y)


def height(x, y):
    i, j = min(math.floor(x), X1-1), min(math.floor(y), Y1-1)
    u, v = x-i, y-j
    a, b = heights[j-Y0, i-X0:i-X0+2]
    c, d = heights[j-Y0+1, i-X0:i-X0+2]
    return float(a+(b-a)*u+(d-b)*v if u >= v else a+(c-a)*v+(d-c)*u)


def tile(points, tint):
    n = len(verts)
    verts.extend(points)
    faces.append((n,n+1,n+2,n+3))
    colors.extend(rgba(tint)*4)


zones = [
    # Name, east, north, inner and outer radius, ground colours.
    ('kiln', -185, -106, 20, 46, ['a98a5b','9d8453','8c7c4d','b39763','94864f']),
    ('pit', -325, -132, 38, 54, ['c4b48d','b7a680','a99e7c','cbbf9d']),
    ('meadow', -346, -4, 40, 74, ['a89a45','b5a24c','9a9544','c0a653','8e913f']),
    ('oven', -270, 112, 18, 44, ['7f7258','75694f','8b7a5c','6b6049']),
    ('copse', -136, 164, 40, 72, ['4c5c33','566437','465530','5f6a3b','6a643c']),
    ('den', -166, 214, 14, 36, ['6e705a','7b7a66','62664f']),
    ('stones', -398, -106, 16, 40, ['6f8a56','7c9763','658052']),
    ('camp', 128, 152, 16, 34, ['9a8352','8d7a4c','a58c5a']),
    ('chapel', 112, -142, 14, 32, ['73854b','7f8f55','8b9a63']),
]
meadow = ['697e3e','6e8541','778f44','819246','839b4d','889e52','91a554']


def surface():
    rng = random.Random(46)
    middle = np.meshgrid(np.arange(X0,X1)+.5, np.arange(Y0,Y1)+.5)
    gaps = distances(*middle)
    wet = wetness(*middle)
    names = []
    pit = places['SwallowPit']

    def paint(i, j):
        """Pigment of the square metre whose south-west corner is i, j."""
        x, y = i+.5, j+.5
        r, c = j-Y0, i-X0
        slope = max(abs(heights[r,c+1]-heights[r,c]), abs(heights[r+1,c]-heights[r,c]))
        if wet[r,c] < 6 or math.hypot(x-MERE[0], y-MERE[1]) < MERE[2]-3:
            return rng.choice(rock)
        if gaps[r,c] < rng.uniform(-.35,.7):
            return rng.choice(soil)
        for name, a, b, near, far, palette in zones:
            d = math.hypot(x-a, y-b)
            if d < far and rng.random() < 1-(d-near)/(far-near):
                if name == 'pit' and d > 12:
                    depth = heights[r,c]
                    seam = (depth+130+40*math.sin(math.atan2(y-b,x-a)*5)) % 360
                    if slope > 14 and seam < 95:
                        return rng.choice(['7f9aa6','8ca7b0','738d9b'])
                    if slope > 14:
                        return rng.choice(['c9b483','bda676','d2c194','a58f66'])
                if name == 'meadow' and math.floor(y+2*math.sin(x/9)) % 4 == 0:
                    return rng.choice(['8d6f3f','987846'])
                return rng.choice(palette)
        if slope > 29 and rng.random() < .55:
            return rng.choice(rock)
        wave = math.sin(i/9+j/13)+math.cos(j/5-i/16)+math.sin(i/27-j/30)
        index = round(3+wave*.75+rng.uniform(-1.3,1.3))
        return meadow[max(0,min(6,index))]

    for west in range(X0, X1, CELL):
        for south in range(Y0, Y1, CELL):
            step = 1 if WEST <= west < EAST and SOUTH <= south < NORTH else 2
            n = CELL//step+1
            for j in range(n):
                for i in range(n):
                    a, b = west+i*step, south+j*step
                    verts.append((a*100, b*100, heights[b-Y0,a-X0]))
            for j in range(n-1):
                for i in range(n-1):
                    k = j*n+i
                    faces.extend(((k,k+1,k+n+1),(k,k+n+1,k+n)))
                    colors.extend(rgba(paint(west+i*step, south+j*step))*6)
            names.append(mesh(f'Hills{len(names)}').name)
    return names


def scatter(name, x, y):
    x, y = round(x*100), round(y*100)
    groups[name].append((x, y, height(x/100, y/100)))


def instances(name):
    obj = mesh(name)
    if not groups[name]:
        return
    data = bpy.data.meshes.new(name+' sites')
    data.from_pydata(groups[name], [], [])
    sites = bpy.data.objects.new(name+' sites', data)
    scene.collection.objects.link(sites)
    sites.instance_type = 'VERTS'
    obj.parent = sites


def brook():
    surface_tiles, glints, rows = [], [], []
    light = ['4da399','52aaa0','58afa2','5db4a4']
    blue = ['227083','207889','237b8c','24788b']
    low, high = Y0, Y1

    def reach(y):
        """Outer and inner edges of both channels. They meet midstream where the river is whole."""
        xw, hw, xe, he = banks[y]
        middle = (xw+xe)/2
        return [(xw-hw, min(xw+hw, middle)), (max(xe-he, middle), xe+he)]

    for j in range(low, high+1):
        rows.append((j, *banks[j]))
    for j in range(low, high):
        now, after = reach(j), reach(j+1)
        ford = any(abs(j+.5-f) < 3 for f in fords)
        whole = now[0][1] >= now[1][0]-.01
        for s in (0, 1):
            (a, b), (c, d) = now[s], after[s]
            n = max(3, round(max(b-a, d-c)))
            for i in range(n):
                t, u = i/n, (i+1)/n
                x = a+(b-a)*(t+u)/2
                xc, hc = banks[j][s*2:s*2+2]
                tint = pick(light if ford or abs(x-xc)/hc > .5 else blue)
                surface_tiles.append(([((a+(b-a)*t)*100,j*100,-78),((a+(b-a)*u)*100,j*100,-78),
                                       ((c+(d-c)*u)*100,j*100+100,-78),((c+(d-c)*t)*100,j*100+100,-78)],tint))
            for i in range(2):
                glints.append((100*random.uniform(a+.6,b-.2), j*100+rand(0,100), -77, rand(6,15), rand(29,82), 2, pick(['85cec2','5bb8b4','92d0c3'])))
            for edge, side in [(a if s == 0 else b, -1 if s == 0 else 1)]+([] if whole else [(b if s == 0 else a, 1 if s == 0 else -1)]):
                if ford:
                    for i in range(3):
                        box((edge-side*rand(40,260)/100)*100, j*100+rand(0,80), -83, rand(45,76), rand(35,65), 19, pick(stone))
                elif not (-ISLE-9 < edge < ISLE+9 and abs(j+.5-BRIDGE) < 3):
                    for _ in range(rand(1,3)):
                        x = edge*100+side*rand(-105,20)
                        box(x, j*100+rand(0,60), height(x/100,j), rand(49,87), rand(61,131), rand(58,99), pick(rock))
                    if rand(0,2):
                        scatter('Reeds', edge-side*.25, j)
    for j in range(low, high-1, 2):
        if any(abs(j+1-f) < 4 for f in fords):
            continue
        (a, b), (c, d) = reach(j+1)
        spans = [(a, d)] if b >= c-.01 else [(a, b), (c, d)]
        for a, b in spans:
            if abs(j+1-BRIDGE) < 2.6 and abs(a) < ISLE+9:
                continue
            block((a+b)*50, j*100+100, max(120, (b-a)*100-310), 202, 450).location.z = 25
    mesh('Banks')
    a, b, r, _ = MERE
    level = height(a, b)+44
    for i in range(math.floor(a-r), math.ceil(a+r)):
        for j in range(math.floor(b-r), math.ceil(b+r)):
            if math.hypot(i+.5-a, j+.5-b) < r-1.5:
                surface_tiles.append(([(i*100,j*100,level),(i*100+100,j*100,level),(i*100+100,j*100+100,level),(i*100,j*100+100,level)],
                                      pick(light if math.hypot(i-a, j-b) > r-6 else blue)))
    for k in range(80):
        t = random.uniform(0, math.tau)
        x, y = a+(r-1.4)*math.cos(t), b+(r-1.4)*math.sin(t)
        if roads[round(y)-Y0, round(x)-X0] > 3:
            if k % 3:
                scatter('Reeds', x, y)
            else:
                box(x*100, y*100, height(x,y)+4, rand(44,90), rand(44,90), rand(30,70), pick(rock))
    mesh('Shore')
    for points, tint in surface_tiles:
        tile(points, tint)
    mesh('River')
    for glint in glints:
        box(*glint)
    mesh('PreviewGlints')['preview'] = True
    box(0,0,0,5,5,8,'b8f5f4')
    mesh('Droplet', hidden=True)
    return rows, (a, b, r-1.5, level)


def stones(x, y, w, d, seed=None):
    box(x, y, 1, w, d, rand(4,7), pick(stone))


def paving():
    """Cobbles over the island's paths and the main street."""
    for j in range(-86, 48):
        y = j*46
        for i in range(-210, 200):
            x = i*68+(j%2)*34
            a, b = x/100, y/100
            if abs(b-BRIDGE) < 5 and 36.6 < abs(a) < 53.4:
                continue
            if not (-39 < b < 22 or (abs(a) > 50 and abs(b+7) < 7)):
                continue
            gap = float(paved[round(b)-Y0, round(a)-X0])
            plaza = math.hypot(a, b)-8.4
            if min(gap, plaza) < random.uniform(-.55,.15) and math.hypot(a, b) > 1.7 and rand(0,11):
                stones(x+rand(-2,2), y, rand(56,65), rand(35,44))
    for i in range(56):
        t = math.pi*i/28
        a, b = math.cos(t), math.sin(t)
        box(a*431, b*431, 3, 44, 44, 9, pick(['c9b89a','bfb399','d6c7a8']))


def survey(beam):
    for index, (a, b, w, d) in enumerate(plots):
        z = height(a, b)
        marker = bpy.data.objects.new('Plot', None)
        scene.collection.objects.link(marker)
        marker['plot'] = index+1
        marker.location = a*100, b*100, z
        marker.scale = w*50, d*50, 1
        marker.empty_display_type = 'CUBE'
        marker.hide_set(True)
        if index >= len(parcels):
            continue
        for i in (-1,1):
            for j in (-1,1):
                x, y = a*100+i*w*50, b*100+j*d*50
                box(x, y, z+49, 15, 15, 98, '80472e')
                box(x, y, z+33, 18, 18, 11, brass)
                box(x, y, z+84, 19, 19, 29, teal)
                box(x, y, z+103, 23, 23, 10, gold)
                for k in range(4):
                    box(x+21+10*k, y, z+84, 11, 6, 26-5*k, teal if k < 3 else gold)
            for k in range(-w//2+2, w//2-1, 2):
                box(a*100+k*100, b*100+i*d*50, z+1, 36, 9, 4, 'c9b486')
            for k in range(-d//2+2, d//2-1, 2):
                box(a*100+i*w*50, b*100+k*100, z+1, 9, 36, 4, 'c9b486')
    mesh('Survey')
    paving()
    every = plots+[(*fixed_lots[k],12,12) for k in ('Forge','West','South','Home')]
    for a, b, w, d in every:
        for k in range(8):
            for side in (-1,1):
                box(a*100+side*35, b*100-742+45*k, 1, rand(55,67), rand(35,43), 4, pick(stone))
        for side in (-1,1):
            x, y = a*100+side*493, b*100-528
            for i in range(5):
                box(x-side*i*44, y, 44, 18, 19, rand(69,105), '714634')
            for z in [27,61]:
                box(x-side*89, y, z, 221, 17, 14, '925737')
            for i in range(9):
                box(x-side*rand(0,180), y-23, rand(12,48), 23, 21, 21, pick(leaf))
            for i in range(6):
                box(x-side*rand(0,180), y-23, 53, 12, 14, 13, pick(['efac49','fff2ce','ed8881']))
    mesh('Lanes')
    # Fingerposts name the ways out of the village and every fork beyond it.
    for x, y, arms in [(-146,-11,[-1]), (-189,-27,[-1,0,1]), (-179,-99,[-1,1]), (-318,-12,[-1,0,1]), (-266,90,[-1,1]), (-133,146,[-1,1]),
                       (-18,100,[-1,1]), (36,101,[-1,1]), (70,-88,[0,1]), (-84,-88,[-1,1]), (126,-10,[1]), (-34,-107,[-1])]:
        if road_gap(x, y) < .7:
            x += 2
        z = height(x, y)
        box(x*100, y*100, z+120, 20, 20, 240, '6b4231')
        box(x*100, y*100, z+246, 26, 26, 12, brass)
        for k, s in enumerate(arms):
            for i in range(5):
                box(x*100+(s or 1)*(18+i*19), y*100-12, z+205-k*38, 20, 9, 29-(i == 4)*13, 'b98350')
            box(x*100+(s or 1)*50, y*100-18, z+205-k*38, 58, 3, 5, '5b3928')
        for i in range(4):
            box(x*100+rand(-24,24), y*100+rand(-20,20), z+7, rand(20,36), rand(18,33), 20, pick(rock))
    mesh('Fingerposts')


def road_gap(x, y):
    return float(roads[round(y)-Y0, round(x)-X0])


crowns = ['Apple','Oak','Fir','Birch','Willow','Tallow','Thorn','Bare']


def plants():
    box(0, 0, 45, 54, 54, 152, '5b3928')
    instances('Trunk')
    for kind in crowns:
        box(0, 0, 177, 49, 49, 184, {'Birch':'dec8ac','Tallow':'d9c8a4','Bare':'3b322f','Thorn':'4a3032'}.get(kind,'664331'))
        if kind == 'Fir':
            for i in range(6):
                size = 352-48*i
                box(0, 0, 215+i*88, size, size, 117, ['1e4a3f','225044','2a5b43','2f6849','427948','598842'][i])
                for s in (-1,1):
                    box(s*size*.43, 0, 207+i*88, size*.4, size*.72, 81, '326549')
        elif kind == 'Willow':
            box(0, 0, 264, 72, 72, 210, '6f5238')
            for i in range(10):
                t = i*math.pi/5
                x, y = 125*math.sin(t), 125*math.cos(t)
                box(x*.55, y*.55, 372, 96, 96, 78, pick(['7d9a45','8dab50']))
                for k in range(5):
                    box(x*(1+.09*k), y*(1+.09*k), 356-52*k, 54, 54, 60, pick(['7d9a45','92b055','a7c063','6b8a3d']))
            box(0, 0, 424, 210, 210, 78, '9bb757')
        elif kind == 'Tallow':
            # Woodcutters' candles have run down these pale trunks for years.
            box(0, 0, 275, 58, 58, 230, 'd9c8a4')
            for i in range(9):
                t = i*2.4
                x, y = 44*math.sin(t), 44*math.cos(t)
                box(x*.8, y*.8, 120+i*24, 22, 22, rand(40,95), 'f0e6c8')
            for i in range(8):
                t = i*math.pi/4
                x, y = 112*math.sin(t), 112*math.cos(t)
                z = rand(338,402)
                box(x, y, z, 130, 130, 104, pick(['c8ae62','b8a04f','d6bf78']))
                box(x, y, z+66, 106, 106, 46, pick(['e2cf8d','d6bf78']))
                if i % 3 == 0:
                    box(x*1.2, y*1.2, z-78, 16, 16, 52, 'fbf3d8')
                    box(x*1.2, y*1.2, z-46, 9, 9, 16, 'ffb64a')
            box(0, 0, 466, 170, 170, 92, 'd9c47e')
        elif kind == 'Thorn':
            box(0, 0, 236, 46, 46, 150, '4a3032')
            for i in range(7):
                t = i*math.tau/7
                px, py, z = 0, 0, 250
                for k in range(5):
                    x, y = px+math.sin(t+.25*k)*44, py+math.cos(t+.25*k)*44
                    h = z+[42,26,2,-26,-40][k]
                    box(x, y, h, 44, 44, 46, pick(['5b3a3c','6b4547','4a3032']))
                    if k > 1:
                        box(x, y, h+34, 84, 84, 40, pick(['5f7a35','4f6a31','748b3e']))
                        box(x+rand(-30,30), y+rand(-30,30), h+58, 18, 18, 18, pick(['8b2f4a','a33b56','2f2336']))
                    px, py, z = x, y, h
            box(0, 0, 330, 130, 130, 64, '56702f')
        elif kind == 'Bare':
            box(0, 0, 290, 38, 38, 150, '3b322f')
            for i in range(6):
                t = i*math.pi/3
                for k in range(4):
                    box(math.sin(t)*(24+36*k), math.cos(t)*(24+36*k), 262+k*38+i*13, 40-6*k, 40-6*k, 46, pick(['3b322f','4a3e39','2f2827']))
        else:
            palette = {'Apple':['4f812f','70972b','93a73b'],'Oak':['315737','44753c','608836'],
                       'Birch':['789738','9bac3d','bfc756']}[kind]
            size = 125 if kind == 'Apple' else 162
            box(0, 0, 254, 64, 64, 200, '664331')
            for i in range(9):
                t = i*math.pi/4
                x, y = (math.sin(t)*size*.87, math.cos(t)*size*.87) if i < 8 else (0, 0)
                z = rand(246,332)+(90 if i == 8 else 0)+(90 if kind != 'Apple' else 0)
                box(x*.5, y*.5, z*.73, 56, 52, 124, '64402d')
                box(x, y, z, size, size, 151, pick(palette[:2]))
                box(x, y, z+82, size*.87, size*.87, 69, pick(palette[1:]))
                if kind == 'Apple':
                    for _ in range(4):
                        box(x+rand(-52,52), y-66, z+rand(-49,58), 19, 17, 21, pick(['e06233','ae3630','f08835']))
        instances('Crown'+kind)
    for kind in ['Grass','Flowers','Reeds','Barley','Heather','Shingle','Fern','Toadstool','Shards','Bramble']:
        if kind == 'Shingle':
            for i in range(4):
                box(rand(-23,23), rand(-23,23), 0, rand(8,31), rand(9,24), 13, pick(stone))
        elif kind == 'Shards':
            for i in range(5):
                box(rand(-34,34), rand(-34,34), rand(3,11), rand(12,34), rand(8,26), rand(8,24), pick(['b5673f','c67a4a','8fa9ae','d9b48a','9c5233']))
        elif kind == 'Toadstool':
            for i in range(4):
                x, y, h = rand(-30,30), rand(-30,30), rand(12,28)
                box(x, y, h/2, 9, 9, h, 'e9dfc4')
                box(x, y, h+4, 27, 27, 11, pick(['b8503a','d08a4a','a34c56']))
                box(x, y, h+11, 15, 15, 7, 'f3dfb8')
        elif kind == 'Bramble':
            for i in range(8):
                x, y = rand(-46,46), rand(-46,46)
                box(x, y, rand(14,44), rand(24,52), rand(24,52), rand(24,44), pick(['4f6a31','5f7a35','43582b']))
                box(x+rand(-14,14), y+rand(-14,14), rand(46,66), 11, 11, 11, pick(['8b2f4a','2f2336','c4566f']))
        elif kind == 'Fern':
            for i in range(8):
                t = i*math.pi/4
                for k in range(3):
                    box(math.sin(t)*(12+15*k), math.cos(t)*(12+15*k), 22+10*(k == 1)+3*k, 17, 17, 9, pick(['4d7a3b','5f8d43','3f6a36']))
        else:
            for i in range(9):
                x, y = rand(-36,36), rand(-38,38)
                h = rand(16,39) if kind in ('Grass','Flowers') else rand(40,85)
                color = pick(leaf) if kind != 'Barley' else pick(['b58a3d','ba9745','a18236'])
                w = 24 if kind == 'Heather' else rand(6,14)
                box(x, y, h*.4, w, w, h+12, color)
                if kind == 'Flowers' and i % 2:
                    box(x, y, h, 13, 13, 13, pick(['f8d163','fff5cc','e88853']))
                if kind == 'Barley':
                    box(x, y, h, w, w, 29, 'e5b455')
                if kind == 'Heather':
                    box(x, y, h, w, w, 18, pick(['ba81ad','905d92','ac78a6']))
                if kind == 'Reeds' and i % 3 == 0:
                    box(x, y, h, 9, 9, 32, '84432c')
        instances(kind)
    for i in range(6):
        x, y = rand(-44,44), rand(-41,41)
        box(x, y, 5, rand(47,85), rand(40,73), rand(43,83), pick(rock))
    instances('Scree')


orchards = [(74,62), (100,56), (-112,82), (-28,-52)]
fields = [(-118,-72,14,9), (102,-54,17,10), (156,44,14,16), (-196,86,15,10), (68,-104,10,8)]
# Wild woods: east, north, radius, share of cells planted, and what grows there.
woods = [
    (-136,166,58,.85,['Tallow','Tallow','Tallow','Oak','Birch']),
    (-166,214,46,.8,['Fir','Fir','Bare']),
    (-185,-106,50,.55,['Thorn','Thorn','Oak','Birch']),
    (-268,132,46,.55,['Bare','Fir','Bare']),
    (128,164,52,.7,['Fir','Oak','Fir']),
    (-398,150,56,.75,['Birch','Fir','Birch']),
    (112,-156,52,.6,['Willow','Oak','Birch']),
    (-222,44,34,.35,['Willow','Birch']),
    (-250,-168,60,.7,['Oak','Fir','Oak']),
    (-400,-150,54,.6,['Birch','Oak']),
    (-338,196,50,.5,['Oak','Birch']),
]


def countryside():
    wooded = np.zeros(heights.shape, dtype=bool)
    occupied = np.zeros_like(wooded)

    def reserve(x, y, w, d, pad=2):
        occupied[round(y-d/2)-pad-Y0:round(y+d/2)+pad+1-Y0, round(x-w/2)-pad-X0:round(x+w/2)+pad+1-X0] = True

    for a, b, w, d in plots:
        reserve(a, b, w, d)
    for a, b in fixed_lots.values():
        reserve(a, b, 12, 12)
    for x, y, w, d in [(-72.5,2.5,30,17), (0,28,34,16), (-16,-28,14,14), (19,-26,10,9), (0,0,22,20), (-32,9,14,14), (54,18,10,20), (-142,-7.5,10,24)]:
        reserve(x, y, w, d, 1)
    gx, gy = grid()
    for name, (a, b, r, _) in places.items():
        occupied[np.hypot(gx-a, gy-b) < r+(18 if name == 'CrockMeadow' else 10 if name in ('SwallowPit','BuriedOven') else 1)] = True
    wet = wetness(gx, gy)
    steep = np.maximum(np.abs(np.gradient(heights, axis=0)), np.abs(np.gradient(heights, axis=1)))
    core = village(gx, gy) < .05

    def tree(x, y, kind, gap=2):
        scatter('Trunk', x, y)
        scatter('Crown'+kind, x, y)
        j, i = round(y)-Y0, round(x)-X0
        wooded[j-gap-1:j+gap+2, i-gap-1:i+gap+2] = True

    def free(x, y, margin):
        j, i = round(y)-Y0, round(x)-X0
        return not (occupied[j,i] or wooded[j,i] or roads[j,i] < margin or wet[j,i] < 9)

    for a, b in orchards:
        for i in range(-2, 3):
            for j in range(-1, 2):
                x, y = a+i*6, b+j*5
                if free(x, y, 1.5):
                    tree(x, y, 'Apple', 1)
    for a, b, w, d in fields:
        for x in range(a-w, a+w+1):
            for y in range(b-d, b+d+1):
                if free(x, y, 1):
                    occupied[y-Y0,x-X0] = True
                    if (x-a) % 6 and (y-b) % 8:
                        scatter('Barley', x, y)
                        scatter('Barley', x+.45, y+.45)
                    elif (y-b) % 8 == 0:
                        scatter('Shingle', x, y)
    # Willows keep to the banks.
    for y in range(Y0+4, Y1-4, 7):
        xw, hw, xe, he = banks[y]
        for x in (xw-hw-4-rand(0,2), xe+he+4+rand(0,2)):
            if abs(x) < X1 and free(x, y, 2.4) and rand(0,2):
                tree(x, y, 'Willow')
    for a, b, r, share, kinds in woods:
        for _ in range(int(r*r*.42)):
            t, d = random.uniform(0, math.tau), r*math.sqrt(random.random())
            x, y = round(a+d*math.cos(t)), round(b+d*math.sin(t))
            if not (WEST+1 < x < EAST-1 and SOUTH+1 < y < NORTH-1) or random.random() > share or not free(x, y, 2.6):
                continue
            tree(x, y, pick(kinds))
    for _ in range(46000):
        x, y = rand(X0+4,X1-4), rand(Y0+4,Y1-4)
        if not free(x, y, 3.2) or core[y-Y0,x-X0]:
            continue
        if (math.cos(x/19+y/27)+math.sin(y/13-x/23) < 1.02 or rand(0,2)):
            continue
        tree(x, y, pick(['Fir','Fir','Oak']) if y > 90 else pick(['Oak','Birch','Fir']))
    for y in range(-60, 62, 6):
        xw, hw, xe, he = banks[y]
        for x in (xw+hw+3+rand(0,3), xe-he-3-rand(0,3)):
            if abs(y-BRIDGE) > 8 and xe-he-xw-hw > 14 and free(round(x), y, 2) and rand(0,3):
                tree(x, y, pick(['Willow','Birch','Willow']))
    for x, y in [(-27,-22),(-31,-30),(30,-33),(8,-44),(-7,-52),(-24,22),(26,24),(-20,42),(14,44),(0,52),(-9,46),(31,-18)]:
        if free(x, y, 2):
            tree(x, y, pick(['Oak','Apple','Birch']))
    for _ in range(168000):
        x, y = rand(X0*100+60,X1*100-60)/100, rand(Y0*100+60,Y1*100-60)/100
        j, i = round(y)-Y0, round(x)-X0
        if wet[j,i] < 7.4 or math.hypot(x-MERE[0], y-MERE[1]) < MERE[2]-1:
            continue
        if occupied[j,i] and not (abs(x+346) < 46 and abs(y+4) < 46) or -9 < y < 9 and abs(x) < 9:
            continue
        if roads[j,i] < .8:
            if rand(0,3) == 0:
                scatter('Shingle', x, y)
            continue
        patch = math.sin(y/5+x/6)+math.cos(x/7-y/3)

        def close(name, r):
            a, b = places[name][:2]
            return math.hypot(x-a, y-b) < r*random.uniform(.6, 1)

        if close('SwallowPit', 40):
            if rand(0,3):
                continue
            kind = pick(['Shingle','Scree','Grass'])
        elif close('CrockMeadow', 64):
            kind = pick(['Barley','Grass','Flowers','Shards'])
        elif close('BrambleKiln', 44):
            kind = pick(['Bramble','Grass','Shards','Fern'])
        elif close('BuriedOven', 36):
            kind = pick(['Shards','Grass','Shingle'])
        elif close('TallowCopse', 60) or close('WhiteDen', 34):
            kind = pick(['Fern','Toadstool','Fern','Grass'])
        elif close('BeeField', 26):
            kind = 'Flowers'
        elif rand(0,25) == 0 and roads[j,i] > 3:
            kind = 'Scree'
        elif patch > 1.3 and (y > 72 or x < -220):
            kind = 'Heather'
        elif patch < -.65:
            kind = 'Flowers'
        else:
            kind = 'Grass'
        if kind == 'Scree' and steep[j,i] < 8 and roads[j,i] < 2:
            continue
        scatter(kind, x, y)
    plants()


def write_ways(folder, rows, pool):
    """Channel edges, crossroads and named places for the game to read, in Unreal's north, east order."""
    folder.mkdir(parents=True, exist_ok=True)
    with (folder/'river.txt').open('w') as out:
        for y, xw, hw, xe, he in rows:
            print('row', y*100, *(round(v*100,1) for v in (xw,hw,xe,he)), file=out)
        a, b, r, level = pool
        print('pool', b*100, a*100, round(r*100), round(level,1), file=out)
    with (folder/'fields.txt').open('w') as out:
        for a, b, w, d in fields:
            print(b, a, d+.5, w+.5, file=out)
    with (folder/'roads.txt').open('w') as out:
        for width, kind, gate, line in paths:
            print(kind, gate, round(width*100), *(f'{round(y*100)},{round(x*100)},{round(height(x,y))}' for x, y in line), file=out)
    with (folder.parents[1]/'World/rim.txt').open('w') as out:
        for side, line in enumerate([heights[0,::2], heights[-1,::2], heights[::2,0], heights[::2,-1]]):
            print('rim', side, *(round(float(v)/100, 3) for v in line), file=out)
        for name, (x, y) in exits.items():
            print('exit', name, x, y, round(float(heights[y-Y0,x-X0])/100, 3), file=out)
        print('stream', round(spine(Y1),2), Y1, round(spine(Y0),2), Y0, file=out)


spots = []


def spot(kind, name, x, y, tag=0, yaw=0, z=None):
    """A place the game looks up by name: people, dens, gathering, caches, landmarks and lights."""
    spots.append((kind, name, round(y*100,1), round(x*100,1), height(x,y) if z is None else z, yaw, tag))


def write_spots(folder):
    for name, (x, y, r, _) in places.items():
        spot('place', name, x, y, r)
    spot('place', 'Briarwell', 0, 0, 110)
    with (folder/'spots.txt').open('w') as out:
        for row in spots:
            print(*row, file=out)


random.seed(5168)
heights, roads = layout()
paved = distances(*grid(), kinds=('paved',))


def build(beam, folder):
    random.seed(5169)
    names = surface()
    rows, pool = brook()
    survey(beam)
    countryside()
    write_ways(folder, rows, pool)
    counts = {k: len(v) for k, v in groups.items()}
    print(f'{len(plots)} plots, {heights.max()/100:.1f}m high, {len(names)} chunks, {len(groups["Trunk"])} trees, {sum(counts.values())} plants')
    return names
