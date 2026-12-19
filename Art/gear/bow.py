# Bows Weapon133..Weapon164, exec'd by hero.py with its globals.
# Frame (same as the Yew bow): the bow lies in the Y-Z plane, grip at (0,-6,0), string side +y,
# and every limb passes through the nock points (0,10,+-56) where the game hangs the Bowstring.
# A bow is one tube swept along a Catmull-Rom spline through the limb control points; decorations
# are placed along that path by signed arc length u (u>0 upper limb, u<0 lower limb).

X = Vector((1, 0, 0))
NOCK = (10, 56)


def _cr(a, b, c, d, t):
    return .5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t*t*t)


class Q:
    pass


class Bow:
    def __init__(self, up, low=None, sub=3):
        low = low or up
        ctrl = [(y, -z, wx, wt) for y, z, wx, wt in reversed(low)] + [tuple(c) for c in up[1:]]
        g, n = len(low)-1, len(ctrl)
        P = [Vector((0, c[0], c[1])) for c in ctrl]
        pts = []
        for i in range(n-1):
            a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, n-1)]
            span = i-g if i >= g else g-1-i
            for j in range(sub):
                t = j/sub
                pts.append((_cr(a, b, c, d, t), ctrl[i][2]+(ctrl[i+1][2]-ctrl[i][2])*t,
                            ctrl[i][3]+(ctrl[i+1][3]-ctrl[i][3])*t, span))
        pts.append((P[-1], ctrl[-1][2], ctrl[-1][3], n-2-g))
        self.pts = pts
        cum = [0.0]
        for k in range(1, len(pts)):
            cum.append(cum[-1]+(pts[k][0]-pts[k-1][0]).length)
        zero = cum[g*sub]
        self.us = [c-zero for c in cum]
        self.T = []
        for k in range(len(pts)):
            d = pts[min(k+1, len(pts)-1)][0]-pts[max(k-1, 0)][0]
            self.T.append(d.normalized())
        self.lo, self.top = self.us[0], self.us[-1]
        knots = [self.us[i*sub] for i in range(n)]
        self.nock = knots[[(c[0], c[1]) for c in ctrl].index(NOCK)]
        self.lnock = knots[[(c[0], c[1]) for c in ctrl].index((NOCK[0], -NOCK[1]))]

    def at(self, u):
        us = self.us
        u = min(max(u, us[0]), us[-1])
        k = 0
        lo, hi = 0, len(us)-2
        while lo < hi:
            mid = (lo+hi+1)//2
            if us[mid] <= u:
                lo = mid
            else:
                hi = mid-1
        k = lo
        t = (u-us[k])/max(us[k+1]-us[k], 1e-9)
        a, b = self.pts[k], self.pts[k+1]
        q = Q()
        q.u = u
        q.p = a[0].lerp(b[0], t)
        q.T = self.T[k].lerp(self.T[k+1], t).normalized()
        q.V = Vector((0, q.T.z, -q.T.y))
        q.wx = a[1]+(b[1]-a[1])*t
        q.wt = a[2]+(b[2]-a[2])*t
        q.span = a[3]
        q.s = 1 if u >= 0 else -1
        q.f = abs(u)/(self.top if u >= 0 else -self.lo)
        return q

    def loc(self, u, a=0, b=0):
        """Point at arc length u, moved a along the limb (outwards) and b towards the back."""
        q = self.at(u)
        return q.p + q.T*(a*q.s) - q.V*b


def tube(run, sides=6, rot=0.0, caps=True):
    n = len(run)
    if n < 2:
        return
    P = [r[0] for r in run]
    rings = []
    for i, (p, wx, wt, c) in enumerate(run):
        T = P[min(i+1, n-1)]-P[max(i-1, 0)]
        T = T.normalized() if T.length > 1e-6 else Vector((0, 0, 1))
        U = X - T*X.dot(T)
        if U.length < 1e-3:
            U = Vector((0, 1, 0)) - T*T.y
        U.normalize()
        W = T.cross(U)
        wx, wt = max(wx, .12), max(wt, .12)
        rings.append([p + U*(wx*cos(rot+tau*k/sides)) + W*(wt*sin(rot+tau*k/sides)) for k in range(sides)])
    for i in range(n-1):
        bridge(rings[i], rings[i+1], run[i][3])
    if caps:
        poly(rings[0][::-1], run[0][3])
        poly(rings[-1], run[-2][3])


def sweep(B, f, u0=None, u1=None, step=None, sides=6, rot=0.0, raw=True):
    u0 = B.lo if u0 is None else max(u0, B.lo)
    u1 = B.top if u1 is None else min(u1, B.top)
    if u1-u0 < .1:
        return
    us = [u for u in B.us if u0 < u < u1 and raw] + [u0, u1]
    if step:
        k = max(1, round((u1-u0)/step))
        us += [u0+(u1-u0)*i/k for i in range(1, k)]
    us.sort()
    clean = [us[0]]
    for u in us[1:]:
        if u-clean[-1] > .08:
            clean.append(u)
    if u1-clean[-1] > 1e-6:
        clean[-1] = u1
    run = []
    for u in clean:
        q = B.at(u)
        r = f(q)
        if r is None:
            tube(run, sides, rot)
            run = []
            continue
        off, wx, wt, c = r
        run.append((q.p+(off if off else Vector()), wx, wt, c))
    tube(run, sides, rot)


def pick_col(pal, q):
    if callable(pal):
        return pal(q)
    if isinstance(pal, str):
        return pal
    return pal[min(q.span, len(pal)-1)]


def body(B, pal, sides=6, step=None, rot=0.0):
    sweep(B, lambda q: (None, q.wx, q.wt, pick_col(pal, q)), step=step, sides=sides, rot=rot)


def band(B, u, length, grow, color, sides=6):
    sweep(B, lambda q: (None, q.wx*grow, q.wt*grow, color), u-length/2, u+length/2, sides=sides)


def bands(B, us, length, grow, color, sides=6):
    for u in us:
        for s in (1, -1):
            band(B, u*s, length, grow, color, sides)


def wrap(B, u0, u1, grow, pal, step=None, sides=6):
    """Grip or cord wrap between u0 and u1; a list palette alternates every `step` cm."""
    def f(q):
        if isinstance(pal, str):
            return (None, q.wx*grow, q.wt*grow, pal)
        return (None, q.wx*grow, q.wt*grow, pal[int((q.u-u0)/step+.01) % len(pal)])
    sweep(B, f, u0, u1, step=step, sides=sides)


def tipcap(B, length, grow, color, sides=6):
    sweep(B, lambda q: (None, q.wx*grow, q.wt*grow, color), B.top-length, B.top, sides=sides)
    sweep(B, lambda q: (None, q.wx*grow, q.wt*grow, color), B.lo, B.lo+length, sides=sides)


def lam(B, u0, u1, off, sx, st, color, sides=6, step=None):
    """Laminate strip: a thinner tube pushed towards the back (off>0) or belly (off<0)."""
    for s in (1, -1):
        a, b = (u0, u1) if s > 0 else (-u1, -u0)
        sweep(B, lambda q: (-q.V*(q.wt*off), q.wx*sx, q.wt*st, pick_col(color, q)), a, b, step=step, sides=sides)


def _yz(p):
    return (p[1], p[2]) if len(p) == 3 else (p[0], p[1])


def slab(pts, t, color, rim=None, x=0.0):
    pts = [_yz(p) for p in pts]
    clean = []
    for p in pts:
        if not clean or abs(p[0]-clean[-1][0])+abs(p[1]-clean[-1][1]) > 1e-3:
            clean.append(p)
    if abs(clean[0][0]-clean[-1][0])+abs(clean[0][1]-clean[-1][1]) < 1e-3:
        clean.pop()
    pts = clean
    area = sum(pts[i-1][0]*pts[i][1]-pts[i][0]*pts[i-1][1] for i in range(len(pts)))
    if area < 0:
        pts = pts[::-1]
    F = [Vector((x+t, y, z)) for y, z in pts]
    K = [Vector((x-t, y, z)) for y, z in pts]
    poly(F, color)
    poly(K[::-1], color)
    for i in range(len(pts)):
        j = (i+1) % len(pts)
        poly((F[i], K[i], K[j], F[j]), rim or color)


def mirror(pts):
    return [(y, -z) for y, z in (_yz(p) for p in pts)]


def both(pts, t, color, rim=None, x=0.0):
    slab(pts, t, color, rim, x)
    slab(mirror(pts), t, color, rim, x)


def ribbon(inner, outer, t, color, rim=None, x=0.0):
    """Strip of quads between two matching point rows (for long concave blades)."""
    I, O = [_yz(p) for p in inner], [_yz(p) for p in outer]
    ring = I+O[::-1]
    flip = sum(ring[i-1][0]*ring[i][1]-ring[i][0]*ring[i-1][1] for i in range(len(ring))) < 0
    F = lambda p: Vector((x+t, p[0], p[1]))
    K = lambda p: Vector((x-t, p[0], p[1]))

    def face(quad, c):
        quad = quad[::-1] if flip else quad
        poly([F(p) for p in quad], c)
        poly([K(p) for p in quad[::-1]], c)

    def side(a, b, c):
        a, b = (b, a) if flip else (a, b)
        poly((F(a), K(a), K(b), F(b)), c)
    for i in range(len(I)-1):
        face([I[i], I[i+1], O[i+1], O[i]], color)
        side(I[i], I[i+1], rim or color)
        side(O[i+1], O[i], rim or color)
    side(O[0], I[0], rim or color)
    side(I[-1], O[-1], rim or color)


def gem(c, r, color, shade=None, rx=None, rz=None):
    c = Vector(c)
    rx, rz = rx or r, rz or r
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                a, b, d = c+Vector((sx*rx, 0, 0)), c+Vector((0, sy*r, 0)), c+Vector((0, 0, sz*rz))
                poly((a, b, d) if sx*sy*sz > 0 else (a, d, b), color if sy*sz > 0 else (shade or color))


def ngon(c, R, n, t, color, rim=None, phase=0.0, x=0.0, squash=1.0):
    c = _yz(c)
    slab([(c[0]+R*squash*cos(phase+tau*k/n), c[1]+R*sin(phase+tau*k/n)) for k in range(n)], t, color, rim, x)


def star(c, R, r, t, color, points=4, phase=0.0, x=0.0):
    c = _yz(c)
    pts = []
    for k in range(points*2):
        a = phase+tau*k/(points*2)+tau/4
        rr = R if k % 2 == 0 else r
        pts.append((c[0]+rr*cos(a), c[1]+rr*sin(a)))
    slab(pts, t, color, x=x)


def leaf(base, d, length, width, t, color, x=0.0, shape=(.3, .75)):
    """Leaf/feather/flame blade in the Y-Z plane from base along 2D direction d."""
    by, bz = _yz(base)
    dy, dz = d
    m = math.hypot(dy, dz)
    dy, dz = dy/m, dz/m
    ny, nz = -dz, dy
    a, b = shape
    pts = [(by, bz),
           (by+dy*length*a+ny*width, bz+dz*length*a+nz*width),
           (by+dy*length*b+ny*width*.7, bz+dz*length*b+nz*width*.7),
           (by+dy*length, bz+dz*length),
           (by+dy*length*b-ny*width*.7, bz+dz*length*b-nz*width*.7),
           (by+dy*length*a-ny*width, bz+dz*length*a-nz*width)]
    slab(pts, t, color, x=x)


def spike(a, b, r, color, sides=4):
    rod(a, b, r, .12, color, sides)


def ldir(B, u, along, back):
    """2D (y,z) direction in the limb frame at u: `along` outwards, `back` away from the string."""
    q = B.at(u)
    v = q.T*(along*q.s) - q.V*back
    return (v.y, v.z)


def grip(B, half, grow, color, sides=6):
    wrap(B, -half, half, grow, color, sides=sides)


# ---------------------------------------------------------------- Common: plain self bows

def ash_flatbow():
    B = Bow([(-6, 0, 1.8, 2.1), (-6, 11, 2.0, 1.7), (-5, 21, 2.9, 1.05), (-1.4, 34, 2.7, .95),
             (4.6, 46, 1.9, .82), (10, 56, 1.0, .72), (11.3, 59.3, .6, .5)])
    body(B, ['b8a27c', 'c4af88', 'b8a27c', 'c4af88', 'ab9570', '5b4635'])
    grip(B, 9.5, 1.22, '6b3f2a')
    bands(B, [9.5], 1.0, 1.3, '4c2c20')
    tipcap(B, 2.4, 1.2, '5b4635')


def hunters_longbow():
    B = Bow([(-6, 0, 1.45, 1.7), (-6.4, 10, 1.5, 1.6), (-6, 22, 1.35, 1.4), (-2.2, 36, 1.1, 1.15),
             (4, 47.2, .9, .92), (10, 56, .68, .7), (12.4, 60.8, .42, .42)])
    body(B, '5e4030')
    wrap(B, -6.5, 6.5, 1.3, ['5b6842', '414a30'], step=1.08)
    tipcap(B, 3.4, 1.35, 'cbbd9c')


def horn_bow():
    B = Bow([(-6, 0, 1.9, 2.0), (-7.2, 7, 2.4, 2.5), (-9.4, 16, 2.5, 2.5), (-8.6, 28, 2.1, 2.1),
             (-3, 40.5, 1.6, 1.6), (4.4, 49.5, 1.15, 1.15), (10, 56, .8, .8), (12.6, 58.6, .5, .5)], sub=3)

    def ridge(q):
        if abs(q.u) > (B.top if q.u > 0 else -B.lo)-3:
            return '3a2e26'
        return 'a69a83' if int(abs(q.u)/2.6) % 2 else '8a7d68'
    body(B, ridge, sides=7, step=2.6)
    grip(B, 6, 1.18, '5b3a28', sides=7)
    bands(B, [6], .8, 1.25, '3a2e26', sides=7)


def birch_selfbow():
    B = Bow([(-6, 0, 1.6, 1.8), (-6, 12, 1.8, 1.6), (-4.2, 28, 1.55, 1.4), (1.2, 42, 1.25, 1.1),
             (6.8, 51, 1, .85), (10, 56, .75, .72), (10.6, 59.8, .48, .48)])
    body(B, 'ddd5c4')
    wrap(B, -7, 7, 1.28, ['b39a6c', '93794f'], step=.9)
    for u, ln in [(11, 1.4), (15.5, .9), (21, 1.6), (27.5, 1.0), (34, 1.3), (40.5, .8), (46.5, 1.1)]:
        for s in (1, -1):
            q = B.at(u*s)
            pts = [B.loc(u*s, -ln/2, .15*q.wt), B.loc(u*s, ln/2, .15*q.wt),
                   B.loc(u*s, ln/2*.7, .8*q.wt), B.loc(u*s, -ln/2*.7, .8*q.wt)]
            slab(pts, q.wx*.95, '3b3530')
    tipcap(B, 2.2, 1.2, '3b3530')


def crooked_stave():
    up = [(-6, 0, 1.9, 1.9), (-7, 8, 2, 2), (-5, 15, 1.8, 1.9), (-8.2, 24, 1.8, 1.7), (-4.4, 33, 1.5, 1.5),
          (-1, 40.5, 1.35, 1.3), (5, 47.5, 1.1, 1.0), (10, 56, .8, .8), (8.6, 60.2, .55, .55)]
    low = [(-6, 0, 1.9, 1.9), (-5, 9, 2, 2), (-8, 18, 1.85, 1.8), (-6.4, 27, 1.7, 1.6), (-2.4, 36, 1.45, 1.4),
           (1.2, 43, 1.3, 1.2), (6, 49.5, 1.05, 1.0), (10, 56, .8, .8), (11.4, 60, .55, .55)]
    B = Bow(up, low)
    body(B, ['5d4532', '6e553e', '5d4532', '6e553e', '5d4532', '6e553e', '5d4532', '3e2f24'], sides=7)
    wrap(B, -6, 7.5, 1.22, 'a8916f', sides=7)
    for u in (13, 29, -21, -38):
        q = B.at(u)
        gem(B.loc(u, 0, .55*q.wt), 1.05, '3e2f24', '4f3b2c', rx=q.wx*.9, rz=1.5)


def bone_whipped():
    B = Bow([(-6, 0, 1.6, 1.9), (-5.5, 8, 1.7, 1.75), (-7, 18, 1.6, 1.5), (-4.5, 32, 1.35, 1.3),
             (2, 44, 1.1, 1.05), (10, 56, .8, .75), (11.8, 60.5, .55, .55)])
    body(B, '9a6b45')
    grip(B, 6.5, 1.25, '4a3326')
    for u0 in (8, 20, 33):
        for k in range(3):
            bands(B, [u0+k*.9], .55, 1.22, 'd6c7a5')
    tipcap(B, 5, 1.3, 'ebe0c6')


def herders_bow():
    B = Bow([(-6, 0, 1.8, 2.2), (-6, 6, 1.9, 2.0), (-3.4, 12, 1.7, 1.6), (-4.6, 24, 1.6, 1.4),
             (-1.4, 38, 1.3, 1.2), (4.8, 49, 1.0, .95), (10, 56, .75, .75), (12.4, 59.2, .5, .5)])
    body(B, '87694a')
    lam(B, 9, B.nock-3, .55, 1.04, .55, '9e5236')
    grip(B, 9, 1.22, 'c2a27a')
    for z in (-6.5, -2.2, 2.2, 6.5):
        q = B.at(z)
        c = q.p
        slab([(c.y-1.1, c.z), (c.y, c.z+1.3), (c.y+1.1, c.z), (c.y, c.z-1.3)], q.wx*1.28, '5b4330')
    tipcap(B, 2, 1.2, '5b4330')


def angled_oak():
    B = Bow([(-6, 0, 1.7, 1.9), (-6, 7, 1.8, 1.9), (-11, 15, 1.7, 1.7), (1, 40, 1.3, 1.2),
             (10, 56, .9, .85), (11.5, 60, .55, .55)], sub=1)
    body(B, ['864c38', '754337', '864c38', '754337', '864c38'])
    grip(B, 7, 1.22, '3f2d25')
    bands(B, [7.4, B.at(16.2).u, B.nock-1.5], 1.1, 1.3, '55565f')


# ---------------------------------------------------------------- Rare: recurves, wraps, one accent, a motif

def thornwrap():
    B = Bow([(-6, 0, 1.7, 2.0), (-6, 8, 1.8, 1.9), (-8.5, 18, 1.7, 1.6), (-5, 32, 1.45, 1.3),
             (3, 44, 1.15, 1.05), (10.5, 50.5, .95, .9), (10, 56, .8, .8), (6, 60.8, .6, .55),
             (3.6, 62.6, .4, .4)])
    body(B, '6b5a3a')
    wrap(B, -7, 7, 1.26, ['6f9a4a', '4f7536'], step=1.1)
    bands(B, [16, 28.5, 41], 1.3, 1.22, '6f9a4a')
    bands(B, [B.nock-.6], 1.0, 1.3, '6f9a4a')
    for k, u in enumerate((10.5, 13, 21, 24, 34, 37, 46)):
        for s in (1, -1):
            q = B.at(u*s)
            L = 2.6 if k % 2 == 0 else 1.8
            spike(B.loc(u*s, 0, .5*q.wt), B.loc(u*s, L*.7, q.wt+L), .55, '3a2f22')


def riverrun():
    B = Bow([(-6, 0, 1.7, 2.1), (-6, 9, 1.7, 1.9), (-7.5, 20, 1.55, 1.5), (-3, 34, 1.35, 1.25),
             (4, 46, 1.1, 1.0), (10, 56, .85, .8), (9.4, 60.2, .7, .65), (6.6, 64, .45, .45)])
    body(B, '7a6a5c')
    grip(B, 6.5, 1.24, '3e3530')
    bands(B, [8, 22, 36, B.nock+.2], 1.0, 1.25, '4f8fb8')
    wave = [(-7.5, -11)]
    for k in range(23):
        z = -11+k
        wave.append((-11.1-1.1*sin(z*.75), z))
    wave.append((-7.5, 11))
    slab(wave, .8, '4f8fb8', '3d6f8f')
    for s in (1, -1):
        pts = [B.loc(s*(B.top-5), 0, .2), B.loc(s*(B.top-3.5), 0, 2.4), B.loc(s*(B.top-1.2), 0, 3.0),
               B.loc(s*B.top, 0, 1.6), B.loc(s*(B.top-1.5), 0, 1.4), B.loc(s*(B.top-3), 0, .2)]
        slab(pts, .5, '4f8fb8')


def emberwood():
    B = Bow([(-6, 0, 1.8, 2.0), (-6, 7, 1.9, 1.9), (-9, 16, 1.7, 1.6), (-7, 30, 1.45, 1.3),
             (1, 43, 1.15, 1.05), (9, 49, .95, .9), (12.4, 52.4, .85, .8), (10, 56, .75, .75),
             (6.2, 58.6, .6, .55), (4.6, 62, .4, .4)])
    body(B, '3b2a26', sides=7)
    grip(B, 6.5, 1.22, '5a3a2c', sides=7)
    bands(B, [6.5, 20, 33], .9, 1.24, 'c7652f', sides=7)
    for s in (1, -1):
        u = s*(B.top-2)
        leaf(B.loc(u, 0, .4), ldir(B, u, .2, 1), 4.2, 1.1, .45, 'c7652f')
        leaf(B.loc(u-s*2.2, 0, .4), ldir(B, u-s*2.2, .35, 1), 3.0, .8, .45, 'c7652f')
    for z in (-9, 9):
        leaf((-7.6, z), (-.4, 1 if z > 0 else -1), 4.5, .9, 1.9, 'c7652f')


def owlfeather():
    B = Bow([(-6, 0, 1.6, 1.9), (-7, 10, 1.7, 1.7), (-7, 22, 1.55, 1.5), (-3, 36, 1.3, 1.2),
             (3.5, 47, 1.05, 1.0), (10, 56, .8, .8), (12.8, 61, .5, .5)])
    body(B, 'a88257')
    wrap(B, -6.5, 6.5, 1.25, ['e9e2d0', 'b9b2a0'], step=1.3)
    bands(B, [25, B.nock-1], 1.2, 1.25, 'e9e2d0')
    for s in (1, -1):
        top = B.loc(25*s, 0, 1.4)
        end = Vector((0, top.y-3.2, top.z-s*1.5))
        rod(top, end, .22, .22, 'e9e2d0', 4)
        for k, (dy, dz, L) in enumerate([(-.25, -1, 9), (-.7, -1, 7.5)]):
            d = (dy, dz*s)
            leaf(end, d, L, 1.35, .35, 'e9e2d0', x=.1*k)
            for j in (.35, .6, .82):
                m = math.hypot(*d)
                c = (end.y+d[0]/m*L*j, end.z+d[1]/m*L*j)
                slab([(c[0]-1.1, c[1]-.3*s), (c[0]+1.1, c[1]+.1*s), (c[0]+1.1, c[1]+.6*s), (c[0]-1.1, c[1]+.2*s)],
                     .42, '8c8478', x=.1*k)


def crowbone():
    B = Bow([(-6, 0, 1.7, 2.1), (-6, 8, 1.7, 1.9), (-9, 17, 1.6, 1.6), (-6, 31, 1.4, 1.3),
             (2, 44, 1.1, 1.0), (10, 56, .85, .8), (11, 59, .6, .6)], sub=2)
    body(B, '2c2830')
    grip(B, 6.5, 1.22, '1d1a21')
    for u in (7.2, 9, 10.8):
        bands(B, [u], .7, 1.3, 'ddd2bc')
    bands(B, [30], 1.5, 1.25, 'ddd2bc')
    for s in (1, -1):
        t = B.top
        pts = [B.loc(s*(t-5), 0, -1.0), B.loc(s*(t-5), 0, 1.4), B.loc(s*(t-1.6), 0, 4.6),
               B.loc(s*(t+.4), 0, 1.2), B.loc(s*t, 0, -.8)]
        slab(pts, .6, 'ddd2bc')
        gem(B.loc(s*(t-3.6), 0, .5), .5, '2c2830', rx=.75)


def saltmarsh():
    B = Bow([(-6, 0, 1.8, 2.0), (-6, 8, 1.8, 1.9), (-8, 19, 1.65, 1.55), (-7, 31, 1.45, 1.3),
             (-1, 43, 1.2, 1.05), (6, 51, .95, .85), (10, 56, .8, .75), (10.4, 59, .65, .6),
             (12.4, 62.4, .45, .45)])
    body(B, '8d8a80')
    wrap(B, -7, 7, 1.24, ['2f8b8a', '5d5a52'], step=1.75)
    bands(B, [13, 26, 39], .9, 1.25, '2f8b8a')
    c = Vector((0, -9.2, 0))
    for k, (r, col) in enumerate([(3.6, '2f8b8a'), (2.8, 'd9d2c0'), (2.0, '2f8b8a'), (1.2, 'd9d2c0'), (.5, '2f8b8a')]):
        ngon((c.y+.45*(3.6-r), c.z+.3*(3.6-r)), r, 9, 2.3+.18*k, col)
    for s in (1, -1):
        ngon(B.loc(s*(B.top-1), 0, 0), 1.1, 6, .9, 'd9d2c0')


def wolfsong():
    B = Bow([(-6, 0, 1.8, 2.2), (-5, 6, 1.8, 2.0), (-9, 15, 1.7, 1.8), (-12.6, 26, 1.55, 1.55),
             (-10, 37, 1.35, 1.3), (-1, 46, 1.1, 1.05), (10, 56, .85, .8), (13.3, 61, .6, .55),
             (12.8, 64.2, .4, .4)])
    body(B, '5b5048', sides=7)
    grip(B, 6, 1.22, '3f3530', sides=7)
    for u in (18, 21, 36, 39):
        bands(B, [u], .9, 1.2, '9b3a32', sides=7)
    lam(B, 22, 35, .6, 1.03, .5, '9b3a32', sides=7)
    for s in (1, -1):
        for k, z in enumerate((5, 9)):
            base = B.loc(s*z, 0, 1.2)
            leaf(base, (-1, s*(.25+.2*k)), 5.2-k, 1.0, 1.0, 'd8cdb4', shape=(.2, .55))


def briar():
    B = Bow([(-6, 0, 1.7, 2.0), (-6, 9, 1.75, 1.85), (-8, 20, 1.6, 1.5), (-4, 34, 1.35, 1.2),
             (4.5, 45.5, 1.1, 1.0), (11, 51, .9, .85), (10, 56, .8, .75), (7, 60, .6, .6),
             (6.5, 64, .4, .4)])
    body(B, 'b38b5d')
    grip(B, 6.5, 1.24, '6b4a32')
    lam(B, 8, 30, .62, 1.04, .45, '9c3943')
    bands(B, [8, 30], 1.0, 1.26, '9c3943')
    for k in range(5):
        a = tau*k/5+tau/4
        leaf((-9.6, 11.5), (cos(a), sin(a)), 2.6, 1.1, 1.05, '9c3943')
    gem((0, -9.6, 11.5), .9, 'e8c48c', rx=1.4)
    for s in (1, -1):
        leaf(B.loc(s*B.top, 0, 0), ldir(B, s*B.top, 1, .3), 2.4, .9, .55, '9c3943')


# ---------------------------------------------------------------- Epic: composites, gilt or silver, gems

def sunhorn():
    B = Bow([(-6, 0, 1.8, 2.3), (-6, 8, 1.85, 2.1), (-9, 18, 1.75, 1.75), (-7, 30, 1.5, 1.45),
             (0, 41, 1.3, 1.2), (8, 49, 1.15, 1.1), (10, 56, 1.0, 1.0), (12.4, 61.4, .8, .75),
             (13.2, 65, .5, .5)])
    body(B, 'e8d6b0', sides=6)
    lam(B, 3, B.nock-5, .58, 1.06, .55, 'a8683a', sides=6)
    sweep(B, lambda q: (None, q.wx*1.12, q.wt*1.12, 'ffbd50'), B.nock-6, B.top, sides=6)
    sweep(B, lambda q: (None, q.wx*1.12, q.wt*1.12, 'ffbd50'), B.lo, B.lnock+6, sides=6)
    bands(B, [B.nock-6.4], 1.0, 1.3, 'b97743', sides=6)
    grip(B, 6.5, 1.22, '6e2a24', sides=6)
    riser = [(-7.6, -10), (-10.6, -8), (-11.6, -3), (-12.4, 0), (-11.6, 3), (-10.6, 8), (-7.6, 10)]
    slab(riser, 1.0, 'ffbd50', 'b97743')
    gem((0, -10.2, 0), 1.92, 'e5414f', '8c1f33', rx=2.8, rz=2.53)
    for z in (-6.5, 6.5):
        gem((0, -10.4, z), .7, 'fff0c0', 'ffbd50', rx=1.6)


def steelspring():
    B = Bow([(-6, 0, 1.5, 2.4), (-6, 10, 1.5, 2.2), (-10, 18, 1.6, 1.6), (-7, 32, 1.4, 1.2),
             (1, 45, 1.15, .95), (10, 56, .9, .75), (12, 60, .6, .5)], sub=2)
    body(B, 'a8bec7')
    lam(B, 10, B.nock-2, .6, 1.05, .45, '475366')
    grip(B, 6.5, 1.2, '2a3140')
    riser = [(-8, -15), (-11, -15.5), (-13.6, -11), (-14, 0), (-13.6, 11), (-11, 15.5), (-8, 15)]
    slab(riser, 1.0, 'd5dde2', '8d9aa6')
    slab([(-9.6, -9), (-12, -7.5), (-12.2, 7.5), (-9.6, 9)], 1.4, '2a3140')
    gem((0, -10.9, 0), 1.7, '5a8cff', '2443a8', rx=3.1, rz=2.4)
    for s in (1, -1):
        u = s*(B.top-.5)
        pts = [B.loc(u-s*4, 0, -.4), B.loc(u-s*4, 0, 1.2), B.loc(u, 0, 4.2), B.loc(u+s*.6, 0, .4)]
        slab(pts, .5, 'd5dde2', '8d9aa6')
    bands(B, [16.5], 1.2, 1.25, 'd5dde2')


def stormlaminate():
    B = Bow([(-6, 0, 1.7, 2.3), (-6, 8, 1.75, 2.1), (-10, 20, 1.6, 1.7), (-9, 32, 1.45, 1.35),
             (-2, 44, 1.2, 1.1), (6, 51, 1, .95), (10, 56, .85, .8), (8.4, 61, .6, .6),
             (10.2, 65, .4, .4)], sub=2)
    body(B, '28304f', sides=6)
    lam(B, 6, B.nock-2, .62, 1.05, .42, '4a63a8', sides=6)
    lam(B, 6, B.nock-2, -.62, 1.05, .38, 'c9d3e0', sides=6)
    grip(B, 6.5, 1.2, '1b2036', sides=6)
    tipcap(B, 5, 1.25, 'c9d3e0', sides=6)
    bolt = [(-7.8, 13), (-12.4, 6.5), (-10, 5.5), (-13.8, -2), (-11.2, -1.4), (-14.6, -12.5),
            (-8.8, -1), (-11.2, -1.8), (-7.6, 4.5), (-9.8, 5.2)]
    slab(bolt, 1.15, 'c9d3e0', '8090a8')
    gem((0, -11.2, 1.4), 1.44, 'ffd75a', 'c48a1a', rx=2.6, rz=1.84)
    bands(B, [7.2, 21, B.nock-5], .9, 1.25, 'c9d3e0', sides=6)


def wyrmscale():
    B = Bow([(-6, 0, 1.7, 2.2), (-8, 12, 1.7, 1.9), (-10, 24, 1.6, 1.6), (-6, 36, 1.4, 1.3),
             (2, 47, 1.15, 1.05), (10, 56, .85, .8), (12.6, 61, .55, .55)])
    body(B, '2d5a3e')
    grip(B, 6.5, 1.22, '3b2a20')
    for s in (1, -1):
        u = 8.0
        k = 0
        while u < B.nock-3:
            q = B.at(s*u)
            w = q.wt
            pts = [B.loc(s*u, -1.2, .1), B.loc(s*u, -.3, w+1.0), B.loc(s*u, 1.1, w+.5), B.loc(s*u, 1.1, -.2)]
            slab(pts, q.wx*(.95 if k % 2 else .8), '4f8a5a' if k % 2 else '6fae6a')
            u += 2.3
            k += 1
    for s in (1, -1):
        t = B.top
        claw = [B.loc(s*(t-5.5), 0, -1), B.loc(s*(t-5.5), 0, 1.3), B.loc(s*(t-2.8), 0, 3.6),
                B.loc(s*(t+.8), 0, 4.4), B.loc(s*(t-1.2), 0, 2.0), B.loc(s*t, 0, -.6)]
        slab(claw, .75, 'ffbd50', 'b97743')
    riser = [(-7.6, -9), (-10.4, -7), (-11.2, 0), (-10.4, 7), (-7.6, 9)]
    slab(riser, 1.0, 'ffbd50', 'b97743')
    gem((0, -10.1, 0), 1.8, '46e08f', '1d7a4f', rx=2.7, rz=2.76)


def twin_limb():
    B = Bow([(-6, 0, 1.5, 1.9), (-6, 7, 1.5, 1.8), (-8.4, 18, 1.4, 1.5), (-5.6, 32, 1.2, 1.2),
             (2.4, 45, 1.0, .95), (10, 56, .8, .75), (11.6, 60, .55, .5)])

    def split(sign):
        def f(q):
            a, b = 7.0, B.nock-2.5
            uu = abs(q.u)
            if uu <= a or uu >= b:
                return None
            d = 2.6*sin(math.pi*(uu-a)/(b-a))
            return (q.V*(d*sign), q.wx*.75, q.wt*.55, '3d2a45')
        return f
    solid = lambda q: (None, q.wx, q.wt, '3d2a45')
    sweep(B, solid, -7.5, 7.5)
    sweep(B, solid, B.nock-3, B.top)
    sweep(B, solid, B.lo, B.lnock+3)
    for sign in (1, -1):
        sweep(B, split(sign), sides=5)
    for s in (1, -1):
        for frac in (.35, .65):
            u = 7+(B.nock-9.5)*frac
            q = B.at(s*u)
            d = 2.6*sin(math.pi*frac)
            rod(q.p+q.V*d, q.p-q.V*d, .5, .5, 'd0d6de', 6)
    grip(B, 6.5, 1.25, '201824')
    bands(B, [7.6, B.nock-3], 1.4, 1.35, 'd0d6de')
    tipcap(B, 3, 1.3, 'd0d6de')
    slab([(-7.6, -9), (-11.4, -5), (-11.4, 5), (-7.6, 9)], 1.0, 'd0d6de', '8f96a3')
    gem((0, -10.6, 0), 1.68, 'c08cff', '6a3fb0', rx=2.6, rz=2.99)


def obsidian_edge():
    B = Bow([(-6, 0, 1.6, 2.2), (-6.4, 9, 1.6, 2.0), (-8.6, 22, 1.5, 1.6), (-4, 37, 1.3, 1.25),
             (4, 48, 1.05, .95), (10, 56, .8, .75), (11.2, 59.4, .55, .5)], sub=2)
    body(B, '2c2a36')
    grip(B, 6.5, 1.22, '17151c')
    for s in (1, -1):
        for u0, u1, h in [(9, 21, 4.4), (23, 35, 3.6), (37, 47, 2.6)]:
            q0, q1 = B.at(s*u0), B.at(s*u1)
            outer = [B.loc(s*u0, 0, .3), B.loc(s*u1, 0, .3), B.loc(s*u1, 0, q1.wt+h*.2), B.loc(s*u0, 0, q0.wt+h)]
            slab(outer, .55, 'c8ccd4')
            inner = [B.loc(s*(u0+.6), 0, .3), B.loc(s*(u1-.4), 0, .3), B.loc(s*(u1-.4), 0, q1.wt),
                     B.loc(s*(u0+.6), 0, q0.wt+h-1.3)]
            slab(inner, .8, '1f1d24')
    tipcap(B, 3, 1.3, 'c8ccd4')
    slab([(-7.6, -8), (-11, -5.5), (-12.2, 0), (-11, 5.5), (-7.6, 8)], 1.0, 'c8ccd4', '7d8290')
    gem((0, -10.2, 0), 1.68, 'ff5a3c', 'a01c22', rx=2.65, rz=2.76)


def lacquer_siyah():
    B = Bow([(-6, 0, 1.75, 2.2), (-6, 8, 1.8, 2.0), (-9.6, 17, 1.7, 1.7), (-8.4, 30, 1.5, 1.4),
             (-1, 41, 1.3, 1.2), (6.6, 48.6, 1.15, 1.05), (10, 56, 1.0, .95), (6.4, 62, .85, .8),
             (3.4, 65.6, .55, .5)])
    body(B, '6e1f2a', sides=6)
    lam(B, 4, B.nock-4, -.6, 1.04, .45, 'd6b27a', sides=6)
    sweep(B, lambda q: (None, q.wx*1.1, q.wt*1.1, 'ffbd50'), B.nock-1.5, B.top, sides=6)
    sweep(B, lambda q: (None, q.wx*1.1, q.wt*1.1, 'ffbd50'), B.lo, B.lnock+1.5, sides=6)
    bands(B, [B.nock-3.2, 12, 26], 1.0, 1.25, 'ffbd50', sides=6)
    grip(B, 6.5, 1.2, '2a1418', sides=6)
    slab([(-7.6, -9.5), (-10.6, -6), (-11, -1.5), (-12.8, 0), (-11, 1.5), (-10.6, 6), (-7.6, 9.5)],
         1.0, 'ffbd50', 'b97743')
    gem((0, -10.2, 0), 1.62, '4fe0b4', '1f8a6a', rx=2.7, rz=2.53)


def bonewright():
    B = Bow([(-6, 0, 1.7, 2.2), (-6, 8, 1.8, 2.0), (-9.4, 19, 1.7, 1.7), (-7.6, 31, 1.5, 1.4),
             (-1, 42.5, 1.25, 1.15), (6, 50.4, 1.0, .9), (10, 56, .8, .75), (11, 60.2, .55, .55)])
    body(B, '4a2e2a', sides=7)
    grip(B, 6.5, 1.2, '2e1c1a', sides=7)
    for s in (1, -1):
        u = 8.5
        while u < B.nock-5:
            q = B.at(s*u)
            pts = [B.loc(s*u, .2, -.3), B.loc(s*u, .2, q.wt+.7), B.loc(s*u, 1.2, q.wt+1.3),
                   B.loc(s*u, 2.6, q.wt+.9), B.loc(s*u, 2.8, -.3)]
            slab(pts, q.wx*.85, 'e8dfc9', 'b8ad94')
            u += 3.3
    tipcap(B, 4.5, 1.28, 'd0d6dc', sides=7)
    slab([(-7.6, -10), (-10.4, -7), (-11.8, -2), (-12.2, 0), (-11.8, 2), (-10.4, 7), (-7.6, 10)],
         1.0, 'd0d6dc', '8f96a3')
    gem((0, -10.5, 0), 1.8, 'ffb02e', 'c06a10', rx=2.7, rz=2.76)
    bands(B, [7.6], 1.1, 1.3, 'd0d6dc', sides=7)


# ---------------------------------------------------------------- Legendary: signature silhouettes

def dawnwing():
    B = Bow([(-6, 0, 1.6, 2.1), (-6.4, 8, 1.6, 1.9), (-8.6, 18, 1.5, 1.6), (-6, 32, 1.3, 1.3),
             (1.6, 45, 1.1, 1.0), (10, 56, .8, .75), (12.6, 60.8, .5, .5)], sub=2)
    body(B, 'f3ead2')
    lam(B, 6, B.nock-3, .6, 1.05, .45, 'ffbd50')
    grip(B, 6, 1.22, '3a2a4a')
    for s in (1, -1):
        for k in range(8):
            f = k/7
            u = 7+f*(B.nock-10)
            q = B.at(s*u)
            L = 9.0-2.9*f
            ang = math.radians(56-40*f)
            d = ldir(B, s*u, cos(ang), sin(ang))
            base = B.loc(s*u, 0, q.wt*.3)
            leaf(base, d, L, 1.55-.4*f, .32+.04*(k % 2), 'ffbd50' if k % 2 else 'fff4dc', shape=(.25, .7))
            leaf(base, d, L*.62, .8, .48, 'ffe08a' if k % 2 else 'ffffff', shape=(.3, .7))
    slab([(-7.4, -6), (-10.6, -3), (-11.4, 0), (-10.6, 3), (-7.4, 6)], 1.0, 'ffbd50', 'c48a1a')
    gem((0, -10, 0), 1.8, '7ff6ff', '20b8d8', rx=2.65, rz=2.53)
    for s in (1, -1):
        gem(B.loc(s*(B.top-.4), 0, 0), .9, '7ff6ff', '20b8d8', rz=1.4)


def stag_king():
    B = Bow([(-6, 0, 1.9, 2.3), (-7, 8, 2.0, 2.1), (-9.4, 18, 1.85, 1.85), (-7.4, 31, 1.6, 1.5),
             (-.6, 43, 1.3, 1.2), (6, 50.4, 1.05, .95), (10, 56, .85, .8), (10.6, 60.4, .6, .6),
             (9.4, 64.6, .35, .35)], sub=3)
    body(B, ['e3d3b0', 'd8c49c', 'e3d3b0', 'd8c49c', 'e3d3b0', 'cdb78e', 'e3d3b0', 'cdb78e'], sides=7)
    grip(B, 6.5, 1.22, '4a2a1e', sides=7)
    for s in (1, -1):
        for u, L, ang, r in [(13, 8.4, 54, 1.05), (25.5, 8.2, 38, .95), (38, 6.4, 22, .8)]:
            q = B.at(s*u)
            a = B.loc(s*u, 0, q.wt*.3)
            d = ldir(B, s*u, cos(math.radians(ang)), sin(math.radians(ang)))
            mid = Vector((0, a.y+d[0]*L*.55, a.z+d[1]*L*.55))
            d2 = ldir(B, s*u, 1, .1)
            end = Vector((0, mid.y+d[0]*L*.2+d2[0]*L*.3, mid.z+d[1]*L*.2+d2[1]*L*.3))
            rod(a, mid, r, r*.72, 'e3d3b0', 6)
            rod(mid, end, r*.72, .12, 'f2e8d0', 6)
        q = B.at(s*(B.nock-1))
        a = B.loc(s*(B.nock-1), 0, q.wt*.3)
        d = ldir(B, s*(B.nock-1), .55, 1)
        rod(a, Vector((0, a.y+d[0]*4.2, a.z+d[1]*4.2)), .6, .12, 'f2e8d0', 6)
    bands(B, [7, B.nock-3], 1.1, 1.3, 'ffbd50', sides=7)
    slab([(-8, -9), (-11.2, -6), (-12.2, 0), (-11.2, 6), (-8, 9)], 1.4, 'ffbd50', 'b97743')
    gem((0, -10.6, 0), 1.92, 'ff8a3a', 'c0331c', rx=2.8, rz=2.64)
    for z in (-5.6, 5.6):
        gem((0, -9.6, z), .7, 'ffd27a', 'ff8a3a', rx=1.7)


def crescent_moon():
    B = Bow([(-6, 0, 1.4, 1.6), (-6, 8, 1.4, 1.5), (-5.4, 20, 1.3, 1.35), (-2, 34, 1.1, 1.1),
             (3.8, 46, .9, .9), (10, 56, .7, .7), (12.6, 60.6, .45, .45)], sub=2)
    body(B, '1d2350')
    us = [B.lo+1.5+(B.top-B.lo-3)*k/30 for k in range(31)]
    Ltop, Llo = B.top-1.5, -B.lo-1.5

    def h(u):
        f = u/Ltop if u >= 0 else -u/Llo
        return 7.0*(1-f**1.8)+.4
    inner = [B.loc(u, 0, .2) for u in us]
    outer = [B.loc(u, 0, B.at(u).wt+h(u)) for u in us]
    ribbon(inner, outer, .55, 'b8c6e6', '7d8bb0')
    glow = [B.loc(u, 0, B.at(u).wt+max(h(u)-1.1, h(u)*.5)) for u in us]
    ribbon(glow, outer, .72, '6ff2ff')
    mid = [B.loc(u, 0, B.at(u).wt+h(u)*.5) for u in us[4:-4]]
    lowr = [B.loc(u, 0, B.at(u).wt+h(u)*.22) for u in us[4:-4]]
    ribbon(lowr, mid, .7, '3a4a8c')
    grip(B, 5.5, 1.3, '1d2350')
    for u, R in [(0, 2.4), (20, 1.3), (-20, 1.3), (36, .9), (-36, .9)]:
        q = B.at(u)
        star(B.loc(u, 0, q.wt+h(u)*.6), R, R*.38, .95, 'fff3b0')
    gem((0, -9.8, 0), .9, '6ff2ff', '20b8d8', rx=1.25)
    tipcap(B, 3, 1.4, '6ff2ff')


def verdant_oath():
    B = Bow([(-6, 0, 1.8, 2.2), (-7, 9, 1.8, 2.0), (-9.4, 20, 1.65, 1.7), (-7, 33, 1.45, 1.35),
             (0, 45, 1.2, 1.1), (10, 56, .85, .8), (11, 60, .6, .6)], sub=2)
    body(B, '6b4a2e', sides=6)
    grip(B, 6, 1.22, '3f2a1c', sides=6)
    for phase in (0, math.pi):
        def vine(q, phase=phase):
            if abs(q.u) < 6.5 or abs(q.u) > B.nock+1:
                return None
            a = phase+abs(q.u)*.55
            r = max(q.wx, q.wt)*1.05
            return (X*(r*cos(a))+q.V*(r*sin(a)), .38, .38, '3f9a3a')
        sweep(B, vine, step=2.2, sides=3, raw=False)
    for s in (1, -1):
        for k, u in enumerate((12, 20, 28, 36.5, 45)):
            q = B.at(s*u)
            side = 1 if k % 2 else -1
            base = B.loc(s*u, 0, side*q.wt*.8)
            d = ldir(B, s*u, .55, side)
            leaf(base, d, 4.8-.35*k, 1.4, .3, '5cc24a' if k % 2 else '3f9a3a', x=.2*side)
            if k % 2:
                leaf(base, d, 2.4, .55, .42, '9ff07a', x=.2*side)
    for k in range(6):
        a = tau*k/6
        leaf((-10, 0), (cos(a), sin(a)), 3.4, 1.3, 1.1, 'f6f0ff' if k % 2 else 'ffd0f0')
    gem((0, -10, 0), 1.56, 'd7ff6a', '6ee0c8', rx=2.7, rz=1.49)
    for s in (1, -1):
        gem(B.loc(s*(B.top-.3), 0, 0), .9, 'd7ff6a', '6ee0c8', rz=1.3)


def emberheart():
    B = Bow([(-6, 0, 1.7, 2.2), (-6.4, 8, 1.7, 2.0), (-9, 19, 1.6, 1.65), (-6.6, 32, 1.4, 1.3),
             (1, 44, 1.15, 1.05), (10, 56, .85, .8), (13, 60.6, .55, .55)], sub=2)
    body(B, '2a1c1c', sides=6)
    lam(B, 5, B.nock-2, -.6, 1.04, .42, 'ff7a2f', sides=6)
    grip(B, 6, 1.22, '1a1212', sides=6)
    for s in (1, -1):
        for k in range(6):
            f = k/5
            u = 7+f*(B.nock-9)
            q = B.at(s*u)
            L = 8.2-3.6*f-(1.2 if k % 2 else 0)
            ang = math.radians(55-30*f)
            d = ldir(B, s*u, cos(ang), sin(ang))
            base = B.loc(s*u, 0, q.wt*.2)
            leaf(base, d, L, 1.7-.5*f, .38, 'ff6a28', shape=(.22, .6))
            leaf(base, d, L*.66, 1.0-.3*f, .55, 'ffb53a', shape=(.25, .6))
            leaf(base, d, L*.35, .55, .7, 'fff0a0', shape=(.3, .6))
    slab([(-7.4, -7), (-10.4, -4.4), (-11.2, 0), (-10.4, 4.4), (-7.4, 7)], 1.0, 'ffbd50', 'b97743')
    gem((0, -9.8, 0), 2.04, 'fff0a0', 'ff7a2f', rx=2.9, rz=2.76)
    tipcap(B, 3, 1.3, 'ffbd50', sides=6)


def tidecaller():
    curl = [(-6, 0, 1.7, 2.1), (-6, 9, 1.7, 1.9), (-8.6, 20, 1.6, 1.6), (-6.4, 33, 1.4, 1.3),
            (0.6, 45, 1.15, 1.05), (10, 56, .9, .85), (8.6, 61.2, .8, .75), (4.6, 63, .7, .65),
            (2.2, 60.4, .6, .55), (3.4, 57.4, .5, .45), (5.6, 58.6, .35, .35)]
    B = Bow(curl, sub=3)
    body(B, ['1f6f78', '1f6f78', '2a8a8c', '1f6f78', '2a8a8c', '35b6b0', '35b6b0', '6ff2ff', '6ff2ff', '6ff2ff'],
         sides=6)
    lam(B, 6, B.nock-2, -.6, 1.04, .42, 'bff8f0', sides=6)
    grip(B, 6, 1.22, '173a44', sides=6)
    for s in (1, -1):
        for u0, u1, h in [(8, 20, 4.6), (22, 32, 3.4)]:
            q0, q1 = B.at(s*u0), B.at(s*u1)
            fin = [B.loc(s*u0, 0, .2), B.loc(s*u1, 0, .2), B.loc(s*u1, 0, q1.wt+.4),
                   B.loc(s*(u0+(u1-u0)*.55), 0, q0.wt+h*.8), B.loc(s*u0, 0, q0.wt+h)]
            slab(fin, .45, 'ff7f6a')
            for j in range(1, 4):
                uu = u0+(u1-u0)*j/4
                slab([B.loc(s*uu, -.2, .2), B.loc(s*uu, .2, .2), B.loc(s*(uu-.6), .2, q0.wt+h*(1-.22*j)),
                      B.loc(s*(uu-.6), -.2, q0.wt+h*(1-.22*j))], .55, 'ffb19e')
    ngon((-10.2, 0), 2.2, 10, 1.0, 'ffbd50', 'b97743')
    gem((0, -10.2, 0), 1.92, 'fbf6ff', 'b6c6e6', rx=2.8, rz=1.84)
    bands(B, [7, 34], 1, 1.28, 'ffbd50', sides=6)


def starfall():
    B = Bow([(-6, 0, 1.6, 2.2), (-6, 6, 1.7, 2.1), (-10.8, 14, 1.6, 1.7), (-9.2, 26, 1.5, 1.5),
             (-3.8, 38, 1.3, 1.25), (3.6, 48, 1.05, .95), (10, 56, .85, .75), (11.4, 59, .6, .55)], sub=1)
    body(B, ['1d2350', '2c2f6e', '1d2350', '2c2f6e', '1d2350', '2c2f6e', '1d2350'])
    lam(B, 5, B.nock-1, .6, 1.05, .45, '4a3f9a')
    grip(B, 5.5, 1.24, '121636')
    for s in (1, -1):
        for u, R in [(15, 1.6), (26, 1.1), (35.5, 1.4), (45, .9)]:
            q = B.at(s*u)
            star(B.loc(s*u, 0, q.wt+R*.9), R, R*.36, .6, 'ffd75a')
        tip = B.loc(s*B.top, 0, 0)
        d = ldir(B, s*B.top, 1, .15)
        c = Vector((0, tip.y+d[0]*2.2, tip.z+d[1]*2.2))
        gem(c, .9, '7ff6ff', '2aa8e0', rx=.9, rz=3.0)
    star((-11, 0), 4.0, 1.4, 1.0, 'ffd75a')
    star((-11, 0), 2.6, 1.0, 1.3, 'fff3b0', phase=tau/8)
    gem((0, -11, 0), 1.32, '7ff6ff', '2aa8e0', rx=2.7, rz=1.26)
    bands(B, [6.2, B.at(14.6).u], 1.0, 1.3, 'ffd75a')


def dragonspine():
    B = Bow([(-6, 0, 1.8, 2.3), (-6, 7, 1.85, 2.1), (-9.6, 17, 1.75, 1.8), (-8.4, 30, 1.55, 1.45),
             (-1.6, 42.6, 1.3, 1.2), (5.8, 50.2, 1.05, .95), (10, 56, .85, .8), (12, 60, .6, .6)])
    body(B, '7a1e22', sides=7)
    lam(B, 5, B.nock-1, -.62, 1.05, .42, 'c9623a', sides=7)
    grip(B, 6, 1.2, '2a1418', sides=7)
    for s in (1, -1):
        for k in range(8):
            f = k/7
            u = 8+f*(B.nock-12)
            q = B.at(s*u)
            L = 5.0-2.0*f
            a = B.loc(s*u, 0, q.wt*.4)
            d = ldir(B, s*u, .7, 1)
            spike(a, Vector((0, a.y+d[0]*L, a.z+d[1]*L)), .85-.25*f, 'eadcc0')
        t = B.top
        head = [B.loc(s*(t-6.5), 0, -.8), B.loc(s*(t-6.5), 0, 1.6), B.loc(s*(t-4), 0, 3.4),
                B.loc(s*(t-1.4), 0, 5.6), B.loc(s*(t-.4), 0, 4.2), B.loc(s*(t-1.6), 0, 2.6),
                B.loc(s*t, 0, 1.4), B.loc(s*t, 0, -.6)]
        slab(head, .9, 'ffbd50', 'b97743')
        gem(B.loc(s*(t-3.4), 0, 1.6), .55, 'ff5a1e', 'c0200e', rx=1.2)
        spike(B.loc(s*(t-5.4), 0, 1.4), B.loc(s*(t-9.2), 0, 4.4), .5, 'eadcc0')
    slab([(-7.6, -8.5), (-11, -6), (-13.4, -3), (-13.4, 3), (-11, 6), (-7.6, 8.5)], 1.0, 'ffbd50', 'b97743')
    gem((0, -10.8, 0), 1.92, 'ff7a2f', 'b41c14', rx=2.8, rz=2.76)


DESIGNS = [ash_flatbow, hunters_longbow, horn_bow, birch_selfbow, crooked_stave, bone_whipped, herders_bow,
           angled_oak,
           thornwrap, riverrun, emberwood, owlfeather, crowbone, saltmarsh, wolfsong, briar,
           sunhorn, steelspring, stormlaminate, wyrmscale, twin_limb, obsidian_edge, lacquer_siyah, bonewright,
           dawnwing, stag_king, crescent_moon, verdant_oath, emberheart, tidecaller, starfall, dragonspine]

for index, design in enumerate(DESIGNS):
    design()
    held = part('Weapon'+str(140+index), 89, 30, show=False)
    held.location.y -= 6
    held.rotation_euler.y = math.radians(65)
