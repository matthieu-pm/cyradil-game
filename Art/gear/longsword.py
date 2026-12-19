# Longswords 37-68 and their scabbards, four rarity tiers of eight.
# Same frame as Weapon1: grip on the Z axis at y=-5, blade up +Z, flat facing -Y/+Y.

Y = -5
TAU = math.tau


# ---------------------------------------------------------------- helpers

def mx(points, s):
    return [(x*s, z) for x, z in points]


def mirror(build):
    for s in (-1, 1):
        build(s)


def lerp_tab(tab, z):
    if z <= tab[0][0]:
        return tab[0][1]
    for (z0, x0), (z1, x1) in zip(tab, tab[1:]):
        if z <= z1:
            return x0 + (x1-x0)*((z-z0)/(z1-z0) if z1 > z0 else 1)
    return tab[-1][1]


def edges(left, right, extra=()):
    """Blade rings from separate left/right edge tables of (z, x)."""
    zs = sorted({z for z, _ in left} | {z for z, _ in right} | set(extra))
    return [(z, lerp_tab(left, z), lerp_tab(right, z)) for z in zs]


def ring6(z, lx, rx, t, b, y=Y):
    b = min(b, (rx-lx)*.3)
    return [(lx, y, z), (lx+b, y-t, z), (rx-b, y-t, z), (rx, y, z), (rx-b, y+t, z), (lx+b, y+t, z)]


def hexloft(rings, cols, tip=None, t=.9, b=1.2, y=Y):
    """Flat hexagonal section along Z: bevelled edges at +-X, flats facing -Y/+Y.
    rings: (z, lx, rx[, t]); cols: (flat, left bevel[, right bevel]) or a list per segment."""
    R = [ring6(r[0], r[1], r[2], r[3] if len(r) > 3 else t, b, y) for r in rings]

    def col(k):
        c = cols[min(k, len(cols)-1)] if isinstance(cols, list) else cols
        return c if len(c) == 3 else (c[0], c[1], c[1])

    def side(c, i):
        return c[0] if i in (2, 5) else c[1] if i in (0, 1) else c[2]
    poly(R[0][::-1], col(0)[1])
    for k in range(len(R)-1):
        c = col(k)
        for i in range(6):
            poly((R[k][i-1], R[k][i], R[k+1][i], R[k+1][i-1]), side(c, i))
    last = R[-1]
    if tip:
        apex = (tip[1], y, tip[0])
        c = col(len(R)-1)
        for i in range(6):
            poly((last[i-1], last[i], apex), side(c, i))
    else:
        poly(last, col(len(R)-2)[1])


def inlay(points, color, t, lift=.12, y=0):
    """Flat decal on both flats, each one-sided and facing outwards (front faces -Y)."""
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(points, points[1:]+points[:1]))
    if area < 0:
        points = points[::-1]
    poly([(x, Y+y-t-lift, z) for x, z in points], color)
    poly([(x, Y+y+t+lift, z) for x, z in points[::-1]], color)


def stroke(points, w, color, t, lift=.12):
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        dx, dz = bx-ax, bz-az
        n = math.hypot(dx, dz) or 1
        nx, nz = -dz/n*w/2, dx/n*w/2
        inlay([(ax-nx, az-nz), (bx-nx, bz-nz), (bx+nx, bz+nz), (ax+nx, az+nz)], color, t, lift)


class Blade:
    def __init__(self, pts, t):
        self.pts, self.t = sorted(pts), t

    def at(self, z):
        p = self.pts
        if z <= p[0][0]:
            return p[0][1:]
        for a, b in zip(p, p[1:]):
            if z <= b[0]:
                f = (z-a[0])/(b[0]-a[0]) if b[0] > a[0] else 1
                return a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f
        return None

    def inlay(self, points, color, lift=.12):
        inlay(points, color, self.t, lift)

    def stroke(self, points, w, color, lift=.12):
        stroke(points, w, color, self.t, lift)


def blade(rings, tip, cols, t=.9, b=1.2):
    hexloft(rings, cols, tip, t, b)
    pts = [tuple(r[:3]) for r in rings]
    if tip:
        pts.append((tip[0], tip[1], tip[1]))
    return Blade(pts, max(r[3] if len(r) > 3 else t for r in rings))


def slab(points, t, color, side=None, y=0):
    """Polygon in the XZ plane extruded +-t along Y."""
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(points, points[1:]+points[:1]))
    if area < 0:
        points = points[::-1]
    f = [(x, Y+y-t, z) for x, z in points]
    k = [(x, Y+y+t, z) for x, z in points]
    poly(f, color)
    poly(k[::-1], color)
    for i in range(len(points)):
        poly((f[i-1], k[i-1], k[i], f[i]), side or color)


def chain(points, r0, r1, color, sides=6, y=0):
    n = len(points)-1
    for k in range(n):
        (ax, az), (bx, bz) = points[k], points[k+1]
        c = color[k % len(color)] if isinstance(color, list) else color
        rod((ax, Y+y, az), (bx, Y+y, bz), r0+(r1-r0)*k/n, r0+(r1-r0)*(k+1)/n, c, sides)


def arc(cx, cz, r, a0, a1, n):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*k/n)), cz+r*math.sin(math.radians(a0+(a1-a0)*k/n)))
            for k in range(n+1)]


def spiral(cx, cz, r0, r1, a0, a1, n):
    return [(cx+(r0+(r1-r0)*k/n)*math.cos(math.radians(a0+(a1-a0)*k/n)),
             cz+(r0+(r1-r0)*k/n)*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n+1)]


def star(cx, cz, outer, inner, points, turn=90):
    return [(cx+(outer if k % 2 == 0 else inner)*math.cos(math.radians(turn+180*k/points)),
             cz+(outer if k % 2 == 0 else inner)*math.sin(math.radians(turn+180*k/points)))
            for k in range(points*2)]


def ball(x, z, r, color, y=0, sides=6):
    loft([(z-r, .25*r, .25*r, x, Y+y), (z-.45*r, .9*r, .9*r, x, Y+y),
          (z+.45*r, .9*r, .9*r, x, Y+y), (z+r, .25*r, .25*r, x, Y+y)], [color]*3, sides)


def gem(x, z, r, color, d):
    """Cabochon on both flats of a part whose half-thickness is d."""
    for s in (-1, 1):
        rod((x, Y+s*(d-.2), z), (x, Y+s*(d+r*.7), z), r, r*.45, color, 6)


def disc(z, r, th, color, sides=10, x=0):
    rod((x, Y-th, z), (x, Y+th, z), r, r, color, sides)


def grip(z0, z1, r, color, sides=6):
    rod((0, Y, z0), (0, Y, z1), r, r, color, sides)


def wraps(z0, z1, r, color, n, h=.7, sides=6):
    for k in range(n):
        z = z0+(z1-z0)*(k+.5)/n
        rod((0, Y, z-h/2), (0, Y, z+h/2), r+.22, r+.22, color, sides)


def pommel(rings, color, sides=8):
    loft([(z, w, d if d else w, 0, Y) for z, w, d in rings], [color]*(len(rings)-1), sides)


class Sheath:
    pass


def sheath(outs, start, body, trim, edge=None, throat=4, chape=9, bands=(), window=2.5, pad=1.0,
           extra=1.0, deco=None, step=6, point=3.5, b=1.0):
    outs = outs if isinstance(outs, list) else [outs]
    top = max(o.pts[-1][0] for o in outs)
    t = max(o.t for o in outs)+extra

    def env(z):
        lo, hi, k = 1e9, -1e9, -window
        while k <= window+1e-6:
            q = min(z+k, top)
            for o in outs:
                v = o.at(q)
                if v:
                    lo, hi = min(lo, v[0]), max(hi, v[1])
            k += .5
        return lo-pad, hi+pad
    end = top+1
    zs = {start, start+throat, end, top-chape, top-3}
    for bz in bands:
        zs |= {bz, bz+1.5}
    z = start
    while z < end:
        zs.add(round(z, 2))
        z += step
    clean = []
    for z in sorted(zs):
        if not clean or z-clean[-1] > .45:
            clean.append(z)
    rings = [(z,)+env(z) for z in clean]
    xend = (rings[-1][1]+rings[-1][2])/2
    hexloft([r+(t,) for r in rings], (body, edge or body), (end+point, xend), t, b)

    def over(z0, z1, tipped=False):
        zz = sorted({z0, z1} | {r[0] for r in rings if z0+.3 < r[0] < z1-.3})
        sub = [(z, e[0]-.35, e[1]+.35, t+.35) for z in zz for e in [env(z)]]
        hexloft(sub, (trim, trim), (end+point+.5, xend) if tipped else None, t+.35, b)
    over(start, start+throat)
    over(top-chape, end, True)
    for bz in bands:
        over(bz, bz+1.5)
    S = Sheath()
    S.t = t
    S.env = env
    S.cx = lambda z: sum(env(z))/2
    S.half = lambda z: (env(z)[1]-env(z)[0])/2-b
    S.inlay = lambda pts, color, lift=.12: inlay(pts, color, t, lift)
    S.stroke = lambda pts, w, color, lift=.12: stroke(pts, w, color, t, lift)
    if deco:
        deco(S)


def sdiamond(S, z, r, color, inner=None):
    c = S.cx(z)
    S.inlay([(c, z-r*1.4), (c+r, z), (c, z+r*1.4), (c-r, z)], color)
    if inner:
        S.inlay([(c, z-r*.6), (c+r*.45, z), (c, z+r*.6), (c-r*.45, z)], inner, .22)


def szigzag(S, z0, z1, amp, color, n=6, w=.45):
    S.stroke([(S.cx(z0+(z1-z0)*k/n)+(amp if k % 2 else -amp), z0+(z1-z0)*k/n) for k in range(n+1)], w, color)


SWORDS = {}


def sword(i):
    def register(build):
        SWORDS[i] = build
        return build
    return register


IRON = ('8a929b', 'c3cad0')
STEEL = ('a8b4bd', 'dde6ec')
DARKSTEEL = ('6f7884', 'a9b3bb')
PALE = ('c4ccd2', 'eef3f6')


# ---------------------------------------------------------------- tier 0: common

@sword(37)
def _():  # Militia blade: parallel blade, short point, bar guard, wheel pommel
    B = blade([(10, -2.6, 2.6), (75, -2.6, 2.6)], (84, 0), IRON, t=.85)
    c = '59606b'
    box(0, Y, 11, 20, 3.2, 2.4, c)
    grip(-11, 10, 2.3, hide)
    disc(-13.8, 3.6, 1.6, c)
    disc(-13.8, 1.4, 2.1, '7a828c', 6)
    return lambda: sheath(B, 12.4, bark, c, edge='3a2420', chape=8)


@sword(38)
def _():  # Hedge sword: strong taper to an acute point, drooping quillons, pear pommel
    B = blade([(10, -3.7, 3.7), (48, -2.6, 2.6), (76, -1.3, 1.3)], (89, 0), STEEL)
    c = '5b6470'
    rod((-8, Y, 10.8), (8, Y, 10.8), 1.5, 1.5, c)
    mirror(lambda s: rod((8*s, Y, 10.8), (12*s, Y, 8), 1.5, 1.0, c))
    box(0, Y, 10.8, 4.6, 3.6, 3.2, c)
    grip(-11, 9.7, 2.2, '3f2a24')
    wraps(-10, 8, 2.2, 'a07850', 4)
    pommel([(-17.5, .5, 0), (-16, 2.6, 0), (-13.5, 2.3, 0), (-10.8, 1.3, 0)], c)
    return lambda: sheath(B, 12.6, '3a2a26', c, edge='2a1e1a', bands=(40, 62), chape=10)


@sword(39)
def _():  # Drover's blade: single edge with a clipped point, oval plate guard
    B = blade([(10, -2.4, 2.8), (64, -2.4, 2.8), (72, -1.5, 2.7), (79, -.4, 2.1)], (86, .9),
              ('939ba3', '7d858e', 'cfd6db'))
    c = '4e545e'
    loft([(9.6, 5.2, 3.2, 0, Y), (11.4, 5.2, 3.2, 0, Y)], [c], 10)
    grip(-10.5, 9.6, 2.2, bark)
    rod((0, Y, 7.6), (0, Y, 9.7), 2.55, 2.55, c)
    pommel([(-14.6, .8, 0), (-13.8, 2.4, 0), (-11.8, 2.6, 0), (-10.4, 2.4, 0)], c)
    return lambda: sheath(B, 11.7, hide, c, edge='5e321f', bands=(48,))


@sword(40)
def _():  # Watch sword: narrow thick thrusting blade, block-ended bar, faceted pommel
    B = blade([(10, -2.0, 2.0, 1.35), (60, -1.6, 1.6, 1.25), (80, -1.0, 1.0, 1.0)], (90, 0),
              ('9eabb6', 'e2eaf0'), b=1.0)
    c = '636b77'
    rod((-11, Y, 11), (11, Y, 11), 1.1, 1.1, c)
    mirror(lambda s: box(11.6*s, Y, 11, 2.2, 2.4, 3.2, c))
    box(0, Y, 11, 4.4, 4, 2.6, c)
    grip(-11, 10, 2.0, hide)
    wraps(-10, 8.5, 2.0, honey, 5)
    pommel([(-18.5, .3, 0), (-16.4, 2.3, 0), (-13.6, 2.7, 0), (-10.7, 1.1, 0)], c, 6)
    return lambda: sheath(B, 12.4, '2e2630', c, edge='221c24', chape=12, bands=(30,))


@sword(41)
def _():  # Hewing sword: spatulate blade widening to the end, block guard and pommel
    B = blade([(10, -3.2, 3.2), (58, -3.8, 3.8), (73, -4.1, 4.1), (79, -3.0, 3.0)], (84, 0), DARKSTEEL, t=1.0)
    c = '4a4f5a'
    box(0, Y, 11, 17, 4.2, 3.4, c)
    box(0, Y, 13.2, 7, 3.6, 1.4, c)
    grip(-11, 9.4, 2.6, bark)
    rod((0, Y, -11.4), (0, Y, -10), 2.9, 2.9, c)
    box(0, Y, -13.3, 5.4, 4.2, 4.2, c)
    return lambda: sheath(B, 14.1, hide, c, edge='5e321f', bands=(32, 54))


@sword(42)
def _():  # Tinker's blade: wrapped ricasso then shoulders, upturned bar, ring pommel
    B = blade([(10, -1.8, 1.8), (24, -1.8, 1.8), (26.5, -3.0, 3.0), (73, -2.7, 2.7)], (87, 0), STEEL)
    c = '5d6570'
    loft([(12, 2.3, 1.5, 0, Y), (23, 2.3, 1.5, 0, Y)], ['6b4a35'], 6)
    rod((-9, Y, 11), (9, Y, 11), 1.3, 1.3, c)
    mirror(lambda s: rod((9*s, Y, 11), (11.5*s, Y, 14), 1.3, .8, c))
    grip(-11, 10, 2.2, '6b4a35')
    wraps(-10, 9, 2.2, 'c8b48a', 3)
    chain(arc(0, -15.2, 2.6, 0, 360, 10), .75, .75, c)
    rod((0, Y, -12.9), (0, Y, -10.6), 1.1, 1.3, c)
    return lambda: sheath(B, 12.4, '5a3a2a', c, edge='402a1e', chape=9)


@sword(43)
def _():  # Rustwater blade: notched old iron, V quillons, brass fishtail pommel
    B = blade([(10, -2.9, 2.9), (57, -2.6, 2.6), (59.5, -1.8, 2.6), (62, -2.5, 2.5), (75, -2.2, 2.2)], (87, 0),
              ('7c7f86', 'b3a99c'))
    c = '6a5a4c'
    mirror(lambda s: rod((0, Y, 10.6), (11*s, Y, 14.5), 1.5, 1.0, c))
    box(0, Y, 10.8, 4, 3.4, 2.8, c)
    grip(-11, 9.5, 2.2, hide)
    wraps(-10, 8.5, 2.2, bark, 4)
    slab([(-1.5, -10.5), (1.5, -10.5), (3.8, -17), (0, -15.2), (-3.8, -17)], 1.2, brass)
    return lambda: sheath(B, 12.4, bark, brass, edge='3a2420', chape=10, bands=(35,))


@sword(44)
def _():  # Pilgrim sword: diamond section, long curved point, ball-ended bar, linen grip
    B = blade([(10, -2.9, 2.9), (60, -2.9, 2.9), (72, -2.4, 2.4), (80, -1.6, 1.6), (86, -.8, .8)], (90.5, 0),
              ('c4ccd2', 'e4eaee'), b=1.6)
    c = '7c8590'
    rod((-13, Y, 11), (13, Y, 11), 1.0, 1.0, c)
    mirror(lambda s: ball(14*s, 11, 1.6, brass))
    box(0, Y, 11, 3.6, 3, 2.4, c)
    grip(-11, 10.2, 2.1, 'd9ccb0')
    wraps(-10.2, 9, 2.1, bark, 2)
    disc(-13.6, 3.0, .7, brass, 12)
    return lambda: sheath(B, 12.4, 'b8a888', brass, edge='9c8c6c',
                          deco=lambda S: sdiamond(S, 26, 1.4, brass))


# ---------------------------------------------------------------- tier 1: rare

@sword(45)
def _():  # Fernwarden: ogival needle tip, leaf quillons, fern etching
    acc, deep = '6f8f52', '2f4a34'
    B = blade([(10, -3.0, 3.0), (60, -2.8, 2.8), (70, -2.3, 2.3), (76, -1.2, 1.2), (80, -.6, .6)], (87, 0), STEEL)
    B.inlay([(0, 14), (1.4, 18.5), (0, 24), (-1.4, 18.5)], acc)
    B.stroke([(0, 14.5), (0, 23)], .25, deep, .22)
    B.inlay([(-.7, 27), (.7, 27), (.7, 60), (0, 63), (-.7, 60)], '77838f')
    mirror(lambda s: slab(mx([(1.5, 10), (5, 12.6), (10, 13), (14, 11.2), (10, 9.2), (5, 8.8)], s), 1.0, acc, '55704a'))
    mirror(lambda s: stroke(mx([(3, 10.8), (13, 11.2)], s), .3, deep, 1.0))
    box(0, Y, 11, 4, 3.4, 3.6, '55704a')
    grip(-11, 9.6, 2.2, deep)
    wraps(-10, 8, 2.2, acc, 5)
    pommel([(-18, .3, 0), (-15.5, 2, 0), (-13, 2.4, 0), (-10.7, 1.2, 0)], acc, 6)

    def deco(S):
        for z in (28, 60):
            c = S.cx(z)
            S.inlay([(c, z-3), (c+1.2, z), (c, z+3), (c-1.2, z)], acc)
    return lambda: sheath(B, 12.9, sage, acc, edge=pine, bands=(44,), deco=deco)


@sword(46)
def _():  # Riverglass: waisted blade, blue fuller, curled wave quillons
    acc, c = '4f7fc0', '7d8a99'
    B = blade([(10, -3.0, 3.0), (38, -2.4, 2.4), (64, -2.9, 2.9), (77, -2.1, 2.1)], (88, 0), ('a3b2c0', 'dde8f2'))
    B.inlay([(-.6, 15), (.6, 15), (.6, 66), (0, 69), (-.6, 66)], '4f6f9a')
    curl = [(0, 10.8), (6, 11.3), (10, 10.5), (12.2, 8.6), (11.8, 6.6), (10, 6), (9.2, 7.4), (10.2, 8.2)]
    mirror(lambda s: chain(mx(curl, s), 1.4, .55, c))
    box(0, Y, 11, 4.2, 3.4, 3, c)
    gem(0, 11, 1.1, acc, 1.7)
    grip(-11, 9.8, 2.2, night)
    wraps(-10, 8.5, 2.2, acc, 5)
    disc(-13.7, 2.9, 1.3, c, 8)
    gem(0, -13.7, 1.2, acc, 1.3)

    def deco(S):
        szigzag(S, 24, 36, .9, acc)
        szigzag(S, 52, 64, .9, acc)
    return lambda: sheath(B, 12.6, night, c, edge='161b30', bands=(44,), deco=deco)


@sword(47)
def _():  # Crimson vow: bodkin-shouldered point, arched quillons, red enamel plaque
    acc, c = 'a83a3a', '6a7380'
    B = blade([(10, -3.2, 3.2), (60, -3.1, 3.1), (63, -1.4, 1.4), (80, -.9, .9)], (88, 0), STEEL)
    B.inlay([(-1.1, 16), (1.1, 16), (1.1, 54), (0, 57.5), (-1.1, 54)], '8a95a0')
    B.inlay([(0, 19), (.8, 21), (0, 23), (-.8, 21)], acc, .22)
    arch = [(0, 11.6), (5, 11.7), (9.5, 10.3), (12, 7.4)]
    mirror(lambda s: chain(mx(arch, s), 1.5, .8, c))
    mirror(lambda s: ball(12.2*s, 7, 1.1, acc))
    slab([(0, 8.4), (3, 11.3), (0, 14.2), (-3, 11.3)], 1.7, acc, c)
    grip(-11, 9.6, 2.2, '2a1e22')
    wraps(-10, 8.6, 2.2, acc, 5)
    slab([(0, -10.6), (2.4, -12.2), (3.0, -14.4), (1.8, -16.4), (0, -18), (-1.8, -16.4), (-3.0, -14.4), (-2.4, -12.2)],
         1.3, c)
    gem(0, -14.2, 1.0, acc, 1.3)

    def deco(S):
        for z in (30, 56):
            c0 = S.cx(z)
            S.stroke([(c0, z-3), (c0+1.4, z), (c0, z+3), (c0-1.4, z), (c0, z-3)], .4, c)
            sdiamond(S, z, .5, acc)
    return lambda: sheath(B, 14.4, '6e2430', c, edge='4a1820', bands=(44,), deco=deco)


@sword(48)
def _():  # Owlwatch: flared base, owl-wing guard, owl-head pommel, feather etching
    acc, c = 'c9954f', '6a7380'
    B = blade([(10, -4.4, 4.4), (13, -4.3, 4.3), (24, -2.6, 2.6), (74, -2.6, 2.6)], (87, 0), ('aab5be', 'e6edf2'))
    B.stroke([(0, 26), (0, 62)], .4, acc)
    for z in range(30, 60, 6):
        B.stroke([(-1.1, z-1.6), (0, z), (1.1, z-1.6)], .35, acc)
    wing = [(1, 9.5), (4, 13), (9, 14.4), (13.5, 13.4), (12.2, 12), (13.2, 11), (11, 10), (11.6, 8.8),
            (9, 8.4), (9.4, 7.4), (6, 7.6), (3.5, 8.4)]
    mirror(lambda s: slab(mx(wing, s), 1.0, acc, 'a07438'))
    box(0, Y, 11, 4.6, 3.6, 4.4, c)
    grip(-11, 9.2, 2.2, '5a3a2a')
    rod((0, Y, -12.6), (0, Y, -10.6), 1.3, 1.3, 'a07438')
    wraps(-10, 8, 2.2, acc, 5)
    slab(arc(0, -14.6, 3, 22.5, 382.5, 8)[:-1], 1.5, acc, 'a07438')
    mirror(lambda s: slab(mx([(.8, -12.6), (3.1, -12.6), (3.4, -10.4)], s), 1.2, 'a07438'))
    mirror(lambda s: gem(1.2*s, -14.2, .8, ivory, 1.5))

    def deco(S):
        for z in range(24, 74, 8):
            c0 = S.cx(z)
            S.stroke([(c0-1.4, z-2), (c0, z), (c0+1.4, z-2)], .45, acc)
    return lambda: sheath(B, 13.4, bark, acc, edge='3a2420', deco=deco)


@sword(49)
def _():  # Frostline: double fullers, shard tip, crystal cross guard
    ice, c2 = 'a8e0f0', 'cfe8f2'
    B = blade([(10, -2.8, 2.8), (74, -2.8, 2.8), (80, -2.8, 1.0)], (88, -1.4), ('b8c8d4', 'eef6fa'))
    for x in (-1, 1):
        B.inlay([(x-.25, 15), (x+.25, 15), (x+.25, 66), (x, 67.5), (x-.25, 66)], '8fb4c8')
    slab(arc(0, 11, 2.8, 0, 360, 6)[:-1], 1.5, ice, '7fc4dc')
    mirror(lambda s: rod((2*s, Y, 11), (13.5*s, Y, 11), 1.3, .15, c2, 4))
    mirror(lambda s: rod((2*s, Y, 12), (7*s, Y, 15.5), .8, .1, c2, 4))
    mirror(lambda s: rod((2*s, Y, 10), (6.5*s, Y, 6.5), .8, .1, c2, 4))
    grip(-11, 9, 2.1, 'dfe8ee')
    wraps(-10, 8, 2.1, '8fb4c8', 5)
    pommel([(-19.5, .2, 0), (-17, 2, 0), (-12.8, 2, 0), (-10.7, 1.2, 0)], ice, 6)

    def deco(S):
        for z in (28, 48, 66):
            c0 = S.cx(z)
            for a in (90, 30, -30):
                dx, dz = 1.6*math.cos(math.radians(a)), 1.6*math.sin(math.radians(a))
                S.stroke([(c0-dx, z-dz), (c0+dx, z+dz)], .35, ice)
    return lambda: sheath(B, 13.8, '2e3a4a', c2, edge='1e2834', deco=deco)


@sword(50)
def _():  # Brambleguard: thorn teeth near the hilt, thorny branch guard, berries
    acc, br = '8a4c9c', '4a3226'
    rings = [(10, -2.8, 2.8)]
    for z in (14, 17, 20, 23):
        rings += [(z, -2.8, 2.8), (z+2.5, -3.8, 3.8), (z+2.8, -2.8, 2.8)]
    rings += [(72, -2.6, 2.6)]
    B = blade(rings, (87, 0), STEEL)
    B.inlay([(-.4, 28), (.4, 28), (.4, 62), (0, 64), (-.4, 62)], '77838f')
    branch = [(0, 11), (4, 12.2), (8, 10.6), (12, 12.4)]

    def side(s):
        chain(mx(branch, s), 1.5, .7, br)
        rod((4*s, Y, 12.8), (4.6*s, Y, 14.6), .5, .08, br, 4)
        rod((8*s, Y, 10), (8.8*s, Y, 8.2), .5, .08, br, 4)
        rod((10*s, Y, 12), (10.4*s, Y, 13.8), .45, .08, br, 4)
        ball(12.6*s, 12.8, 1.0, acc)
    mirror(side)
    box(0, Y, 11, 4, 3.4, 3, br)
    grip(-11, 9.8, 2.2, bark)
    wraps(-10, 8.5, 2.2, acc, 4)
    ball(0, -12.4, 1.5, acc)
    mirror(lambda s: ball(1.2*s, -14.4, 1.3, acc))

    def deco(S):
        szigzag(S, 22, 70, 1.0, '6a4a36', 8, .35)
        for k in range(8):
            z = 22+48*(k+.5)/8
            sdiamond(S, z, .45, acc)
    return lambda: sheath(B, 12.9, '2e2420', '6a4a36', edge='1e1814', deco=deco)


@sword(51)
def _():  # Sunward: rounded tip, sun-disc guard with rays, sun etching
    acc, ray = 'e0b040', 'c98f2a'
    B = blade([(10, -3.4, 3.4), (68, -3.3, 3.3), (73, -3.0, 3.0), (77, -2.4, 2.4), (80.5, -1.4, 1.4)], (83, 0), STEEL)
    B.inlay([(-.8, 24), (.8, 24), (.8, 62), (-.8, 62)], '7f8b97')
    B.inlay(arc(0, 19.5, 1.3, 0, 360, 8)[:-1], acc)
    disc(11, 5.0, 1.1, acc, 12)
    for k in range(8):
        a = math.radians(k*45+22.5)
        ca, sa = math.cos(a), math.sin(a)
        slab([(4.6*ca-1.2*sa, 11+4.6*sa+1.2*ca), (8.6*ca, 11+8.6*sa), (4.6*ca+1.2*sa, 11+4.6*sa-1.2*ca)], .7, ray)
    grip(-11, 6.5, 2.2, '5a3a20')
    wraps(-10, 5.5, 2.2, acc, 4)
    disc(-13.4, 2.6, .9, acc, 10)
    for k in range(6):
        a = math.radians(k*60+30)
        rod((2.4*math.cos(a), Y, -13.4+2.4*math.sin(a)), (4*math.cos(a), Y, -13.4+4*math.sin(a)), .6, .1, ray, 4)

    def deco(S):
        for z in (30, 52):
            c0 = S.cx(z)
            S.inlay(arc(c0, z, 1.3, 0, 360, 8)[:-1], acc)
            for a in range(0, 360, 45):
                r = math.radians(a)
                S.stroke([(c0+1.7*math.cos(r), z+1.7*math.sin(r)), (c0+2.5*math.cos(r), z+2.5*math.sin(r))], .35, acc)
    return lambda: sheath(B, 16.3, '6b4226', acc, edge='4a2c18', bands=(70,), deco=deco)


@sword(52)
def _():  # Marsh warden: recurved single edge, tilted bar with a finger ring, reed etching
    acc, c = '2f8f86', '5f6a6e'
    B = blade([(10, -2.4, 3.0), (40, -2.4, 2.5), (68, -2.4, 3.2), (78, -1.6, 2.4)], (88, -1.0),
              ('9ba7ae', '8a959d', 'd4dde2'))
    B.inlay([(-1.1, 14.5), (1.7, 14.5), (1.6, 16.2), (-1.1, 16.2)], acc)
    for x, h in ((-.5, 28), (.3, 24), (1.0, 30)):
        B.stroke([(x, 18), (x+.3, h)], .25, acc)
    rod((-10, Y, 9.5), (10, Y, 12.5), 1.3, 1.3, c)
    chain(arc(6.8, 14, 2.2, 0, 360, 10), .6, .6, c)
    box(0, Y, 11, 4, 3.4, 3.2, c)
    grip(-11, 9.8, 2.2, '3d3a2c')
    wraps(-10, 8.4, 2.2, acc, 5)
    pommel([(-17.5, .4, .4), (-16, 2.1, 1.8), (-13, 2.1, 1.8), (-10.7, .9, .9)], acc)

    def deco(S):
        for k, z in enumerate((26, 46, 62)):
            c0 = S.cx(z)
            for x, h in ((-.7, 7), (0, 9), (.7, 6)):
                S.stroke([(c0+x, z), (c0+x+.2, z+h)], .3, acc)
    return lambda: sheath(B, 13.2, '3d3a2c', c, edge='2a281e', deco=deco)


# ---------------------------------------------------------------- tier 2: epic

@sword(53)
def _():  # Wavering oath: flamberge with wrapped ricasso, curled gilt bar, ruby
    ruby = 'd02040'
    rings = [(10, -2.0, 2.0), (24, -2.0, 2.0)]
    for k in range(25):
        z = 26+k*2.25
        xc = .7*math.sin(TAU*(z-26)/9)
        hw = 3.0-(z-26)*.012
        rings.append((z, xc-hw, xc+hw))
    B = blade(rings, (90, 0), ('b9c4cc', 'eef3f6'))
    B.inlay([(-.5, 28), (.5, 28), (.5, 70), (0, 72), (-.5, 70)], '8c97a2')
    loft([(12, 2.5, 1.4, 0, Y), (22.5, 2.5, 1.4, 0, Y)], ['5a1e28'], 6)
    mirror(lambda s: rod((1.8*s, Y, 24.8), (5*s, Y, 23), .8, .15, gilt, 4))
    curl = [(0, 11), (9, 11), (12, 12), (13, 14), (12, 15.6), (10.8, 14.8)]
    mirror(lambda s: chain(mx(curl, s), 1.5, .6, gilt))
    slab([(0, 7.5), (3.4, 10), (3.4, 12.5), (0, 15), (-3.4, 12.5), (-3.4, 10)], 1.9, gilt, 'c08a30')
    gem(0, 11.2, 1.3, ruby, 1.9)
    grip(-11, 7.8, 2.2, ink)
    wraps(-10, 7.5, 2.2, gilt, 6, .5)
    pommel([(-19, .4, 0), (-17.5, 2.6, 0), (-14.5, 3, 0), (-12, 1.4, 0), (-10.8, 1.2, 0)], gilt)
    gem(0, -15.5, 1.0, ruby, 2.7)

    def deco(S):
        for z in (31, 51, 70):
            sdiamond(S, z, 1.3, gilt, ruby)
    return lambda: sheath(B, 15.2, '7a2633', gilt, edge='561a24', bands=(40, 60), chape=11, window=4.5, deco=deco)


@sword(54)
def _():  # Greenheart: leaf blade with veins, silver guard with leaf finials, emerald
    em, sil, side = '2fbf6a', 'd5dce2', 'a8b2bc'
    w = [(10, 1.9), (20, 2.1), (30, 2.6), (40, 3.3), (50, 4.1), (60, 4.6), (67, 4.5), (73, 3.9), (79, 2.8), (84, 1.6)]
    B = blade([(z, -h, h) for z, h in w], (90, 0), ('c0c9d0', 'f0f5f8'))
    vein = '5fae7e'
    B.stroke([(0, 16), (0, 80)], .4, vein)
    for z, x in ((38, 1.6), (48, 2.4), (58, 2.8), (68, 2.4)):
        B.stroke([(0, z-4), (x, z)], .3, vein)
        B.stroke([(0, z-4), (-x, z)], .3, vein)
    rod((-9, Y, 11), (9, Y, 11), 1.3, 1.3, sil)
    mirror(lambda s: slab(mx([(8.6, 10.6), (12.5, 11.4), (15, 15), (11.4, 14.2)], s), .9, '3f9a62', '2a6a42'))
    slab(arc(0, 11, 3, 22.5, 382.5, 8)[:-1], 1.6, sil, side)
    gem(0, 11, 1.4, em, 1.6)
    grip(-11, 8, 2.2, '1f4a32')
    wraps(-10, 7.6, 2.2, sil, 6, .5)
    slab([(0, -10.6), (2.4, -13.4), (2.8, -15.6), (1.6, -17.6), (0, -18.4), (-1.6, -17.6), (-2.8, -15.6), (-2.4, -13.4)],
         1.4, sil, side)
    gem(0, -15.3, 1.1, em, 1.4)

    def deco(S):
        S.stroke([(S.cx(z), z) for z in range(20, 72, 6)], .35, sil)
        for z in range(24, 70, 10):
            c0 = S.cx(z)
            for s in (-1, 1):
                S.inlay([(c0, z), (c0+1.3*s, z+.6), (c0+2.2*s, z+2.4), (c0+.8*s, z+1.8)], '3f9a62')
    return lambda: sheath(B, 14.2, '23402e', sil, edge='16301f', bands=(30,), chape=12, window=2, deco=deco)


@sword(55)
def _():  # Barbed fang: dark blade with a back-swept barb, fang quillons, spike pommel, amethyst
    amy, irn = '9a5cd0', '2f3440'
    B = blade([(10, -2.9, 2.9), (62, -2.7, 2.7), (74, -2.4, 2.4)], (88, 0), ('5d6573', 'c9d2da'))
    barb = [(-2.2, 66), (-2.2, 73.5), (-5, 70), (-7.4, 64.5), (-4.5, 67.4)]
    slab(barb, .55, 'c9d2da', '9aa3ad')
    B.inlay([(-.6, 16), (.6, 16), (.6, 58), (0, 60), (-.6, 58)], '434956')
    B.stroke([(0, 20), (0, 54)], .25, amy, .22)
    fang = [(0, 11), (7, 11.5), (11, 13), (13, 17)]
    mirror(lambda s: chain(mx(fang, s), 1.6, .15, irn))
    box(0, Y, 11, 5, 3.8, 3.4, gilt)
    gem(0, 11, 1.2, amy, 1.9)
    grip(-11, 9.6, 2.2, '2a2430')
    wraps(-10, 8.6, 2.2, gilt, 5, .5)
    rod((0, Y, -12.4), (0, Y, -10.8), 2.6, 2.6, gilt, 8)
    rod((0, Y, -12), (0, Y, -19.5), 2.4, .15, irn, 6)
    gem(0, -13.6, .8, amy, 1.7)
    barbline = Blade([(64.5, -7.4, -2.2), (73.5, -2.2, -2.2)], .9)

    def deco(S):
        for z in (30, 50):
            sdiamond(S, z, 1.1, gilt, amy)
    return lambda: sheath([B, barbline], 13, '2a2430', gilt, edge='1c1822', window=2, deco=deco)


def crescent(cx, cz, r, span, thick, up=True):
    outer, inner = [], []
    for k in range(13):
        u = -1+2*k/12
        a = math.radians((-90 if up else 90)+u*span)
        th = thick*(1-abs(u)**1.5)+.25
        ox, oz = cx+r*math.cos(a), cz+r*math.sin(a)
        outer.append((ox, oz))
        inner.append((cx+(r-th)*math.cos(a), cz+(r-th)*math.sin(a)))
    return outer+inner[::-1]


@sword(56)
def _():  # Twinhorn: forked tip, silver crescent guard and pommel, sapphire
    sap, sil, side = '3f6fe0', 'd5dce2', 'a8b2bc'
    cols = ('a9b8cc', 'e6eef8')
    body = blade([(10, -3.4, 3.4), (70, -3.6, 3.6), (78, -3.6, 3.6)], None, cols)
    left = blade([(77, -3.6, -.3), (83, -3.1, -.9)], (89, -2.4), cols)
    right = blade([(77, .3, 3.6), (83, .9, 3.1)], (89, 2.4), cols)
    body.inlay([(-.7, 22), (.7, 22), (.7, 70), (-.7, 70)], '7f8fa8')
    body.inlay(crescent(0, 18, 2.2, 70, 1.0), sap)
    slab(crescent(0, 18.5, 12.5, 80, 3.2), 1.2, sil, side)
    gem(0, 7.6, 1.2, sap, 1.2)
    grip(-11, 7, 2.2, '263a66')
    wraps(-10, 6.4, 2.2, sil, 5, .5)
    rod((0, Y, -15.2), (0, Y, -10.6), 1.3, 1.6, sil)
    slab(crescent(0, -20.5, 6, 70, 2.2, up=False), 1.2, sil, side)
    gem(0, -15.6, .9, sap, 1.2)

    def deco(S):
        for z in (30, 50, 68):
            S.inlay(crescent(S.cx(z), z+1.2, 1.6, 70, .8), sil)
            sdiamond(S, z+1.5, .45, sap)
    return lambda: sheath([body, left, right], 10.9, '263a66', sil, edge='18264a', window=2, deco=deco)


@sword(57)
def _():  # Toothspine: broad single edge, saw-toothed spine, gilt S-guard, topaz
    top = 'f0a030'
    L = [(10, -2.9), (28, -2.9)]
    for z in range(28, 68, 4):
        L += [(z+.01, -2.9), (z+.4, -3.9), (z+3.6, -2.9)]
    L += [(72, -2.9), (78, -2.6), (82, -2.3)]
    R = [(10, 3.2), (40, 3.6), (66, 3.6), (76, 2.8), (82, 1.4)]
    B = blade(edges(L, R), (88, -2.0), ('a3adb6', '7c8692', 'e4ecf2'))
    B.stroke([(-1.4, 16), (-1.4, 70)], .4, gilt)
    gem(.8, 18, 1.0, top, .9)
    right = [(0, 11), (6, 11.4), (10, 10), (12, 7.5), (11.5, 5.6)]
    left = [(0, 11), (-6, 10.6), (-10, 12), (-12, 14.5), (-11.5, 16.4)]
    chain(right, 1.5, .7, gilt)
    chain(left, 1.5, .7, gilt)
    box(0, Y, 11, 4.4, 3.8, 3.6, 'c08a30')
    gem(0, 11, 1.2, top, 1.9)
    grip(-11, 9.6, 2.2, '4a3022')
    wraps(-10, 8.6, 2.2, gilt, 6, .5)
    pommel([(-16, .6, 0), (-15, 2.6, 0), (-12, 2.6, 0), (-10.7, 1.4, 0)], gilt)
    gem(0, -13.5, .9, top, 2.5)

    def deco(S):
        for z in range(24, 72, 8):
            c0 = S.cx(z)
            S.stroke([(c0-1.6, z), (c0, z+1.6), (c0+1.6, z)], .45, gilt)
        sdiamond(S, 76, .9, gilt, top)
    return lambda: sheath(B, 13, '3b2a22', gilt, edge='2a1c16', window=2, chape=8, deco=deco)


@sword(58)
def _():  # Silverswept: long triangular blade, swept knuckle-bow hilt, rose gems
    rose, sil, side = 'e05a7a', 'd5dce2', 'aab3bd'
    B = blade([(10, -4.5, 4.5, 1.0), (30, -3.6, 3.6, 1.0), (50, -2.6, 2.6), (70, -1.5, 1.5, .8), (82, -.7, .7, .7)],
              (90, 0), ('c6ced6', 'f2f6f9'))
    B.inlay([(-1.2, 14), (1.2, 14), (.3, 62), (-.3, 62)], '9aa4b0')
    B.stroke([(0, 16), (0, 46)], .3, rose, .22)
    rod((-10, Y, 11), (10, Y, 11), 1.2, 1.2, sil)
    chain([(10, 11), (9.4, 6), (7.8, 0), (6, -6), (3.4, -11), (1.2, -13.2)], 1.1, .9, sil)
    chain([(-9.5, 11), (-11, 13.5), (-11.5, 16)], 1.1, .7, sil)
    ball(-11.5, 16.6, 1.2, sil)
    box(0, Y, 11, 4.4, 3.6, 3.4, side)
    gem(0, 11, 1.2, rose, 1.8)
    grip(-11, 9.4, 2.1, '1d1a24')
    wraps(-10.4, 8.8, 2.1, sil, 7, .4)
    ball(0, -13.8, 2.9, sil, sides=8)
    gem(0, -13.8, 1.0, rose, 2.6)

    def deco(S):
        for z in (22, 40, 58):
            c0, h = S.cx(z), S.half(z)
            S.inlay([(c0-.4, z), (c0+.4, z), (c0, z+9)], sil)
        sdiamond(S, 70, .9, sil, rose)
    return lambda: sheath(B, 12.8, '1d1a24', sil, edge='111018', window=1.5, chape=10, deco=deco)


@sword(59)
def _():  # Tiered fang: stepped obsidian blade with gold edges, stepped gold guard, turquoise
    tq, gold2 = '30c0b0', 'e0b040'
    B = blade([(10, -4.2, 4.2), (30, -4.2, 4.2), (30.6, -3.5, 3.5), (48, -3.5, 3.5), (48.6, -2.8, 2.8),
               (64, -2.8, 2.8), (64.6, -2.1, 2.1), (76, -2.1, 2.1)], (88, 0), ('2f2b36', 'e8b850'))
    for z, h in ((20, 2.2), (39, 1.6), (56, 1.1), (70, .7)):
        B.inlay([(-.7, z-.7), (.7, z-.7), (.7, z+.7), (-.7, z+.7)], tq)
        B.stroke([(-h, z-3), (-h, z+3)], .3, gold2)
        B.stroke([(h, z-3), (h, z+3)], .3, gold2)
    box(0, Y, 10.6, 20, 3.8, 1.6, gold2)
    box(0, Y, 12.0, 14, 3.4, 1.4, 'c8962a')
    box(0, Y, 13.2, 8, 3.0, 1.2, gold2)
    gem(0, 10.6, .9, tq, 1.9)
    mirror(lambda s: gem(6.5*s, 10.6, .7, tq, 1.9))
    grip(-11, 10.2, 2.2, '1f1b24')
    wraps(-10, 9, 2.2, gold2, 6, .5)
    box(0, Y, -11.6, 6, 3.8, 1.6, gold2)
    box(0, Y, -13.0, 4.4, 3.4, 1.6, 'c8962a')
    box(0, Y, -14.4, 2.8, 3.0, 1.6, gold2)
    gem(0, -11.6, .6, tq, 1.9)

    def deco(S):
        for z in (24, 40, 56):
            c0 = S.cx(z)
            for k, w in enumerate((2.4, 1.6, .8)):
                S.stroke([(c0-w, z+k*1.4), (c0+w, z+k*1.4)], .5, gold2)
            S.inlay([(c0-.5, z+4), (c0+.5, z+4), (c0+.5, z+5), (c0-.5, z+5)], tq)
    return lambda: sheath(B, 14, '1f1b24', gold2, edge='141018', window=1.5, deco=deco)


@sword(60)
def _():  # Gilded crescent: curved single-edged blade, gilt shell guard, bird-head pommel, jade
    jd = '4fbf8f'
    rings = []
    for z in range(10, 84, 7):
        xc = 4.0*((z-10)/78)**2
        hw = 2.8-.006*(z-10)
        rings.append((z, xc-hw, xc+hw))
    B = blade(rings, (90, 4.4), ('c0c8cf', 'f0f4f7', '8d97a1'))
    B.stroke([(4.0*((z-10)/78)**2+.9, z) for z in range(14, 76, 8)], .3, gilt)
    shell = [(-7, 9), (-6, 12), (-3, 13.4), (0, 13.8), (3, 13.4), (6, 12), (7, 9), (4, 8), (0, 7.6), (-4, 8)]
    slab(shell, 1.3, gilt, 'c08a30')
    for x in (-4.5, -1.5, 1.5, 4.5):
        stroke([(x*.35, 8.4), (x, 12.6)], .35, 'c08a30', 1.3)
    gem(0, 9.6, 1.1, jd, 1.3)
    grip(-11, 8.4, 2.2, 'e8dcc4')
    wraps(-10, 7.6, 2.2, gilt, 5, .5)
    slab([(-1.6, -10.5), (1.6, -10.5), (2.4, -14), (1.4, -17.2), (-1.2, -18.2), (-3.8, -17.2), (-2.4, -16.4), (-1.8, -14.2)],
         1.3, gilt, 'c08a30')
    gem(-.4, -16.4, .6, jd, 1.3)

    def deco(S):
        for z in (28, 46, 64):
            sdiamond(S, z, 1.0, gilt, jd)
    return lambda: sheath(B, 14, 'e8dcc4', gilt, edge='c8b898', bands=(37, 55), deco=deco)


# ---------------------------------------------------------------- tier 3: legendary

@sword(61)
def _():  # Starfall: night-blue blade with cyan edges and a star lozenge near the tip, star guard
    cy, glow, sil, side = '5ff0ff', 'd8ffff', 'dfe6ee', '9aa6b4'
    B = blade([(10, -2.6, 2.6), (60, -2.4, 2.4), (70, -1.9, 1.9), (75, -3.8, 3.8), (78.5, -1.0, 1.0)], (90, 0),
              ('1e2a52', cy))
    B.stroke([(0, 20), (0, 70)], .35, cy)
    for z in (30, 46, 62):
        B.inlay(star(0, z, 1.6, .5, 4), glow, .22)
    B.inlay(star(0, 75, 1.8, .6, 4), glow)
    slab(star(0, 11, 9, 3.6, 8, 90+22.5), 1.3, sil, side)
    slab(star(0, 11, 4.4, 2.2, 8, 90), 1.6, '2a3a6e')
    gem(0, 11, 1.6, cy, 1.6)
    grip(-11, 6, 2.2, '141a33')
    wraps(-10, 5.4, 2.2, sil, 6, .45)
    slab(star(0, -15, 4.2, 1.6, 4), 1.2, sil, side)
    gem(0, -15, 1.0, cy, 1.2)

    def deco(S):
        dots = [(-1.0, 24), (.8, 30), (-.4, 37), (1.0, 45), (-.9, 52), (.5, 60), (-.6, 68)]
        pts = [(S.cx(z)+x, z) for x, z in dots]
        S.stroke(pts, .25, '2f8fb0')
        for x, z in pts:
            S.inlay(star(x, z, .9, .3, 4), cy, .22)
    return lambda: sheath(B, 19.6, '141a33', sil, edge='0c1022', chape=10, bands=(42,), window=1.5, deco=deco)


@sword(62)
def _():  # Emberheart: flickering obsidian blade with ember edges and cracks, flame guard
    em, yel, red, blk = 'ff7a2a', 'ffcf4a', 'c8321e', '231c1e'

    def tri(u):
        return 2*abs(u-math.floor(u+.5))
    rings = []
    for k in range(25):
        z = 10+k*2.9
        hw = 2.5+1.3*math.sin(math.pi*(z-10)/82)
        rings.append((z, -hw-.7*tri((z-10)/7), hw+.7*tri((z-10)/7+.5)))
    B = blade(rings, (89, .6), (blk, em))
    B.stroke([(0, 15), (.5, 24), (-.4, 33), (.6, 44), (-.3, 55), (.3, 66), (0, 74)], .45, em)
    B.stroke([(.5, 24), (1.6, 28)], .3, yel, .2)
    B.stroke([(-.4, 33), (-1.7, 38)], .3, yel, .2)
    B.stroke([(.6, 44), (1.9, 50)], .3, yel, .2)
    B.stroke([(-.3, 55), (-1.5, 60)], .3, yel, .2)
    outer = [(1.5, 9), (8, 9.5), (13.5, 13), (11, 13.4), (13, 17.5), (8.5, 13.6), (6.5, 15.5), (5, 12.5), (2, 13)]
    mid = [(2, 9.6), (7, 10.2), (10.5, 12.6), (8.2, 12.6), (8.6, 14.6), (6, 12.4), (4.6, 13.6), (3.6, 11.6), (2, 11.8)]
    inner = [(2.5, 10), (5.5, 10.4), (7.2, 11.8), (5, 11.6), (4.2, 12.6), (3, 11.2)]
    mirror(lambda s: (slab(mx(outer, s), .9, red), slab(mx(mid, s), 1.15, em), slab(mx(inner, s), 1.4, yel)))
    box(0, Y, 11, 4.4, 3.8, 4, blk)
    gem(0, 11, 1.5, 'ff9a3a', 1.9)
    grip(-11, 8.8, 2.2, '1a1416')
    wraps(-10, 8.2, 2.2, red, 6, .5)
    pommel([(-20, .2, 0), (-16.2, 2.4, 0), (-12.4, .6, 0)], 'ff8a2a', 4)
    mirror(lambda s: chain([(0, -10.8), (2.4*s, -13.4), (2*s, -17)], .8, .25, blk))

    def deco(S):
        S.stroke([(S.cx(18), 18), (S.cx(30)+.8, 30), (S.cx(42)-.6, 42), (S.cx(56)+.7, 56), (S.cx(70)-.4, 70)], .45, em)
        for z, d in ((30, 1), (42, -1), (56, 1)):
            S.stroke([(S.cx(z)+.7*d, z), (S.cx(z)+2.0*d, z+4)], .3, yel)
    return lambda: sheath(B, 13.8, '2a1f1f', 'c8781e', edge='1a1414', bands=(50,), window=2.5, deco=deco)


@sword(63)
def _():  # Sunforged crown: pale-gold blade with a three-pronged crown tip, sunburst halo guard
    gold2, emb, ray = 'e0b040', 'ff8a1a', 'ffb02a'
    cols = ('e8c46e', 'fff4c8')
    body = blade([(10, -3.0, 3.0), (24, -3.6, 3.6), (72, -3.6, 3.6), (76, -3.5, 3.5)], None, cols)
    mid = blade([(75, -1.9, 1.9), (82, -1.2, 1.2)], (90, 0), cols)
    left = blade([(75, -3.5, -1.6), (79, -3.4, -2.0)], (84.5, -3.0), cols)
    right = blade([(75, 1.6, 3.5), (79, 2.0, 3.4)], (84.5, 3.0), cols)
    body.stroke([(0, 26), (0, 72)], .45, 'fff0a0')
    for s in (-1, 1):
        body.stroke([(.3*s, 26), (1.8*s, 40)], .3, ray)
        body.stroke([(.3*s, 26), (2.2*s, 32)], .3, ray)
    gem(0, 24.5, 1.1, emb, .9)
    mirror(lambda s: chain(mx(arc(0, 15, 8.4, -62, 62, 8), s), .9, .9, gold2))
    for a in (-60, -30, 0, 30, 60):
        r = math.radians(a)
        mirror(lambda s: rod((9.2*math.cos(r)*s, Y, 15+9.2*math.sin(r)),
                             ((12.6 if a % 60 == 0 else 11.2)*math.cos(r)*s, Y, 15+(12.6 if a % 60 == 0 else 11.2)*math.sin(r)),
                             .8, .1, ray, 4))
    rod((-7.6, Y, 10), (7.6, Y, 10), 1.3, 1.3, gold2)
    box(0, Y, 10, 4.4, 3.4, 3.2, gold2)
    gem(0, 10, 1.4, emb, 1.7)
    grip(-11, 8.6, 2.2, 'f2ead8')
    wraps(-10, 8, 2.2, gold2, 6, .5)
    disc(-13.8, 3, 1, gold2, 12)
    for k in range(8):
        a = math.radians(k*45+22.5)
        rod((2.8*math.cos(a), Y, -13.8+2.8*math.sin(a)), (4.6*math.cos(a), Y, -13.8+4.6*math.sin(a)), .6, .1, ray, 4)
    gem(0, -13.8, 1.1, emb, 1)

    def deco(S):
        for z in (30, 52):
            c0 = S.cx(z)
            S.inlay(arc(c0, z, 1.2, 0, 360, 8)[:-1], emb)
            for a in range(0, 360, 45):
                r = math.radians(a)
                S.stroke([(c0+1.6*math.cos(r), z+1.6*math.sin(r)), (c0+2.6*math.cos(r), z+2.6*math.sin(r))], .35, gold2)
        S.stroke([(S.cx(66), 64), (S.cx(66), 72)], .5, emb)
    return lambda: sheath([body, mid, left, right], 23.2, 'efe6d4', gold2, edge='cbbf9f', bands=(41,), window=2, deco=deco)


@sword(64)
def _():  # Bonewyrm fang: toothed bone blade with jade runes, horned skull guard, claw-held orb
    jd, bone, bone2, dk = '6dffb0', 'd8c8a4', 'b8a47e', '4a3a2a'
    L, R = [(10, -2.6)], [(10, 2.6)]
    for k in range(6):
        z = 16+k*9.6
        hw = 3.2-(z-12)*.014
        L += [(z, -hw), (z+3.2, -hw-1.1), (z+3.6, -hw)]
        R += [(z+4.6, hw), (z+7.8, hw+1.0), (z+8.2, hw)]
    L += [(80, -1.8)]
    R += [(80, 1.4)]
    B = blade(edges(L, R), (89, -.6), ('e8dcc0', 'fff6e0'))
    B.stroke([(0, 15), (.5, 26), (-.5, 37), (.5, 48), (-.5, 59), (.3, 70)], .4, jd)
    for z in range(18, 72, 6):
        B.inlay([(-1.0, z), (1.0, z), (.8, z+1.2), (-.8, z+1.2)], bone2, .22)
    horn = [(2, 11), (7, 11.5), (11, 14), (12.5, 18), (11.5, 22)]
    mirror(lambda s: chain(mx(horn, s), 1.8, .15, [bone, bone2]))
    slab([(-3.2, 8.6), (3.2, 8.6), (3.6, 12.4), (0, 14.6), (-3.6, 12.4)], 1.6, bone, bone2)
    mirror(lambda s: gem(1.3*s, 11.6, .75, jd, 1.6))
    slab([(-1.6, 9.2), (1.6, 9.2), (0, 10.2)], 1.65, dk)
    grip(-11, 9, 2.2, '3a2a22')
    wraps(-10, 8, 2.2, bone, 5, .6)
    ball(0, -15.6, 2.3, jd)
    mirror(lambda s: chain([(0, -10.8), (2.6*s, -13.6), (2.6*s, -16.4), (1.2*s, -18.2)], .7, .2, dk))
    rod((0, Y, -11), (0, Y-2.4, -13.8), .7, .5, dk)
    rod((0, Y-2.4, -13.8), (0, Y-1.8, -17), .5, .15, dk)

    def deco(S):
        for z in range(20, 74, 6):
            c0 = S.cx(z)
            S.inlay([(c0-1.5, z), (c0+1.5, z), (c0+1, z+2.2), (c0-1, z+2.2)], bone)
            sdiamond(S, z+3.2, .35, jd)
    return lambda: sheath(B, 14.8, '2e2620', bone, edge='1e1814', window=2.5, deco=deco)


@sword(65)
def _():  # Tidewrath: teal blade with breaking-wave crests on one edge, wave-curl guard, pearl
    cy, pearl, sil = '7ff6ff', 'eef6f4', 'd5dce2'
    L = [(10, -2.6), (70, -2.6), (78, -1.8), (84, -.9)]
    R = [(10, 2.6)]
    for k in range(5):
        z = 18+k*10
        R += [(z, 2.5), (z+6, 3.9), (z+8.5, 3.4), (z+10, 2.5)]
    R += [(74, 2.6), (82, 1.2)]
    B = blade(edges(L, R), (89, -.4), ('1f6f80', cy))
    B.stroke([(0, 14), (0, 70)], .35, cy)
    for k in range(5):
        z = 18+k*10
        B.stroke([(-.2, z+2), (1.1, z+6), (.6, z+7.4)], .3, 'd8ffff', .2)
    curl = [(0, 11), (6, 10.4)]+spiral(10, 14, 4, 1.0, -90, 200, 11)
    mirror(lambda s: chain(mx(curl, s), 1.3, .35, [sil, pearl], 5))
    ball(0, 11, 2.3, pearl)
    gem(0, 11, .9, cy, 2.0)
    grip(-11, 8.6, 2.2, teal)
    wraps(-10, 8, 2.2, sil, 6, .5)
    loft([(-13.4, 2.2, 2.2, 0, Y), (-12, 2.6, 2.6, 0, Y), (-10.6, 1.4, 1.4, 0, Y)], [sil, sil], 8)
    ball(0, -15.6, 2.6, pearl, sides=8)

    def deco(S):
        for z in (26, 46, 64):
            c0 = S.cx(z)
            S.stroke(spiral(c0, z, 2.0, .5, 180, 500, 8), .35, cy)
        S.stroke([(S.cx(z)+(.8 if k % 2 else -.8), z) for k, z in enumerate(range(16, 76, 4))], .3, sil)
    return lambda: sheath(B, 13.6, '0f3440', sil, edge='0a2430', window=3, deco=deco)


@sword(66)
def _():  # Voidglass: faceted violet crystal blade with a glowing core, crystal-shard guard
    vio, hot, lit, dk = '6a3a9a', 'd070ff', 'f0b0ff', '2a1840'
    rings = [(10, -2.4, 2.4, .9), (18, -3.6, 3.0, 1.2), (26, -2.6, 3.8, .9), (34, -3.8, 2.6, 1.2),
             (42, -2.8, 3.6, .9), (50, -3.4, 2.6, 1.2), (58, -2.4, 3.2, .9), (66, -3.0, 2.2, 1.2), (74, -1.8, 2.4, .9)]
    B = blade(rings, (89, .2), [('3a2050', hot), ('4a2a66', lit)]*4+[('3a2050', hot)], b=1.0)
    B.stroke([(0, 12), (.3, 22), (-.3, 30), (.3, 38), (-.3, 46), (.2, 54), (-.2, 62), (.1, 70)], .5, 'ff80ff', .35)
    pommel([(7, .3, .3), (11, 3, 2.4), (15, .3, .3)], dk, 4)
    mirror(lambda s: rod((1*s, Y, 11), (12*s, Y, 15), 1.6, .15, hot, 4))
    mirror(lambda s: rod((1*s, Y, 10), (10*s, Y, 6), 1.3, .15, vio, 4))
    mirror(lambda s: rod((2*s, Y, 12), (9*s, Y, 17), 1.0, .1, lit, 4))
    grip(-11, 7.5, 2.1, '1a1424')
    wraps(-10, 7, 2.1, hot, 5, .5)
    rod((0, Y, -11), (0, Y, -20), 2.2, .15, vio, 4)
    mirror(lambda s: rod((0, Y, -12), (3.4*s, Y, -16.5), 1.0, .1, hot, 4))

    def deco(S):
        for z in (24, 40, 56, 70):
            c0 = S.cx(z)
            S.inlay([(c0, z-2.6), (c0+1.0, z-.4), (c0+.3, z+2.4), (c0-.9, z+.2)], hot)
            S.inlay([(c0, z-1.2), (c0+.4, z), (c0, z+1), (c0-.4, z)], lit, .22)
    return lambda: sheath(B, 15.2, '1a1424', vio, edge='100c18', bands=(48,), window=3, deco=deco)


@sword(67)
def _():  # Stormcleft: lightning-bolt blade with electric edges, jagged wing guard, bolt pommel
    yel, cy, st = 'ffef7a', 'aef8ff', '5a6a8a'
    path = [(10, 0), (30, 2.2), (32, -1.6), (52, 1.8), (54, -1.6), (72, 1.4)]
    rings = []
    for z, xc in path:
        hw = 3.0-(z-10)*.01
        rings.append((z, xc-hw, xc+hw))
    B = blade(rings, (88, 0), ('2e3c5c', yel))
    B.stroke([(0, 14), (1.8, 29), (-1.2, 33), (1.4, 51), (-1.2, 55), (1.0, 70)], .45, cy)
    wing = [(1.5, 9), (6, 11), (14, 16.5), (9, 11.4), (13, 11), (8, 9.2), (12, 7), (5, 7.8)]
    mirror(lambda s: slab(mx(wing, s), 1.0, st, '3c4a66'))
    mirror(lambda s: stroke(mx([(6, 10.2), (12.6, 14.6)], s), .35, yel, 1.0))
    box(0, Y, 10, 4.4, 3.8, 4, '3c4a66')
    gem(0, 10, 1.3, cy, 1.9)
    grip(-11, 8.4, 2.2, '2a3450')
    wraps(-10, 7.4, 2.2, yel, 5, .5)
    slab([(-1.6, -10.5), (1.8, -10.5), (.6, -14), (2.4, -14), (-1.2, -19.5), (-.2, -15.4), (-2, -15.4)], 1.2, yel, 'd8c24a')

    def deco(S):
        for z in (22, 44, 64):
            c0 = S.cx(z)
            S.stroke([(c0+1, z-4), (c0-.8, z), (c0+.8, z), (c0-1, z+4)], .5, yel)
    return lambda: sheath(B, 12.8, '232b40', st, edge='181e30', bands=(33, 55), window=3, deco=deco)


@sword(68)
def _():  # Ashen phoenix: ember-gradient feather blade with a gold quill, phoenix-wing guard
    gold2, red, em = 'f0b040', 'e0521e', 'ff8a2a'
    L = [(10, -2.0), (34, -3.6), (34.2, -2.2), (36.2, -3.6), (45, -4.0), (58, -3.8), (58.2, -2.4), (60.2, -3.6),
         (72, -2.6), (82, -1.2)]
    R = [(10, 2.0), (34, 3.6), (45, 4.0), (46, 4.0), (46.2, 2.6), (48.2, 3.9), (60, 3.5), (70, 2.9), (70.2, 1.6),
         (72.2, 2.6), (82, 1.4)]
    rings = edges(L, R)
    grad = ['a82a1a', 'c83a1e', 'e0521e', 'f06a24', 'ff8a2a', 'ffa83a', 'ffc84a', 'ffe07a']
    cols = []
    for (z0, _, _), (z1, _, _) in zip(rings, rings[1:]+[(88, 0, 0)]):
        g = grad[min(7, int(((z0+z1)/2-10)/78*8))]
        cols.append((g, 'ffe8a0'))
    B = blade(rings, (89, .4), cols)
    B.stroke([(0, 12), (0, 82)], .5, 'fff0b0')
    for z in (24, 40, 54, 66):
        B.stroke([(0, z), (-1.6, z+3)], .25, 'fff0b0')
        B.stroke([(0, z+2), (1.6, z+5)], .25, 'fff0b0')
    wing = [(1.5, 8.5), (6, 10), (11, 13), (14.5, 19), (15, 24), (12.5, 20.5), (12.8, 23.4), (10.4, 19), (10, 21.6),
            (8.2, 17), (7.2, 18.6), (5.6, 14.4), (2, 12.5)]
    inner = [(1.5, 9), (6, 10.6), (10, 13), (12, 16.5), (8.5, 14.8), (5, 13)]
    mirror(lambda s: (slab(mx(wing, s), .9, gold2, 'c8862a'), slab(mx(inner, s), 1.2, red)))
    box(0, Y, 10.6, 4.2, 3.6, 4, gold2)
    gem(0, 10.6, 1.3, em, 1.8)
    grip(-11, 9, 2.2, '3a3230')
    wraps(-10, 8, 2.2, gold2, 6, .5)
    slab([(-1, -10.8), (1, -10.8), (1.4, -17), (0, -20), (-1.4, -17)], 1.0, gold2, 'c8862a')
    mirror(lambda s: slab(mx([(.6, -10.8), (2, -11.4), (4.6, -17.4), (3.4, -18.6), (1.6, -15)], s), .8, red))

    def deco(S):
        for z, c in ((22, red), (38, em), (54, gold2), (68, em)):
            c0 = S.cx(z)
            S.inlay([(c0, z-2.4), (c0+1.3, z+.6), (c0, z+3.6), (c0-1.3, z+.6)], c)
            S.stroke([(c0, z-2.6), (c0, z+3.6)], .25, 'fff0b0', .22)
    return lambda: sheath(B, 13.6, '8a817a', gold2, edge='5e5650', bands=(45,), window=2.5, deco=deco)


# ---------------------------------------------------------------- build

# Designs keep their original numbers; meshes shift past the legendary swords at Weapon5-11.
for i in range(37, 69):
    scabbard = SWORDS[i]()
    held = part('Weapon'+str(i+7), 89, 30, show=False)
    held.location.y -= 6
    scabbard()
    part('Scabbard'+str(i+7), show=False)
