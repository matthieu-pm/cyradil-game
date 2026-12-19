# Dirks 101-132 and their sheaths, exec'd by hero.py.
# Frame matches Weapon3: grip along Z on the axis x=0, y=Y; blade rises along +Z from the guard
# at z~10 to a tip between z 40 and 50, blade width along X, thickness along Y.
Y = -5.0

IRON, IRONL = '5c6470', '7d8894'
BRASS, COPPER, GILT, SILVER = 'b97743', 'b0643a', 'ffbd50', 'dfe6ee'
BLACK, BONE, ASH, TAN, CORD = '1e1c24', 'e6d8b8', 'c49a6c', 'a8693e', 'c9a36a'
RUBY, SAPPHIRE, EMERALD, AMETHYST = 'e0304a', '3f6dff', '25c07a', 'a05ce0'
TOPAZ, GARNET, AQUA, PEARL = 'ffb030', 'a11d33', '6fe3d6', 'f4efe6'


def newell(pts):
    n = Vector()
    for i in range(len(pts)):
        a, b = Vector(pts[i-1]), Vector(pts[i])
        n += Vector(((a.y-b.y)*(a.z+b.z), (a.z-b.z)*(a.x+b.x), (a.x-b.x)*(a.y+b.y)))
    return n


def face(pts, color, inside):
    """One flat face, wound so its normal points away from the inside point."""
    pts = [tuple(p) for p in pts]
    centre = sum((Vector(p) for p in pts), Vector())/len(pts)
    if newell(pts).dot(centre-Vector(inside)) < 0:
        pts = pts[::-1]
    poly(pts, color)


def hull(points):
    pts = sorted(set(points))
    def cross(o, a, b):
        return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) > 1 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) > 1 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1]+upper[:-1]


def slab(points, th, color, side=None, y=Y):
    """Convex plate in the XZ plane (points are (x, z)), th thick on each side of y."""
    h = hull(points)
    inside = (sum(p[0] for p in h)/len(h), y, sum(p[1] for p in h)/len(h))
    front = [(x, y-th, z) for x, z in h]
    back = [(x, y+th, z) for x, z in h]
    face(front, color, inside)
    face(back, color, inside)
    for i in range(len(h)):
        face((front[i-1], front[i], back[i], back[i-1]), side or color, inside)


def gem(x, z, rx, ry, rz, c1, c2=None, y=Y, n=4):
    ring = [(x+rx*math.cos(math.tau*k/n), y+ry*math.sin(math.tau*k/n), z) for k in range(n)]
    top, bottom = (x, y, z+rz), (x, y, z-rz)
    for k in range(n):
        face((ring[k-1], ring[k], top), c1 if k % 2 else (c2 or c1), (x, y, z))
        face((ring[k-1], ring[k], bottom), (c2 or c1) if k % 2 else c1, (x, y, z))


def stone(x, z, r, y0, out, c1, c2, n=6):
    """Faceted stone set into a surface at y=y0, its table facing out (-1 front, +1 back)."""
    def ring(y, rr, turn=0):
        return [(x+rr*math.cos(math.tau*(k+turn)/n), y, z+rr*math.sin(math.tau*(k+turn)/n)) for k in range(n)]
    base, girdle, table = ring(y0-out*.5, r*.9), ring(y0+out*.2*r, r), ring(y0+out*.55*r, r*.55, .5)
    inside = (x, y0, z)
    face(base, c1, inside)
    for k in range(n):
        face((base[k-1], base[k], girdle[k], girdle[k-1]), c1, inside)
        face((girdle[k-1], girdle[k], table[k-1]), c1 if k % 2 else c2, inside)
        face((girdle[k], table[k], table[k-1]), c2 if k % 2 else c1, inside)
    face(table, c2, inside)


def stones(x, z, r, th, c1, c2, y=Y):
    stone(x, z, r, y-th, -1, c1, c2)
    stone(x, z, r, y+th, 1, c1, c2)


def ball(x, z, r, color, c2=None, sides=8, y=Y):
    loft([(z-r, r*.4, r*.4, x, y), (z-r*.7, r*.8, r*.8, x, y), (z, r, r, x, y),
          (z+r*.7, r*.8, r*.8, x, y), (z+r, r*.4, r*.4, x, y)],
         [color, c2 or color, c2 or color, color], sides)


def chain(points, radii, color, sides=6):
    for i in range(len(points)-1):
        rod(points[i], points[i+1], radii[i], radii[i+1], color, sides)


def arc(cx, cz, R, a0, a1, n, y=Y):
    return [(cx+R*math.cos(math.radians(a0+(a1-a0)*k/n)), y,
             cz+R*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n+1)]


def disc(centre, normal, R, th, color, sides=10):
    c, n = Vector(centre), Vector(normal).normalized()
    rod(c-n*th, c+n*th, R, R, color, sides)


def wrap(z0, z1, r, cols, n, bump=.14, ratio=1.0, x=0, sides=8):
    """Grip of n bands alternating between cols; odd bands are raised (wire or cord)."""
    count_odd = n//2
    unit = (z1-z0)/(n-count_odd+count_odd*ratio)
    rings, palette, z = [], [], z0
    for k in range(n):
        h = unit*(ratio if k % 2 else 1)
        rr = r*(1+bump) if k % 2 else r
        if k:
            palette.append(cols[1 % len(cols)])
        rings += [(z, rr, rr, x, Y), (z+h, rr, rr, x, Y)]
        palette.append(cols[k % len(cols)])
        z += h
    loft(rings, palette, sides)


def section(xl, xr, t, kind, bev):
    w = xr-xl
    xc = (xl+xr)/2
    b = min(bev, w*.3)
    if kind == 'diamond':
        return [(xl, 0), (xl+b, .55*t), (xc, t), (xr-b, .55*t), (xr, 0)], 'effe'
    if kind == 'flat':
        return [(xl, 0), (xl+b, t), (xr-b, t), (xr, 0)], 'efe'
    if kind == 'fuller':
        g = w*.16
        return [(xl, 0), (xl+b, .7*t), (xc-g, .7*t), (xc, .3*t), (xc+g, .7*t), (xr-b, .7*t), (xr, 0)], 'efggfe'
    if kind == 'spine':
        return [(xl, 0), (xl, .85*t), (xl+.45*w, .85*t), (xr, 0)], 'sfe'
    if kind == 'spine_r':
        return [(xl, 0), (xr-.45*w, .85*t), (xr, .85*t), (xr, 0)], 'efs'
    raise ValueError(kind)


def centre(ring):
    return sum((Vector(p) for p in ring), Vector())/len(ring)


def blade(st, tip, flat, edge, kind='diamond', t=1.1, bev=1.0, groove=None, spine=None, paint=None, taper=.45):
    """Blade from horizontal stations (z, left x, right x[, thickness]) up to a tip (x, z) or a flat top."""
    roles = {'e': edge, 'f': flat, 'g': groove or flat, 's': spine or flat}
    z0 = st[0][0]
    zt = tip[1] if tip else st[-1][0]
    rings = []
    for s in st:
        z, xl, xr = s[:3]
        ti = s[3] if len(s) > 3 else t*(1-taper*(z-z0)/max(1e-6, zt-z0))
        pts, order = section(xl, xr, ti, kind, bev)
        rings.append([(x, Y-f, z) for x, f in pts]+[(x, Y+f, z) for x, f in pts[-2:0:-1]])
    order = order+order[::-1]

    def colours(i, z):
        c = dict(roles)
        if paint:
            c.update(paint(i, z) or {})
        return c
    face(rings[0], flat, centre(rings[0])+Vector((0, 0, 1)))
    for i in range(len(rings)-1):
        a, b = rings[i], rings[i+1]
        inside = (centre(a)+centre(b))/2
        c = colours(i, (a[0][2]+b[0][2])/2)
        for k in range(len(a)):
            face((a[k-1], a[k], b[k], b[k-1]), c[order[k-1]], inside)
    last = rings[-1]
    if tip:
        c = colours(len(rings)-1, (last[0][2]+tip[1])/2)
        point = (tip[0], Y, tip[1])
        for k in range(len(last)):
            face((last[k-1], last[k], point), c[order[k-1]], centre(last))
    else:
        face(last, flat, centre(last)-Vector((0, 0, 1)))


def bent(zs, c, hw):
    return [(z, c(z)-hw(z), c(z)+hw(z)) for z in zs]


def span(st, tip, z):
    pts = [tuple(s[:3]) for s in st]+([(tip[1], tip[0], tip[0])] if tip else [])
    found = []
    for a, b in zip(pts, pts[1:]+[pts[-1]]):
        if a[0]-1e-6 <= z <= b[0]+1e-6:
            f = (z-a[0])/(b[0]-a[0]) if b[0]-a[0] > 1e-9 else 0
            found.append((a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f))
    if not found:
        return None
    return min(v[0] for v in found), max(v[1] for v in found)


def hexring(z, xl, xr, d):
    k = min(.9, (xr-xl)*.2)
    return [(xl, Y, z), (xl+k, Y-d, z), (xr-k, Y-d, z), (xr, Y, z), (xr-k, Y+d, z), (xl+k, Y+d, z)]


def tube(knots, cols):
    rings = [hexring(*k) for k in knots]
    face(rings[0], cols if isinstance(cols, str) else cols[0], centre(rings[0])+Vector((0, 0, 1)))
    for i in range(len(rings)-1):
        a, b = rings[i], rings[i+1]
        colour = cols if isinstance(cols, str) else cols[i]
        for k in range(len(a)):
            face((a[k-1], a[k], b[k], b[k-1]), colour, (centre(a)+centre(b))/2)
    face(rings[-1], cols if isinstance(cols, str) else cols[-1], centre(rings[-1])-Vector((0, 0, 1)))


class Sheath:
    """Hexagonal sheath that follows (and encloses) the outline of one or more blades."""

    def __init__(self, shapes, body, throat=None, chape=None, start=12, d=2.2, pad=.9, smooth=None,
                 extra=(), end=2.8, chape_len=5, throat_len=2.2):
        tops = [(tip[1], tip[0]) if tip else (st[-1][0], (st[-1][1]+st[-1][2])/2) for st, tip in shapes]
        top, tx = max(tops)
        self.top, self.tx, self.d = top, tx, d

        def env(z):
            xs = [v for v in (span(st, tip, z) for st, tip in shapes) if v]
            xs += [(xl, xr) for zl, zh, xl, xr in extra if zl-1e-6 <= z <= zh+1e-6]
            if not xs:
                return tx-.2, tx+.2
            return min(v[0] for v in xs), max(v[1] for v in xs)
        if smooth:
            # Even knots smooth out waves and teeth; the last few tighten so the point stays sharp.
            zs = [start+(top-start)*f for f in [.72*k/smooth for k in range(smooth+1)]+[.84, .93, 1.0]]
            knots = []
            for j, z in enumerate(zs):
                lo, hi = zs[max(0, j-1)], zs[min(len(zs)-1, j+1)]
                samples = [env(lo+(hi-lo)*q/60) for q in range(61)]
                knots.append((z, min(a for a, b in samples)-pad, max(b for a, b in samples)+pad, d))
        else:
            zs = {start, top}
            for st, tip in shapes:
                zs.update(s[0] for s in st)
                if tip:
                    zs.add(tip[1])
            for zl, zh, xl, xr in extra:
                zs.update((zl, zh))
            knots = []
            for z in sorted(z for z in zs if start <= z <= top):
                xl, xr = env(z)
                knots.append((z, xl-pad, xr+pad, d))
        knots.append((top+end, tx-.35, tx+.35, d*.45))
        self.knots = knots
        tube(knots, body)
        if throat:
            self.sleeve(start, start+throat_len, throat)
        if chape:
            self.sleeve(top-chape_len, top+end, chape)

    def at(self, z):
        k = self.knots
        if z <= k[0][0]:
            return k[0][1:]
        for a, b in zip(k, k[1:]):
            if a[0] <= z <= b[0]:
                f = (z-a[0])/(b[0]-a[0]) if b[0] > a[0] else 0
                return tuple(a[i]+(b[i]-a[i])*f for i in (1, 2, 3))
        return k[-1][1:]

    def cx(self, z):
        xl, xr, d = self.at(z)
        return (xl+xr)/2

    def sleeve(self, z0, z1, color, g=.25):
        zs = [z0]+[k[0] for k in self.knots if z0 < k[0] < z1]+[z1]
        rings = []
        for z in zs:
            xl, xr, d = self.at(z)
            rings.append((z, xl-g, xr+g, d+g))
        tube(rings, color)

    def mark(self, pts, color, lift=0):
        """Flat inlay on the front and back faces; pts are (x, z) inside the flat panel."""
        for side in (-1, 1):
            patch([(x, Y+side*(self.d+lift+.05), z) for x, z in pts], color)

    def jewel(self, z, c1, c2=None, size=1.0):
        stones(self.cx(z), z, 1.1*size, self.d, c1, c2 or c1)

    def stud(self, x, z, r, color, lift=0):
        """Small square boss pushed into the front and back faces."""
        box(x, Y, z, r*2, (self.d+lift)*2+.5, r*2, color)


def bud(z0, z1, r, cols, sides=6, x=0):
    """Teardrop pommel hanging below z0 (z1 < z0)."""
    h = z0-z1
    loft([(z1, .25, .25, x, Y), (z1+h*.25, r*.8, r*.8, x, Y), (z1+h*.55, r, r, x, Y), (z0, r*.6, r*.6, x, Y)],
         cols, sides)


DESIGNS = {}


def design(i):
    def register(f):
        DESIGNS[i] = f
        return f
    return register


# ---------------------------------------------------------------- Common


@design(101)
def ashwood():
    loft([(-11.5, 2.0, 1.9, 0, Y), (-2, 2.3, 2.1, 0, Y), (9.5, 2.0, 1.9, 0, Y)], [ASH, 'b48a5c'], 8)
    ball(0, -13.4, 2.6, IRON, IRONL)
    rod((-6, Y, 10), (6, Y, 10), 1.3, 1.3, IRON, 6)
    S, T = [(11, -2.8, 2.8), (16, -2.7, 2.7)], (0, 44)
    blade(S, T, '8f9ba6', 'c7d3da')
    return lambda: Sheath([(S, T)], TAN, IRON, IRON)


@design(102)
def skinner():
    loft([(8.6, 2.6, 2.1, 0, Y), (11.2, 2.4, 1.9, 0, Y)], [IRONL, IRONL], 8)
    box(0, Y, -1.3, 3.4, 2.6, 20.4, '7a4a2e')
    for z in (-7, -1, 5):
        box(0, Y, z, 1, 3.1, 1, BRASS)
    box(0, Y, -12.2, 3.8, 3.0, 1.8, IRONL)
    S = [(11, -1.7, 2.3), (20, -1.7, 2.9), (29, -1.7, 3.2), (35, -1.6, 2.7), (39, -1.3, 1.6)]
    T = (-0.6, 42.5)
    blade(S, T, '9aa7b2', 'd2dce2', 'spine', t=1.2, spine='8592a0')

    def sheath():
        s = Sheath([(S, T)], '4a2e22')
        s.sleeve(16, 19, '3a241b')
        for z in range(21, 37, 2):
            xl, xr, d = s.at(z)
            s.mark([(xr-1.5, z), (xr-1.2, z), (xr-1.2, z+1.1), (xr-1.5, z+1.1)], CORD)
    return sheath


@design(103)
def pricker():
    S, T = [(11, -1.3, 1.3, 1.1), (14, -1.15, 1.15, 1.0)], (0, 47)
    blade(S, T, 'a5b2bc', 'd5e0e6', bev=.5)
    for s in (-1, 1):
        chain([(0, Y, 10), (3.5*s, Y, 10.2), (5.8*s, Y, 12.4)], [1.0, .85, .6], IRON)
        ball(6*s, 12.7, .9, IRON)
    wrap(-11.5, 9.8, 1.9, ['2b2426', '8a5a3a'], 7)
    loft([(-17, .25, .25, 0, Y), (-12.5, 2.6, 2.6, 0, Y), (-11, 2.2, 2.2, 0, Y)], [IRON, IRONL], 4)
    return lambda: Sheath([(S, T)], '2b2426', IRON, IRON, pad=.8, d=2.0)


@design(104)
def guardsman():
    box(0, Y, 10.2, 15, 3.4, 2.4, IRON)
    wrap(-11.5, 9.2, 2.1, [CORD, 'a8834f'], 9)
    box(0, Y, -13.2, 4.2, 4.2, 3.2, IRON)
    box(0, Y, -15.2, 2.6, 2.6, 1.2, IRONL)
    S, T = [(11, -3.6, 3.6), (33, -3.3, 3.3), (38, -2.6, 2.6)], (0, 44.5)
    blade(S, T, 'a0acb6', 'd3dde3', 'fuller', t=1.3, groove='68747f',
          paint=lambda i, z: {'g': 'a0acb6'} if z > 35 else None)

    def sheath():
        s = Sheath([(S, T)], '5b3a29', IRON, IRON, pad=1.0, d=2.3)
        s.sleeve(22, 23.4, IRON)
        s.sleeve(31, 32.4, IRON)
    return sheath


@design(105)
def seax():
    loft([(-12.2, 2.2, 2.2, 0, Y), (-10.4, 2.2, 2.2, 0, Y)], [IRON, IRON], 8)
    loft([(-11, 1.8, 1.8, 0, Y), (-1, 2.2, 2.1, 0, Y), (9, 2.0, 1.9, 0, Y)], [BONE, 'd8c8a4'], 8)
    loft([(8.4, 2.2, 2.2, 0, Y), (10, 2.2, 2.2, 0, Y)], [IRON, IRON], 8)
    box(0, Y, 10.2, 5.6, 3.2, 1.8, IRON)
    S, T = [(11, -2.2, 1.6), (32, -3.1, 1.6)], (-2.7, 44)
    blade(S, T, '8c98a3', 'c9d4db', 'spine_r', t=1.3, spine='76828d')

    def sheath():
        s = Sheath([(S, T)], '78412b', BRASS)
        for z in range(16, 38, 4):
            xl, xr, d = s.at(z)
            s.stud(xr-1.3, z, .45, BRASS)
    return sheath


@design(106)
def rondel():
    loft([(9.3, 4.6, 4.6, 0, Y), (10.9, 4.6, 4.6, 0, Y)], ['6c7884', '6c7884'], 10)
    loft([(-11.5, 1.8, 1.8, 0, Y), (-6, 2.3, 2.3, 0, Y), (0, 2.4, 2.4, 0, Y), (6, 2.3, 2.3, 0, Y),
          (9.5, 1.9, 1.9, 0, Y)], ['6d4036', '5e372e', '6d4036', '5e372e'], 8)
    disc((0, Y, -14.6), (0, 1, 0), 3.4, 1.3, '6c7884')
    disc((0, Y, -14.6), (0, 1, 0), 1.2, 1.8, '8a96a2', 6)
    S, T = [(11, -1.9, 1.9, 1.5), (20, -1.6, 1.6, 1.3)], (0, 46)
    blade(S, T, '8796a3', 'c3cfd8', 'flat', bev=.7)

    def sheath():
        s = Sheath([(S, T)], '5a4a40', '6c7884', '6c7884', d=2.1)
        s.sleeve(26, 27, '6c7884')
    return sheath


@design(107)
def lobed():
    for s in (-1, 1):
        ball(2.4*s, 8.6, 2.5, 'b8864f', 'a8773f')
    loft([(10.1, 2.6, 2.0, 0, Y), (11.3, 2.6, 2.0, 0, Y)], [BRASS, BRASS], 8)
    loft([(-11, 1.9, 1.9, 0, Y), (0, 2.0, 2.0, 0, Y), (10.4, 1.7, 1.7, 0, Y)], ['b8864f', 'a8773f'], 8)
    loft([(-15.5, 2.4, 2.4, 0, Y), (-14.6, 3.0, 3.0, 0, Y)], [BRASS, BRASS], 8)
    loft([(-14.8, 3.2, 3.2, 0, Y), (-13.6, 3.2, 3.2, 0, Y), (-11.8, 1.8, 1.8, 0, Y), (-10.5, 1.9, 1.9, 0, Y)],
         ['b8864f', 'a8773f', 'b8864f'], 8)
    S, T = [(11, -1.5, 2.0), (36, -1.5, 1.8)], (-1.3, 46)
    blade(S, T, 'a5b2bc', 'd8e2e8', 'spine', t=1.1)

    def sheath():
        s = Sheath([(S, T)], '2a2230', chape=BRASS, d=2.0, pad=.8)
        s.sleeve(17, 17.8, CORD, .2)
        s.sleeve(19, 19.8, CORD, .2)
    return sheath


@design(108)
def boot():
    S, T = [(11, -3.0, 3.0), (22, -3.5, 3.5), (31, -2.3, 2.3)], (0, 40.5)
    blade(S, T, '7c8792', 'b9c4cc', t=1.2)
    chain([(0, Y, 10), (3.8, Y, 10), (5.8, Y, 12.6)], [1.1, 1.0, .7], IRON)
    chain([(0, Y, 10), (-3.8, Y, 10), (-5.8, Y, 7.4)], [1.1, 1.0, .7], IRON)
    wrap(-11.5, 9, 2.0, ['8a5a3a', '5b3a29'], 6)
    chain(arc(0, -14.7, 2.9, 0, 360, 10), [.75]*11, IRON)

    def sheath():
        s = Sheath([(S, T)], TAN, chape=IRON, d=2.2)
        s.sleeve(17, 19.5, '5b3a29')
        s.stud(s.cx(18.25), 18.25, .9, IRON, .25)
    return sheath


# ---------------------------------------------------------------- Rare

FERN, JADE, PINE = '536949', '368b87', '142f32'


@design(109)
def greenleaf():
    S = [(11, -1.5, 1.5), (15, -2.6, 2.6), (23, -4.0, 4.0), (31, -3.6, 3.6), (37, -2.1, 2.1)]
    T = (0, 46)
    blade(S, T, 'b6c2c9', 'e8f0f2', t=1.2)
    for s in (-1, 1):
        slab([(-.5*s, 9.4), (-1*s, 11.2), (-5*s, 11.0), (-8.6*s, 8.0), (-4.5*s, 8.2)], .4, FERN, JADE)
        rod((-.5*s, Y, 10), (-7.6*s, Y, 8.4), .5, .3, JADE, 4)
    wrap(-11.5, 9.0, 1.9, [JADE, PINE], 8)
    loft([(8.8, 1.6, 1.6, 0, Y), (11.4, 1.3, 1.3, 0, Y)], [FERN, JADE], 6)
    bud(-11.2, -17.5, 2.3, [FERN, JADE, FERN], 6)

    def sheath():
        s = Sheath([(S, T)], PINE, FERN, FERN, d=2.3)
        for z, size in ((19, 2.2), (27, 2.6), (35, 1.6)):
            x = s.cx(z)
            s.mark([(x, z-size), (x+size*.55, z), (x, z+size), (x-size*.55, z)], JADE)
    return sheath


@design(110)
def clipfang():
    S = [(11, -2.4, 2.0), (26, -3.2, 2.2), (33, -3.4, 2.2), (37, -3.2, 0.9), (41, -2.8, -0.6)]
    T = (-2.3, 45.5)
    blade(S, T, '9eabb6', 'd6e0e6', 'spine_r', t=1.3, spine='8a97a3',
          paint=lambda i, z: {'s': 'd6e0e6'} if z > 33 else None)
    chain([(-6.5, Y, 11.6), (-5, Y, 10), (5, Y, 10), (6.5, Y, 11.6)], [.8, 1.1, 1.1, .8], BRASS)
    wrap(-11.5, 9, 2.1, ['516894', '202742'], 9)
    loft([(-15, .5, .5, 0, Y), (-14.2, 2.0, 2.0, 0, Y), (-12.6, 2.5, 2.5, 0, Y), (-11.2, 2.2, 2.2, 0, Y)],
         [BRASS, BRASS, '516894'], 8)

    def sheath():
        s = Sheath([(S, T)], '78412b', BRASS, BRASS)
        for z in (18, 23, 28, 33):
            x = s.cx(z)
            s.mark([(x-1.6, z), (x, z+1.4), (x, z+2.2), (x-1.6, z+.8)], '516894')
            s.mark([(x+1.6, z), (x+1.6, z+.8), (x, z+2.2), (x, z+1.4)], '516894')
    return sheath


@design(111)
def kris():
    def c(z):
        return 1.2*math.sin(math.tau*(z-14)/10)*min(1, max(0, (z-11)/4))

    def hw(z):
        return 3.0-1.6*(z-11)/32
    zs = [11+1.5*k for k in range(22)]
    S, T = bent(zs, c, hw), (0.8, 46)
    blade(S, T, '6f7a86', 'b4c0c8', t=1.0, paint=lambda i, z: {'f': '7d8894'} if i % 4 < 2 else None)
    slab([(-3.2, 9.2), (3.2, 9.2), (3.0, 11.4), (-3.2, 11.4)], 1.5, '5a5560')
    slab([(-3.0, 9.2), (-6.8, 9.6), (-7.4, 12.4), (-3.0, 11.4)], 1.3, '5a5560')
    rings, palette = [], []
    for k in range(9):
        z = -11.5+21*k/8
        x = 1.6*((8-k)/8)**2
        r = 1.9 if k % 2 else 2.05
        rings.append((z, r, r, x, Y))
        if k:
            palette.append('9c3943' if k % 2 else '482c28')
    loft(rings, ['482c28']+palette, 8)
    loft([(-15.5, 1.0, 1.0, 3.0, Y), (-13.8, 2.0, 2.0, 2.4, Y), (-11.0, 1.8, 1.8, 1.6, Y)],
         ['482c28', '9c3943', '482c28'], 8)

    def sheath():
        s = Sheath([(S, T)], '482c28', chape='bc7542', smooth=4, pad=1.0)
        slab([(-7.5, 11.8), (5.2, 11.8), (6.4, 15.6), (-8.4, 16.2)], s.d+.4, 'bc7542')
        for z in (21, 25, 29, 33, 37):
            x = s.cx(z)
            s.mark([(x, z-1.4), (x+.9, z), (x, z+1.4), (x-.9, z)], '9c3943')
    return sheath


@design(112)
def foxtail():
    S, T = [(11, -2.0, 2.2), (24, -2.4, 2.0), (34, -1.9, 2.3), (40, -0.8, 2.7)], (2.8, 45.5)
    blade(S, T, '9aa7b2', 'd2dce2', 'spine_r', t=1.2)
    chain([(-5, Y, 8.4), (-3.6, Y, 10), (3.6, Y, 10), (5, Y, 8.4)], [.7, 1.0, 1.0, .7], COPPER)
    wrap(-11.5, 9.2, 2.0, ['d9682b', '241e2a'], 9)
    box(0, Y, -13.3, 4.0, 3.0, 3.4, 'd9682b')
    box(0, Y-1.3, -14.2, 2.0, .8, 1.8, 'f2e6d6')
    for s in (-1, 1):
        slab([(1.0*s, -14.6), (2.0*s, -14.6), (2.8*s, -17.4)], .9, 'd9682b', '241e2a')
    rod((0, Y-1.6, -14.2), (0, Y-2.1, -14.2), .45, .35, '241e2a', 4)

    def sheath():
        s = Sheath([(S, T)], '241e2a', 'd9682b', 'd9682b')
        xl, xr, d = s.at(13)
        x = xr+.5
        loft([(12.6, .7, .7, x, Y), (15, 1.4, 1.2, x+.4, Y), (22, 1.6, 1.3, x+.6, Y),
              (27, 1.2, 1.0, x+.5, Y), (29.5, .7, .6, x+.3, Y), (31.5, .2, .2, x+.1, Y)],
             ['d9682b', 'd9682b', 'd9682b', 'f2e6d6', 'f2e6d6', 'f2e6d6'], 6)
    return sheath


@design(113)
def ravenquill():
    def c(z):
        return -3.2*((z-11)/34)**2

    def hw(z):
        return 2.0-1.0*(z-11)/29
    S = bent([11, 17, 23, 29, 35, 40], c, hw)
    T = (c(45), 45)
    blade(S, T, '4f5d73', 'aebdd0', 'flat', t=1.0)
    for s in (-1, 1):
        slab([(.5*s, 9.0), (.5*s, 11.2), (7.8*s, 10.2), (8.8*s, 8.6)], .45, '241e2a', '5d4a7a')
        slab([(.5*s, 8.2), (.5*s, 10.2), (6.2*s, 6.8), (6.4*s, 5.4)], .55, '5d4a7a', '241e2a')
    wrap(-11.5, 9.2, 1.9, ['241e2a', '5d4a7a'], 8)
    box(0, Y, 10.2, 1.8, 1.6, 2.6, '241e2a')
    chain([(0, Y, -11), (0, Y, -14.5), (1.6, Y, -16.8), (3.4, Y, -17.2)], [2.0, 1.8, 1.0, .15], '241e2a', 6)

    def sheath():
        s = Sheath([(S, T)], '241e2a', chape=IRON, d=2.0)
        for z in range(16, 38, 4):
            x = s.cx(z)
            s.mark([(x, z), (x+1.1, z-1.1), (x+1.1, z-.4), (x, z+.7)], '5d4a7a')
            s.mark([(x, z), (x, z+.7), (x-1.1, z-.4), (x-1.1, z-1.1)], '5d4a7a')
    return sheath


@design(114)
def briar():
    S, T = [(11, -2.1, 2.1), (18, -3.0, 3.0), (32, -2.6, 2.6), (38, -1.6, 1.6)], (0, 45)
    blade(S, T, 'a9b5bf', 'dde6ea', t=1.2)
    for s in (-1, 1):
        slab([(2.0*s, 13.2), (2.4*s, 16.8), (4.2*s, 12.6)], .45, 'a9b5bf', 'dde6ea')
    pts = [(-7, Y, 11.2), (-3.5, Y, 9.8), (0, Y, 10.2), (3.5, Y, 9.6), (7, Y, 10.8)]
    chain(pts, [.7, 1.0, 1.2, 1.0, .7], '482c28')
    for x, z, dx, dz in [(-5.5, 10.6, -.6, 1.8), (-2, 10.0, .4, -1.9), (2, 9.9, -.3, 2.0), (5.4, 10.1, .5, -1.9)]:
        rod((x, Y, z), (x+dx, Y, z+dz), .45, .05, '482c28', 4)
    wrap(-11.5, 9.2, 1.9, ['b8323c', '482c28'], 8)
    loft([(-12.6, 1.8, 1.8, 0, Y), (-11, 1.6, 1.6, 0, Y)], [FERN, FERN], 5)
    bud(-12, -16.6, 2.4, ['b8323c', 'd2434d', 'b8323c'], 6)

    def sheath():
        s = Sheath([(S, T)], '5a3a2e', FERN, '482c28', pad=1.0)
        x = s.cx(25)
        s.mark([(x-1.2, 25), (x, 23.6), (x+1.2, 25), (x, 26.4)], '536949')
        s.mark([(x-.7, 25), (x, 24.2), (x+.7, 25), (x, 25.8)], 'b8323c')
        for z in (18, 32):
            x = s.cx(z)
            s.mark([(x-.6, z), (x, z-.9), (x+.6, z), (x, z+.9)], 'b8323c')
    return sheath


@design(115)
def tidecutter():
    S, T = [(11, -2.5, 2.2), (37, -2.7, 2.2)], (1.7, 46)
    blade(S, T, 'a2afba', 'dbe5ea', 'spine_r', t=1.3)
    rod((-4.6, Y, 10), (4.6, Y, 10), 1.0, 1.0, BRASS)
    for s in (-1, 1):
        pts = [(4.6*s+1.3*s*math.sin(a), Y, 11.3-1.3*math.cos(a)) for a in [k*math.pi/3 for k in range(6)]]
        chain(pts, [1.0, .9, .8, .7, .55, .4], BRASS)
        slab([(0, -11.2), (0, -14), (3.8*s, -17.2), (1.6*s, -13.0)], .5, '4fb3b0', '384b72')
    wrap(-11.5, 9.2, 2.0, ['4fb3b0', '384b72'], 9)

    def sheath():
        s = Sheath([(S, T)], '384b72', '4fb3b0', BRASS)
        for z in (18, 24, 30, 36):
            x = s.cx(z)
            s.mark([(x-1.6, z), (x-.8, z+.9), (x-.8, z+1.5), (x-1.6, z+.6)], '4fb3b0')
            s.mark([(x-.8, z+.9), (x, z), (x, z+.6), (x-.8, z+1.5)], '4fb3b0')
            s.mark([(x, z), (x+.8, z+.9), (x+.8, z+1.5), (x, z+.6)], '4fb3b0')
            s.mark([(x+.8, z+.9), (x+1.6, z), (x+1.6, z+.6), (x+.8, z+1.5)], '4fb3b0')
    return sheath


@design(116)
def crescent():
    def c(z):
        return -.0035*(z-11)**2

    def hw(z):
        return 2.6-1.4*(z-11)/29
    S = bent([11, 16, 21, 26, 31, 36, 40], c, hw)
    T = (c(45), 45)
    blade(S, T, 'b8c5cd', 'eef4f7', t=1.1)
    pts = arc(0, 15.5, 5.6, 200, 340, 8)
    chain(pts, [.25, .6, .9, 1.1, 1.2, 1.1, .9, .6, .25], SILVER)
    pts = arc(0, -17.4, 5.6, 20, 160, 8)
    chain(pts, [.25, .6, .9, 1.1, 1.2, 1.1, .9, .6, .25], SILVER)
    wrap(-11.5, 9.6, 1.9, ['202742', SILVER], 11, ratio=.35)

    def sheath():
        s = Sheath([(S, T)], '202742', SILVER, SILVER)
        for k, z in enumerate((18, 23, 28, 33)):
            x = s.cx(z)
            ring = [(x+.9*math.cos(a*math.tau/6), z+.9*math.sin(a*math.tau/6)) for a in range(6)]
            s.mark(ring, SILVER)
            if k % 2:
                s.mark([(x+.3+.6*math.cos(a*math.tau/6), z+.6*math.sin(a*math.tau/6)) for a in range(6)],
                       '202742', .02)
    return sheath


# ---------------------------------------------------------------- Epic


@design(117)
def sunfang():
    def c(z):
        return 6.5*((z-11)/35)**2

    def hw(z):
        return 3.4*(1-.7*(z-11)/35)
    S = bent([11, 15, 19, 23, 27, 31, 35, 39, 42], c, hw)
    T = (c(46), 46)
    blade(S, T, 'c9d3da', 'f4f8fa', t=1.4)
    slab([(-4, 8.6), (4, 8.6), (7.2, 11.8), (-7.2, 11.8)], 1.6, GILT, 'e09a32')
    stones(0, 10.3, 1.2, 1.6, RUBY, 'ff7a8a')
    for s in (-1, 1):
        ball(7.6*s, 12.2, 1.0, GILT)
        stones(4.6*s, 10.6, .6, 1.6, RUBY, 'ff7a8a')
    wrap(-11.5, 8.8, 2.0, ['9c3943', GILT], 13, ratio=.3)
    loft([(-15, .6, .6, 0, Y), (-14.4, 3.2, 3.2, 0, Y), (-13, 3.3, 3.3, 0, Y), (-12, 1.8, 1.8, 0, Y),
          (-11, 1.6, 1.6, 0, Y)], [GILT, 'e09a32', GILT, GILT], 8)
    gem(0, -15.6, 1.0, 1.0, 1.3, RUBY, 'ff7a8a')

    def sheath():
        s = Sheath([(S, T)], '9c3943', GILT, GILT, chape_len=8, d=2.6)
        s.jewel(15.8, RUBY, 'ff7a8a')
        for z in (21, 29):
            x = s.cx(z)
            s.mark([(x, z-1.8), (x+1.2, z), (x, z+1.8), (x-1.2, z)], GILT)
            s.mark([(x, z-.8), (x+.5, z), (x, z+.8), (x-.5, z)], RUBY, .02)
    return sheath


@design(118)
def sawback():
    S = [(11, -3.2, 2.6)]
    xl = -3.2
    for k in range(6):
        z = 15+3*k
        xl = -3.2+.2*k/5
        S += [(z, xl, 2.6), (z+.1, xl, 4.0), (z+2.8, xl, 2.7)]
    S += [(34, -3.0, 2.4), (39, -2.2, 1.6)]
    T = (-0.3, 46)
    blade(S, T, 'c3cfd8', 'f0f6f8', 'spine_r', t=1.3, spine='9aa6b4')
    chain([(-7, Y, 12.6), (-6.5, Y, 10.2), (0, Y, 10), (6.5, Y, 10.2), (7, Y, 12.6)], [.8, 1.0, 1.1, 1.0, .8], SILVER)
    for s in (-1, 1):
        ball(7*s, 13.2, 1.0, SILVER, '9aa6b4')
    slab([(0, 8.2), (2.2, 10.3), (0, 12.6), (-2.2, 10.3)], 1.4, SILVER, '9aa6b4')
    stones(0, 10.3, 1.2, 1.4, SAPPHIRE, '8fb0ff')
    wrap(-11.5, 8.8, 2.0, [BLACK, SILVER], 13, ratio=.3)
    loft([(-16, .5, .5, 0, Y), (-15, 2.6, 2.6, 0, Y), (-13, 2.6, 2.6, 0, Y), (-11.4, 1.6, 1.6, 0, Y)],
         [SILVER, '9aa6b4', SILVER], 6)
    stones(0, -14, 1.0, 2.4, SAPPHIRE, '8fb0ff')

    def sheath():
        s = Sheath([(S, T)], BLACK, SILVER, SILVER, smooth=5, chape_len=7)
        s.jewel(15.8, SAPPHIRE, '8fb0ff')
        for z in (22, 30):
            s.sleeve(z, z+.8, SILVER)
    return sheath


@design(119)
def forked():
    BASE = [(11, -3.0, 3.0), (28, -3.2, 3.2), (31, -3.3, 3.3)]
    L, LT = [(29, -3.3, -0.1), (36, -3.0, -0.6)], (-2.6, 45)
    R, RT = [(29, 0.1, 3.3), (36, 0.6, 3.0)], (2.4, 47)
    for st, tip in ((BASE, None), (L, LT), (R, RT)):
        blade(st, tip, '434a57', 'd9e2e8', t=1.2)
    for s in (-1, 1):
        chain([(0, Y, 10), (3*s, Y, 9.2), (5.5*s, Y, 10.6), (7*s, Y, 12.8)], [1.2, 1.0, .9, 1.0], GILT)
        ball(7.2*s, 13.4, 1.2, GILT, 'e09a32')
        gem(7.2*s, 13.6, .45, 1.5, .45, EMERALD)
    wrap(-11.5, 9.4, 2.0, [JADE, PINE], 10)
    loft([(-14, 1.4, 1.4, 0, Y), (-13, 2.6, 2.6, 0, Y), (-11.2, 2.0, 2.0, 0, Y)], [GILT, GILT], 8)
    gem(0, -15.6, 2.2, 2.2, 2.6, EMERALD, '7dffbf', n=6)

    def sheath():
        s = Sheath([(BASE, None), (L, LT), (R, RT)], PINE, GILT, GILT, smooth=5)
        s.jewel(15.8, EMERALD, '7dffbf')
        for z in (20, 25, 30, 35):
            x = s.cx(z)
            for dx in (-1, 1):
                s.mark([(x+dx-.6, z), (x+dx, z-.7), (x+dx+.6, z), (x+dx, z+.7)], GILT)
    return sheath


@design(120)
def hookblade():
    S, T = [(11, -1.8, 2.4), (34, -1.6, 2.6), (40, -1.2, 1.6)], (0.2, 46.5)
    blade(S, T, 'b9c4cc', 'eef3f6', 'spine', t=1.2)
    slab([(-0.8, 34.6), (-0.9, 40.4), (-3.6, 38.4), (-4.9, 33.0)], .5, 'b9c4cc', 'eef3f6')
    rod((-6, Y, 10), (6.5, Y, 10), 1.2, 1.2, GILT)
    ball(6.8, 10, 1.3, GILT, 'e09a32')
    chain(arc(-3.6, 7.4, 2.6, 0, 360, 10), [.6]*11, GILT)
    stones(0, 10, 1.0, 1.1, AMETHYST, 'd7a6ff')
    wrap(-11.5, 8.8, 2.0, ['5b2c7a', BLACK], 11)
    loft([(-13.8, 1.2, 1.2, 0, Y), (-12.6, 2.4, 2.4, 0, Y), (-11, 1.9, 1.9, 0, Y)], [GILT, GILT], 6)
    gem(0, -15.6, 2.0, 2.0, 2.8, AMETHYST, 'd7a6ff', n=6)
    for s in (-1, 1):
        rod((1.6*s, Y, -12.8), (2.0*s, Y, -15.6), .45, .25, GILT, 4)

    def sheath():
        s = Sheath([(S, T)], '2a1f33', GILT, GILT, extra=[(33, 40.4, -4.9, 2.6)], smooth=5)
        s.jewel(15.8, AMETHYST, 'd7a6ff')
        s.sleeve(24, 25, GILT)
    return sheath


@design(121)
def triprong():
    C, CT = [(11, -2.2, 2.2), (36, -1.6, 1.6)], (0, 47)
    L, LT = [(11, -3.6, -1.2), (16, -5.0, -3.0), (22, -6.0, -4.6)], (-6.6, 31)
    R, RT = [(11, 1.2, 3.6), (16, 3.0, 5.0), (22, 4.6, 6.0)], (6.6, 31)
    for st, tip in ((C, CT), (L, LT), (R, RT)):
        blade(st, tip, 'c3cdd5', 'f3f7f9', t=1.1)
    slab([(-7.4, 8.8), (7.4, 8.8), (6.8, 11.4), (-6.8, 11.4)], 1.5, GILT, 'e09a32')
    stones(0, 10.1, 1.1, 1.5, TOPAZ, 'ffe08a')
    for s in (-1, 1):
        stones(5.2*s, 10.1, .6, 1.5, TOPAZ, 'ffe08a')
    wrap(-11.5, 9, 2.0, ['ffe4b2', GILT], 9, ratio=.3)
    for x, z in ((0, -14.6), (-1.8, -13.0), (1.8, -13.0)):
        ball(x, z, 1.6, GILT, 'e09a32')
    stones(0, -13.6, .8, 1.5, TOPAZ, 'ffe08a')

    def sheath():
        s = Sheath([(C, CT), (L, LT), (R, RT)], '2b3f7a', GILT, GILT)
        s.jewel(15.8, TOPAZ, 'ffe08a')
        for z in (22, 29, 36):
            x = s.cx(z)
            s.mark([(x-.8, z), (x, z-.8), (x+.8, z), (x, z+.8)], GILT)
    return sheath


@design(122)
def swordbreaker():
    S, T = [(11, -2.6, 2.0), (36, -2.6, 1.6), (40, -2.0, 1.0)], (-0.4, 46)
    blade(S, T, '3c4250', SILVER, 'spine_r', t=1.2, spine='4a5262')
    for z in (14, 18.5, 23, 27.5, 32):
        slab([(1.2, z), (1.2, z+2.6), (4.6, z+3.0), (4.6, z+.8)], .55, '3c4250', SILVER)
    chain([(-6.5, Y, 6.8), (-4.8, Y, 9.6), (0, Y, 10), (4.8, Y, 9.6), (6.5, Y, 6.8)], [.6, 1.0, 1.2, 1.0, .6], SILVER)
    for s in (-1, 1):
        ball(6.6*s, 6.4, .9, GILT)
    stones(0, 10, 1.0, 1.1, GARNET, 'e0505f')
    wrap(-11.5, 9.0, 2.0, [BLACK, '6e1522'], 11)
    loft([(-17, .3, .3, 0, Y), (-14.5, 2.6, 2.6, 0, Y), (-12, 1.4, 1.4, 0, Y), (-11, 1.5, 1.5, 0, Y)],
         [SILVER, '9aa6b4', SILVER], 4)
    stones(0, -14.5, .8, 2.3, GARNET, 'e0505f')

    def sheath():
        s = Sheath([(S, T)], BLACK, SILVER, SILVER, extra=[(14, 35, -2.6, 4.6)], smooth=4)
        s.jewel(15.8, GARNET, 'e0505f')
        s.sleeve(25, 26, GILT)
    return sheath


@design(123)
def wyrmtooth():
    S, T = [(11, -4.3, 4.3), (15, -3.1, 3.1), (22, -2.0, 2.0), (31, -1.2, 1.2), (38, -.7, .7)], (0, 47)
    blade(S, T, 'f0e6cc', 'fffaf0', t=1.6, bev=1.4)
    for s in (-1, 1):
        chain([(0, Y, 10), (4.5*s, Y, 9.6), (6.5*s, Y, 11), (5.8*s, Y, 12.8), (4.6*s, Y, 12.2)],
              [1.2, 1.0, .9, .8, .6], GILT)
    wrap(-11.5, 9.2, 2.0, ['154453', GILT], 11, ratio=.35)
    loft([(-13.8, 1.4, 1.4, 0, Y), (-12.8, 2.5, 2.5, 0, Y), (-11.2, 2.0, 2.0, 0, Y)], [GILT, GILT], 8)
    gem(0, -16.2, 2.4, 2.1, 3.0, AQUA, 'c8fff6', n=6)

    def sheath():
        s = Sheath([(S, T)], '154453', GILT, GILT, d=2.5)
        s.jewel(15.8, AQUA, 'c8fff6')
        for z in (22, 28, 34):
            x = s.cx(z)
            s.mark([(x-.9, z+.9), (x+.9, z+.9), (x, z-.9)], GILT)
    return sheath


@design(124)
def eared():
    S, T = [(11, -1.9, 1.9), (38, -1.4, 1.4)], (0, 47)
    blade(S, T, 'b8c3cb', 'e6edf1', 'flat', t=1.3)
    loft([(9.2, 2.4, 2.0, 0, Y), (10.4, 2.6, 2.2, 0, Y), (11.2, 2.2, 1.9, 0, Y)], [BLACK, SILVER], 8)
    wrap(-11.5, 9.2, 1.8, [BLACK, SILVER], 11, ratio=.25)
    loft([(-14.8, 1.3, 1.3, 0, Y), (-11.2, 1.7, 1.7, 0, Y)], [SILVER, SILVER], 8)
    for s in (-1, 1):
        a = math.radians(35)
        disc((2.3*s, Y, -15.8), (math.sin(a)*s, math.cos(a), 0), 3.6, .5, SILVER, 10)
        disc((2.3*s, Y, -15.8), (math.sin(a)*s, math.cos(a), 0), 2.4, .7, BLACK, 10)
        ball(2.3*s, -15.8, 1.1, PEARL, 'd9d2c4')

    def sheath():
        s = Sheath([(S, T)], BLACK, SILVER, SILVER, d=2.0, pad=.8)
        ball(s.cx(14.4), 14.4, 1.0, PEARL, 'd9d2c4', y=Y-s.d-.2)
        ball(s.cx(14.4), 14.4, 1.0, PEARL, 'd9d2c4', y=Y+s.d+.2)
        for z in (24, 34):
            s.sleeve(z, z+.6, SILVER)
    return sheath


# ---------------------------------------------------------------- Legendary


@design(125)
def nightveil():
    VOID, GLOW, PALE = '231a35', 'b07cff', 'e6d4ff'
    low = [(11, -2.8, 2.8), (15.4, -3.2, 3.2)]
    up, upt = [(36, -2.4, 2.4)], (0, 48.5)
    left = [(14.6, -3.2, -1.4), (26, -3.9, -2.0), (36.4, -2.4, -0.3)]
    right = [(14.6, 1.4, 3.2), (26, 2.0, 3.9), (36.4, 0.3, 2.4)]
    blade(low, None, VOID, GLOW, t=1.2, taper=0)
    box(0, Y, 10.2, 1.8, 1.8, 2.6, '2b2238')
    blade(up, upt, VOID, GLOW, t=1.0)
    blade(left, None, VOID, GLOW, t=1.0, taper=.2)
    blade(right, None, VOID, GLOW, t=1.0, taper=.2)
    gem(0, 26, 2.2, .9, 5.0, GLOW, PALE)
    for s in (-1, 1):
        slab([(.5*s, 9), (.5*s, 11.5), (7.5*s, 14.5), (8.5*s, 13.0), (5*s, 9.2)], .7, '2b2238', GLOW)
        for x, z in ((2.4, 10.6), (4.2, 11.4), (6.0, 12.4)):
            slab([(x*s, z-.5), (x*s+.4, z), (x*s, z+.5), (x*s-.4, z)], .8, GLOW)
    wrap(-11.5, 9.2, 1.9, [VOID, GLOW], 13, ratio=.25)
    loft([(-13.4, 1.4, 1.4, 0, Y), (-12.2, 2.4, 2.4, 0, Y), (-11, 1.8, 1.8, 0, Y)], ['2b2238', '2b2238'], 6)
    for s in (-1, 1):
        rod((1.8*s, Y, -12.6), (2.2*s, Y, -16.6), .5, .2, '2b2238', 4)
    gem(0, -16.4, 1.8, 1.8, 3.6, GLOW, PALE, n=6)

    def sheath():
        s = Sheath([(low, None), (up, upt), (left, None), (right, None)], '1a1426', '2b2238', '2b2238',
                   smooth=6, chape_len=6)
        s.jewel(15.8, GLOW, PALE)
        for z in (20, 24, 28, 32, 36):
            x = s.cx(z)
            side = 1 if z % 8 else -1
            s.mark([(x-.2, z-1.2), (x+.2, z-1.2), (x+.2, z+1.2), (x-.2, z+1.2)], GLOW)
            s.mark([(x, z+.1), (x+1.0*side, z+.9), (x+1.0*side, z+1.4), (x, z+.6)], GLOW)
            s.mark([(x, z-.9), (x-.8*side, z-.3), (x-.8*side, z+.2), (x, z-.4)], GLOW)
    return sheath


@design(126)
def frostspine():
    ICE, WHITE, CYAN, DEEP = '8fdcf0', 'eafdff', '3ff0ff', '1d3d78'
    S, T = [(11, -2.6, 2.6), (20, -3.0, 3.0), (33, -2.0, 2.0)], (0, 48)
    blade(S, T, ICE, WHITE, t=1.5, bev=1.4, paint=lambda i, z: {'e': CYAN} if i == 1 else None)
    for s in (-1, 1):
        slab([(2.0*s, 12), (2.7*s, 16.5), (5.6*s, 21.5)], .5, 'bfefff', CYAN)
        slab([(2.6*s, 18), (2.9*s, 22.5), (4.6*s, 26)], .4, 'bfefff', CYAN)
    rod((-5, Y, 10), (5, Y, 10), 1.1, 1.1, SILVER)
    for s in (-1, 1):
        rod((4.6*s, Y, 10), (8.8*s, Y, 13.8), 1.0, .05, CYAN, 4)
        rod((4.2*s, Y, 9.6), (7.4*s, Y, 7.2), .8, .05, 'bfefff', 4)
    wrap(-11.5, 9.0, 1.9, [DEEP, SILVER], 13, ratio=.3)
    loft([(-13.6, 1.3, 1.3, 0, Y), (-12.4, 2.4, 2.4, 0, Y), (-11, 1.8, 1.8, 0, Y)], [SILVER, SILVER], 6)
    gem(0, -16.6, 1.8, 1.8, 4.0, ICE, WHITE, n=6)

    def sheath():
        s = Sheath([(S, T)], DEEP, SILVER, SILVER, smooth=6, chape_len=6,
                   extra=[(12, 21.5, -5.6, 5.6), (18, 26, -4.6, 4.6)])
        s.jewel(15.8, CYAN, WHITE)
        for z in (21, 27, 33, 39):
            x = s.cx(z)
            s.mark([(x, z-1.4), (x+.5, z), (x, z+1.4), (x-.5, z)], CYAN)
            s.mark([(x-1.2, z), (x, z-.4), (x+1.2, z), (x, z+.4)], CYAN)
    return sheath


@design(127)
def emberwake():
    EMBER, FLARE, CHAR = 'ff6a1a', 'ffc04a', '2b2226'

    def hw(z):
        return 3.0-1.8*(z-11)/32+.55*math.sin(math.tau*(z-11)/7)
    S = bent([11+1.75*k for k in range(18)], lambda z: 0, hw)
    T = (0, 47)
    blade(S, T, CHAR, EMBER, 'fuller', t=1.3, groove=FLARE)
    for s in (-1, 1):
        slab([(0, 9), (0, 11.4), (6*s, 13.8), (7.5*s, 9.6)], .9, 'ffc573', 'e09a32')
        slab([(.5*s, 9.6), (.5*s, 11), (4.5*s, 12.4), (5.5*s, 10)], 1.05, EMBER)
        slab([(3*s, 11), (5*s, 15.8), (5.6*s, 12)], .8, 'ffc573', 'e09a32')
    wrap(-11.5, 8.8, 1.9, [BLACK, EMBER], 11, ratio=.3)
    loft([(-13.6, 1.2, 1.2, 0, Y), (-12.4, 2.4, 2.4, 0, Y), (-11, 1.8, 1.8, 0, Y)], ['ffc573', 'ffc573'], 6)
    gem(0, -15.6, 2.0, 2.0, 2.6, EMBER, FLARE, n=6)
    for s in (-1, 1):
        rod((1.6*s, Y, -12.6), (2.2*s, Y, -15.8), .45, .25, 'ffc573', 4)

    def sheath():
        s = Sheath([(S, T)], '3a1418', 'ffc573', 'ffc573', smooth=5, chape_len=6)
        s.jewel(15.8, EMBER, FLARE)
        for k, z in enumerate((19, 26, 33)):
            x = s.cx(z)
            for dx, h in ((-1.1, 2.4), (0, 3.6), (1.1, 2.4)):
                s.mark([(x+dx-.55, z), (x+dx+.55, z), (x+dx, z+h)], EMBER)
                s.mark([(x+dx-.25, z), (x+dx+.25, z), (x+dx, z+h*.6)], FLARE, .02)
    return sheath


@design(128)
def dawnspire():
    SUN, WHITE, PALE = 'ffcf5a', 'dfe7ec', 'f3ecdf'
    S, T = [(11, -2.4, 2.4), (36, -2.0, 2.0)], (0, 48)
    blade(S, T, WHITE, SUN, 'fuller', t=1.2, groove='ffbd50',
          paint=lambda i, z: {'g': WHITE} if z > 37 else None)
    disc((0, Y, 10), (0, 1, 0), 3.4, 1.0, SUN, 12)
    for k in range(16):
        a = math.tau*k/16
        if abs(math.sin(a)) > .95:
            continue
        long = k % 2 == 0
        r0, r1 = 3.0, (8.8 if long else 6.0)
        rod((r0*math.cos(a), Y, 10+r0*math.sin(a)), (r1*math.cos(a), Y, 10+r1*math.sin(a)),
            .7 if long else .5, .05, SUN if long else 'fff4d0', 4)
    stones(0, 10, 1.3, 1.0, 'fff4d0', 'ffffff')
    wrap(-11.5, 8.0, 1.9, [PALE, SUN], 13, ratio=.3)
    disc((0, Y, -14.4), (0, 1, 0), 2.6, .8, SUN, 10)
    for k in range(8):
        a = math.tau*k/8
        if math.sin(a) > .9:
            continue
        rod((2.3*math.cos(a), Y, -14.4+2.3*math.sin(a)), (4.0*math.cos(a), Y, -14.4+4.0*math.sin(a)), .5, .05, SUN, 4)
    stones(0, -14.4, 1.0, .8, 'fff4d0', 'ffffff')

    def sheath():
        s = Sheath([(S, T)], PALE, SUN, SUN, chape_len=7)
        for z in (19, 27, 35):
            x = s.cx(z)
            s.mark([(x+1.2*math.cos(a*math.tau/8), z+1.2*math.sin(a*math.tau/8)) for a in range(8)], SUN)
            s.mark([(x+.6*math.cos(a*math.tau/6), z+.6*math.sin(a*math.tau/6)) for a in range(6)], 'fff4d0', .02)
    return sheath


@design(129)
def starwhisper():
    NAVY, STAR, CYAN = '1d2650', 'bfe9ff', '5ff0ff'
    zs = [11, 14, 15, 18, 19, 22, 23, 26, 27, 30, 31, 34]
    S = [(z, -(2.8-(z-11)*.04), 2.8-(z-11)*.04) for z in zs]
    T = (0, 47)
    blade(S, T, NAVY, STAR, 'fuller', t=1.2, groove='2b3670',
          paint=lambda i, z: {'g': CYAN} if (z-14) % 4 < 1 and 14 < z < 32 else None)
    slab([(-8, 10), (0, 8.8), (8, 10), (0, 11.2)], .8, SILVER, '9aa6b4')
    slab([(0, 7.0), (1.3, 10), (0, 13.0), (-1.3, 10)], 1.0, SILVER, '9aa6b4')
    stones(0, 10, .9, 1.0, CYAN, 'e8fdff')
    wrap(-11.5, 8.6, 1.9, [NAVY, SILVER], 13, ratio=.3)
    slab([(0, -11.2), (1.2, -15), (0, -19), (-1.2, -15)], .9, SILVER, '9aa6b4')
    slab([(-3.8, -15), (0, -14.2), (3.8, -15), (0, -15.8)], .7, SILVER, '9aa6b4')
    stones(0, -15, .8, .9, CYAN, 'e8fdff')

    def sheath():
        s = Sheath([(S, T)], NAVY, SILVER, SILVER, chape_len=6)
        for x, z in ((-.8, 17), (.9, 19.5), (-.3, 23), (.7, 27), (-.9, 29.5), (.2, 33), (-.4, 37)):
            x += s.cx(z)
            s.mark([(x-.45, z), (x, z-.45), (x+.45, z), (x, z+.45)], CYAN)
        x = s.cx(16)
        s.jewel(15.8, CYAN, 'e8fdff')
    return sheath


@design(130)
def thornheart():
    LEAF, LIME, ROSE, VINE = '1f4a32', '9dff6a', 'ff4f8b', '3b2a1e'

    def hw(z):
        return 2.4-.9*(z-11)/27
    S = [(11, -2.4, 2.4)]
    for z in (14, 18, 22, 26, 30, 34):
        S += [(z, -hw(z), hw(z)), (z+3.3, -hw(z)-1.1, hw(z)+1.1), (z+3.4, -hw(z+3.4), hw(z+3.4))]
    S += [(38.5, -1.3, 1.3)]
    T = (0, 46.5)
    blade(S, T, LEAF, LIME, t=1.2)
    for s in (-1, 1):
        chain([(0, Y, 10), (3*s, Y, 10.8), (5.5*s, Y, 9.6), (7*s, Y, 11.6), (6*s, Y, 13.4)],
              [1.2, 1.0, .9, .7, .4], VINE)
        slab([(2.6*s, 10.6), (4.6*s, 12.8), (3.6*s, 14.0), (2.2*s, 12.0)], .35, LIME, '2f6b3a')
        rod((5.5*s, Y, 9.6), (6.2*s, Y, 7.6), .4, .05, LIME, 4)
    wrap(-11.5, 9.2, 1.9, [VINE, '2f6b3a'], 11)
    loft([(-12.6, 2.0, 2.0, 0, Y), (-11, 1.6, 1.6, 0, Y)], ['2f6b3a', '2f6b3a'], 5)
    gem(0, -15, 2.0, 2.0, 2.4, ROSE, 'ff9cbf', n=5)
    for s in (-1, 1):
        slab([(.6*s, -12.4), (2.6*s, -13.2), (1.4*s, -14.4)], .4, LIME, '2f6b3a')

    def sheath():
        s = Sheath([(S, T)], '173626', VINE, VINE, smooth=5, chape_len=6)
        s.jewel(15.8, ROSE, 'ff9cbf')
        for z in (18, 23, 28, 33, 38):
            x = s.cx(z)
            side = 1 if z % 10 == 8 else -1
            s.mark([(x-.3, z-2.5), (x+.3, z-2.5), (x+.3, z+2.5), (x-.3, z+2.5)], LIME)
            s.mark([(x+.2*side, z), (x+1.4*side, z+.4), (x+.9*side, z+1.2)], LIME)
    return sheath


@design(131)
def stormbolt():
    STORM, BOLT, PALE = '2d3a6b', 'fff26b', 'fffbd0'
    S = [(z, c-h, c+h) for z, c, h in [(11, 0, 2.6), (19, 1.8, 2.4), (20.5, -1.0, 2.3), (28, 1.6, 2.0),
                                      (29.5, -0.8, 1.9), (36, 1.2, 1.6), (37.5, -0.4, 1.5)]]
    T = (0.6, 47)
    blade(S, T, STORM, BOLT, t=1.2)
    for s in (-1, 1):
        chain([(0, Y, 10), (4*s, Y, 10.6), (3*s, Y, 12.4), (7.5*s, Y, 13.4)], [1.2, 1.0, .8, .3], 'ffc573')
        chain([(3.8*s, Y, 10.2), (6.2*s, Y, 8.6), (5.2*s, Y, 8.0), (8.2*s, Y, 6.6)], [.8, .6, .5, .2], BOLT)
    wrap(-11.5, 9.0, 1.9, [STORM, 'ffc573'], 13, ratio=.3)
    loft([(-12.4, 1.6, 1.6, 0, Y), (-11, 1.8, 1.8, 0, Y)], ['ffc573', 'ffc573'], 6)
    ball(0, -15, 2.3, BOLT, PALE)
    chain(arc(0, -15, 2.6, 0, 360, 10), [.4]*11, 'ffc573', 4)

    def sheath():
        s = Sheath([(S, T)], '22284d', 'ffc573', 'ffc573', smooth=5, chape_len=6)
        s.jewel(15.8, BOLT, PALE)
        for z in (19, 30):
            x = s.cx(z)
            s.mark([(x+.2, z+3.5), (x+.9, z+3.5), (x-.1, z+.6), (x-.7, z+.6)], BOLT)
            s.mark([(x-.7, z+.6), (x+.7, z+.6), (x+.1, z-.5), (x-.9, z+1.6)], BOLT)
            s.mark([(x+.1, z-.5), (x+.7, z+.6), (x-.6, z-3.2)], BOLT)
    return sheath


@design(132)
def wyrmwing():
    CRIMSON, FLAME, DEEP, GOLD = 'a3202e', 'ffcf5a', '5a0f18', 'ffc573'
    S, T = [(11, -3.4, 3.4), (20, -3.8, 3.6), (30, -3.0, 2.6), (38, -1.8, 1.2)], (-0.6, 47)
    blade(S, T, CRIMSON, FLAME, 'fuller', t=1.3, groove=DEEP,
          paint=lambda i, z: {'g': CRIMSON} if z > 38 else None)
    for s in (-1, 1):
        slab([(.8*s, 9), (.8*s, 11.2), (8.6*s, 15.6), (7.2*s, 11.2)], .4, '7a1020', GOLD)
        slab([(.8*s, 9), (7.2*s, 11.2), (5.0*s, 8.0)], .4, '7a1020', GOLD)
        chain([(.8*s, Y, 10.6), (8.6*s, Y, 15.6), (7.2*s, Y, 11.2)], [1.0, .45, .4], GOLD, 5)
        rod((4.6*s, Y, 12.7), (5.0*s, Y, 8.0), .45, .35, GOLD, 5)
    wrap(-11.5, 9.0, 2.0, ['7a1020', GOLD], 11, ratio=.4)
    box(0, Y, 10.1, 2.2, 1.6, 2.4, GOLD)
    loft([(-18.5, .4, .6, 0, Y), (-16.5, 1.6, 1.6, 0, Y), (-13.5, 2.4, 2.2, 0, Y), (-11.2, 1.8, 1.8, 0, Y)],
         [GOLD, GOLD, 'e09a32'], 6)
    for s in (-1, 1):
        rod((1.6*s, Y, -13), (3.8*s, Y, -10.8), .6, .05, GOLD, 4)
        gem(1.0*s, -15.2, .45, 2.4, .5, 'ff6a1a', FLAME)

    def sheath():
        s = Sheath([(S, T)], DEEP, GOLD, GOLD, chape_len=7, d=2.4)
        s.jewel(15.8, 'ff6a1a', FLAME)
        for z in (20, 23.5, 27, 30.5, 34):
            x = s.cx(z)
            s.mark([(x-1.1, z+.9), (x, z-.6), (x+1.1, z+.9), (x, z+.2)], GOLD)
    return sheath


# Designs keep their original numbers; meshes shift past the legendary swords at Weapon5-11.
for i in range(101, 133):
    make_sheath = DESIGNS[i]()
    held = part('Weapon'+str(i+7), 89, 30, show=False)
    held.location.y -= 6
    make_sheath()
    part('Scabbard'+str(i+7), show=False)
