# Cloak slot: items 4-35. Each item is Cape{i} (shoulders, collar, upper back, static on the
# torso) and Train{i} (the drape below z=113 that swings from the waist-back pivot).
# Runs inside a copy of hero.py's globals (part, patch, rod, loft, box, Vector, palettes...).
from math import sin, cos, radians, degrees, asin, sqrt, pi, hypot

SEAM = 113


def quad(points, color, split=True):
    """Double-sided polygon that drops repeated corners, so tapering strips never make
    degenerate triangles. Convex shapes are fanned into triangles so both windings share one
    triangulation (twin faces that disagree on a diagonal shadow each other)."""
    q = []
    for p in points:
        p = tuple(p)
        if not q or max(abs(a-b) for a, b in zip(p, q[-1])) > 1e-3:
            q.append(p)
    while len(q) > 2 and max(abs(a-b) for a, b in zip(q[0], q[-1])) < 1e-3:
        q.pop()
    if len(q) > 3 and split:
        for k in range(1, len(q)-1):
            patch((q[0], q[k], q[k+1]), color)
    elif len(q) >= 3:
        patch(q, color)


class Shell:
    """A stack of elliptical arcs around the body: (z, half-width, depth, y-offset, spread, hem weight).
    Angle 180 is the middle of the back (+y), spread s covers 180-s..180+s."""

    def __init__(self, levels):
        self.L = [tuple(l) + (62, 0)[len(l)-4:] for l in levels]

    def at(self, z):
        L = self.L
        if z >= L[0][0]:
            return L[0]
        if z <= L[-1][0]:
            return L[-1]
        for a, b in zip(L, L[1:]):
            if b[0] <= z <= a[0]:
                f = (a[0]-z)/(a[0]-b[0]) if a[0] != b[0] else 0
                return tuple(a[k]+(b[k]-a[k])*f for k in range(6))

    def cut(self, z, k=None):
        """Insert an interpolated level (for colour bands); keeps the hem weight unless given."""
        lv = list(self.at(z))
        lv[0] = z
        if k is not None:
            lv[5] = k
        self.L = sorted(self.L + [tuple(lv)], key=lambda l: -l[0])
        return self

    def t(self, f, z):
        s = self.at(z)[4]
        return 180-s+2*s*f

    def p(self, t, z, lift=0):
        _, w, d, oy, s, k = self.at(z)
        t = radians(t)
        return ((w+lift)*sin(t), oy-(d+lift)*cos(t), z)

    def on(self, x, z, lift=1.0):
        _, w, d, oy, s, k = self.at(z)
        return (x, oy+(d+lift)*sqrt(max(0, 1-(x/w)**2)), z)


def drape(sh, col, n=8, lo=-999, hi=999, hem=None, fold=0, lift=0, f0=0, f1=1, zs=None, ts=None):
    """Sheet across the shell levels between lo and hi. col(z_top, column) or a colour.
    hem(f) shifts each level by its hem weight; fold pushes odd columns out (pleats)."""
    rows = []
    for z in (zs or [l[0] for l in sh.L]):
        if not lo <= z <= hi:
            continue
        k = sh.at(z)[5]
        row = []
        for i in range(n+1):
            f = f0+(f1-f0)*i/n
            t = ts[0]+(ts[1]-ts[0])*f if ts else sh.t(f, z)
            x, y, _ = sh.p(t, z, lift+fold*k*(i % 2))
            row.append((x, y, z+(k*hem(f) if hem else 0)))
        rows.append((z, row))
    for (za, a), (zb, b) in zip(rows, rows[1:]):
        for i in range(n):
            quad((a[i], a[i+1], b[i+1], b[i]), col(za, i) if callable(col) else col)
    return rows


SHAPES = {
    'point': [(0, 0), (1, 0), (1, .5), (.5, 1), (0, .5)],
    'round': [(0, 0), (1, 0), (1, .45), (.85, .82), (.5, 1), (.15, .82), (0, .45)],
    'leaf': [(.25, 0), (.75, 0), (1, .4), (.5, 1), (0, .4)],
    'square': [(0, 0), (1, 0), (1, 1), (0, 1)],
    'spike': [(0, 0), (1, 0), (.5, 1)],
}


def tabs(sh, z, length, n, col, lift=1, shape='point', f0=0, f1=1, flare=0, ts=None):
    """A row of n tabs hanging from height z (negative length points them up)."""
    for i in range(n):
        fa, fb = f0+(f1-f0)*i/n, f0+(f1-f0)*(i+1)/n
        pts = []
        for u, h in SHAPES[shape]:
            f = fa+(fb-fa)*u
            t = ts[0]+(ts[1]-ts[0])*f if ts else sh.t(f, z)
            pts.append(sh.p(t, z-h*length, lift+flare*h))
        quad(pts, col(i) if callable(col) else col)


def tube(rings, col, n=12):
    """Closed ring stack (z, w, d, oy[, lumps]) for collars and rolls."""
    rows = []
    for r in rings:
        z, w, d, oy = r[:4]
        bump = r[4] if len(r) > 4 else 0
        row = []
        for i in range(n+1):
            t = 2*pi*i/n
            m = 1+(bump if i % 2 else 0)
            row.append((w*m*sin(t), oy-d*m*cos(t), z))
        rows.append(row)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            quad((a[i], a[i+1], b[i+1], b[i]), col(j, i) if callable(col) else col)


def deco(sh, pts, color, lift=1.2, split=True):
    quad([sh.on(x, z, lift) for x, z in pts], color, split)


def stripe(sh, pts, width, color, lift=1.0):
    fine = [pts[0]]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        steps = max(1, int(hypot(x1-x0, z1-z0)/5))
        fine += [(x0+(x1-x0)*k/steps, z0+(z1-z0)*k/steps) for k in range(1, steps+1)]
    pts = fine
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = hypot(x1-x0, z1-z0) or 1
        nx, nz = -(z1-z0)/L*width/2, (x1-x0)/L*width/2
        quad([sh.on(x0+nx, z0+nz, lift), sh.on(x1+nx, z1+nz, lift),
              sh.on(x1-nx, z1-nz, lift), sh.on(x0-nx, z0-nz, lift)], color)


def disc(sh, x, z, r, color, lift=1.2, sides=8, start=0):
    deco(sh, [(x+r*cos(start+2*pi*k/sides), z+r*sin(start+2*pi*k/sides)) for k in range(sides)], color, lift)


def spot(sh, t, z, r, color, lift=1.0):
    w = sh.at(z)[1]
    dt = degrees(r/max(w, 1))
    quad([sh.p(t-dt, z, lift), sh.p(t, z+r*1.4, lift), sh.p(t+dt, z, lift), sh.p(t, z-r*1.4, lift)], color)


def gem(x, y, z, r, color, out=1, shine=None):
    ring = [(x+r, y, z), (x, y, z+r*1.25), (x-r, y, z), (x, y, z-r*1.25)]
    tip, back = (x, y+out*r*.9, z), (x, y-out*r*.3, z)
    for k in range(4):
        a, b = ring[k], ring[(k+1) % 4]
        quad((a, b, tip), (shine or color) if k in (0, 1) else color)
        quad((a, b, back), color)


def boss(x, y, z, r, color, out=1, depth=1.2, sides=8):
    """A round plate facing +y (out=1) or -y."""
    rod((x, y, z), (x, y+out*depth, z), r, r*.85, color, sides)


def blade(base, tip, width, cols, y=None):
    """Flat flame/feather/ray blade in a vertical plane, coloured in bands from base to tip."""
    a, b = Vector(base), Vector(tip)
    axis = b-a
    side = Vector((-axis.z, 0, axis.x)).normalized()*width
    spine = [a, a+axis*.3, a+axis*.62, b]
    half = [0, 1, .7, 0]
    for j in range(3):
        p, q = spine[j], spine[j+1]
        for s in (-1, 1):
            quad((p, p+side*half[j]*s, q+side*half[j+1]*s, q), cols[min(j, len(cols)-1)])


def fringe(row, length, color, per=1, r=.45, out=1.0):
    pts = []
    for a, b in zip(row, row[1:]):
        for k in range(per):
            u = (k+.5)/per
            pts.append(tuple(a[c]+(b[c]-a[c])*u for c in range(3)))
    for x, y, z in pts:
        rod((x, y, z+.5), (x, y+out, z-length), r, r*.7, color, 4)


def seq(values):
    return lambda f: values[round(f*(len(values)-1))]


def std(hz, wb=31, db=14, ob=13, sb=66):
    return Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62),
                  (96, 25, 11, 10, 64), (hz, wb, db, ob, sb, 1)])


def mantle(s=150, z=126, w=30, lift=0):
    """Shoulder shell that wraps over the arms; s=180 closes at the chest."""
    levels = [(157, 12, 10.5, 1, s), (150, 20, 15, 1, s), (142, 26, 17, 1, s),
              (134, 29, 18, 1, s), (z, w, 18, 1, s)]
    return Shell([(lz, lw+lift, ld+lift, oy, ls) for lz, lw, ld, oy, ls in levels])


def cord(z=143, x=12, y=-14, color=ink, r=.6):
    for s in (-1, 1):
        rod((s*x, y+1, z+2), (0, y-1, z), r, r, color, 4)


def unsquash():
    """part() and the train frame pull every vertex behind y=22 forward by 3. Pre-shifting those
    vertices back makes that a no-op, so decorations stay on the cloth they were placed on."""
    verts[:] = [(x, y+3 if y > 22 else y, z) for x, y, z in verts]


def cape(i):
    unsquash()
    part('Cape'+str(i), show=False)


def train(i):
    unsquash()
    verts[:] = [(x, y-14-(3 if y > 22 else 0), z-113) for x, y, z in verts]
    part('Train'+str(i), 113, show=False).location.y += 14


V = lambda depth: (lambda f: -depth*(1-abs(2*f-1)))
ROUND = lambda depth: (lambda f: -depth*cos((f-.5)*pi))
NOTCH = lambda height, width=1.0: (lambda f: height*max(0, 1-abs(2*f-1)/width))


# ---------------------------------------------------------------- Common
def wool_shawl(i):
    oat, dun, rust = 'b8a68a', '8c7a64', '9a5a44'
    sh = Shell([(150, 22, 13, 1, 70), (136, 27, 15, 2, 72), (122, 26, 12, 6, 66), (113, 25, 10.5, 8.5, 62),
                (101, 25, 10.5, 10, 62, 1), (97, 25, 10.5, 10, 62, 1)])
    hem = V(24)
    drape(sh, oat, n=10, lo=SEAM, hem=hem)
    tube([(139, 16, 12, 1), (144, 23, 16, 1), (149, 20, 16, 1), (153, 14, 12, 1)],
         lambda j, k: dun if k % 2 else oat, 14)
    rod((-6, -17, 141), (6, -17.5, 146), .6, .6, bark, 4)
    cape(i)
    rows = drape(sh, lambda z, k: rust if z <= 101 else oat, n=10, hi=SEAM, hem=hem)
    fringe(rows[-1][1], 5, dun, per=2)
    train(i)


def road_cloak(i):
    base, fold, collar, toggle = '6b4a35', '573c2b', '86643f', 'c9b48a'
    sh = std(42, sb=68)
    sh.L[3] = sh.L[3][:5]+(.15,)
    drape(sh, base, lo=SEAM)
    tube([(138, 16, 12, 1), (143, 23, 15.5, 1), (148, 22, 16.5, 1), (152, 17, 14, 1), (155, 14, 12, 1)],
         lambda j, k: fold if j in (1, 3) else collar, 12)
    box(0, -17, 143, 4.5, 2, 1.6, toggle)
    rod((-6, -16.2, 143), (6, -16.2, 143), .45, .45, ink, 4)
    cape(i)
    drape(sh, lambda z, k: fold if k % 2 else base, hi=SEAM, fold=3)
    train(i)


def patched_mantle(i):
    cloth, dark, p1, p2, thread = '6d7263', '585c50', '8a7560', '5c6070', 'cfc2a4'
    sh = std(55)
    hem = seq([-2, 3, -4, 1, -6, 0, -3, 2, -1, -5])
    col = lambda z, k: dark if k in (0, 8) else cloth
    drape(sh, col, n=9, lo=SEAM, hem=hem)
    tube([(139, 16, 12, 1), (144, 22, 15, 1), (149, 19, 14.5, 1), (152, 15, 12, 1)], dark, 10)
    deco(sh, [(-11, 118), (-3, 117), (-2, 126), (-10, 127)], p1)
    stripe(sh, [(-11, 118), (-3, 117)], .5, thread, 1.5)
    cord(144, 11, -15, bark)
    cape(i)
    drape(sh, col, n=9, hi=SEAM, hem=hem)
    deco(sh, [(4, 88), (12, 89), (12, 98), (5, 97)], p2)
    deco(sh, [(-13, 66), (-4, 65), (-5, 76), (-13, 76)], p1)
    stripe(sh, [(4, 97.5), (12, 98.5)], .5, thread, 1.5)
    stripe(sh, [(-13, 75.5), (-5, 75.5)], .5, thread, 1.5)
    train(i)


def oilskin_cape(i):
    olive, sheen, dark = '4a5135', '646d46', '343a26'
    sh = Shell([(149, 22, 12, 1.5, 64), (130, 26, 12, 4, 68), (113, 28, 12, 7, 72),
                (100, 30, 12, 9, 74, 1), (97, 30.3, 12.2, 9.2, 74, 1)])
    hem = ROUND(10)
    drape(sh, olive, n=10, lo=SEAM, hem=hem)
    yoke = Shell([(153, 13, 11, 1, 150), (146, 23, 16, 1, 150), (138, 28, 18, 1, 150),
                  (135, 29, 18.3, 1, 150), (133, 29.5, 18.4, 1, 150)])
    drape(yoke, lambda z, k: dark if z <= 135 else sheen, n=14)
    collar = Shell([(158, 13.5, 12, 1.5, 145), (150, 12.5, 11, 1, 145)])
    drape(collar, olive, n=10)
    for z in (146, 140):
        box(0, -17.2+(146-z)*.2, z, 2, 1.5, 2, dark)
    cape(i)
    drape(sh, lambda z, k: dark if z <= 100 else (sheen if k in (4, 5) else olive), n=10, hi=SEAM, hem=hem)
    train(i)


def striped_wrap(i):
    rust, cream, brown = '9b5a3c', 'd2bf98', '5b3a2c'
    sh = Shell([(149, 22, 12, 1.5, 62), (130, 24, 10, 5, 64), (113, 25, 10, 8, 66), (104, 26, 10.5, 9, 66),
                (99, 26, 10.5, 9.5, 66), (93, 27, 11, 10, 67), (90, 27, 11, 10.2, 67), (82, 28, 11.5, 11, 68),
                (77, 28, 12, 11.5, 68), (70, 28.5, 12, 11.5, 68)])
    bands = {104: cream, 93: brown, 82: cream}
    drape(sh, rust, n=10, lo=SEAM)
    fold = Shell([(152, 14, 12, 1, 150), (146, 24, 16.5, 1, 150), (139, 28, 18.5, 1, 150),
                  (136, 29, 18.8, 1, 150), (133, 29.5, 19, 1, 150)])
    drape(fold, lambda z, k: brown if z == 139 else (cream if z == 136 else rust), n=14)
    cord(145, 12, -14, brown, .7)
    cape(i)
    rows = drape(sh, lambda z, k: bands.get(z, rust), n=10, hi=SEAM)
    bottom = rows[-1][1]
    for p in (bottom[0], bottom[-1]):
        x, y, z = p
        rod((x, y, z), (x*1.03, y+.5, z-9), .9, .6, brown, 4)
        box(x, y, z-1.5, 2.4, 2.4, 2.4, cream)
    fringe(bottom, 3, cream, per=2, r=.4)
    train(i)


def fleece_mantle(i):
    wool, wool2, suede, suede2 = 'e6dcc6', 'cdbf9f', '8a5a3a', '704832'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62),
                (96, 24, 10.5, 10, 63), (90, 24.5, 11, 10.5, 64, 1), (84, 25, 11, 11, 64, 1)])
    hem = ROUND(4)
    col = lambda z, k: wool if z <= 90 else (suede2 if (k//2) % 2 else suede)
    drape(sh, col, lo=SEAM)
    tube([(137, 17, 13, 1, 0), (141, 26, 18, 1, .1), (147, 27, 18.5, 1, .13),
          (153, 19, 15, 1, .1), (157, 13, 11, 1, 0)], lambda j, k: wool2 if (j+k) % 3 == 0 else wool, 16)
    cord(141, 10, -17, suede2, .7)
    cape(i)
    drape(sh, col, hi=SEAM, hem=hem)
    tabs(sh, 89, 5.5, 9, lambda k: wool2 if k % 2 else wool, lift=1.2, shape='round')
    train(i)


def scout_capelet(i):
    hide2, hide, dark, stitch = '9a6340', '86553a', '5e3a29', 'c49a6a'
    base = std(92)
    hem = lambda f: -8*abs(2*f-1)
    drape(base, dark, lo=SEAM)
    profile = [(155, 12, 10.5), (150, 20, 14.5), (142, 25.5, 16.5), (134, 28.5, 17.5), (126, 29.5, 17.5), (120, 29.5, 17)]
    for tier, (top, bottom, grow) in enumerate([(139, 121, 0), (146, 129, 1.2), (155, 138, 2.4)]):
        levels = [(z, w+grow, d+grow, 1, 145) for z, w, d in profile if bottom-6 <= z <= top+6]
        sh = Shell(levels).cut(top).cut(bottom).cut(bottom+2.5)
        sh.L = [l for l in sh.L if bottom <= l[0] <= top]
        drape(sh, lambda z, k: dark if z <= bottom+2.5 else (hide if (k+tier) % 2 else hide2), n=14)
        for f in (.3, .7):
            p = sh.p(sh.t(f, bottom+4), bottom+4, .5)
            box(p[0], p[1], p[2], 1.2, 1.2, 1.2, stitch)
    rod((15, -14, 140), (-14, -16, 128), .9, .9, dark, 4)
    box(0, -17, 134, 3, 1.5, 2.5, stitch)
    cape(i)
    drape(base, lambda z, k: hide if k % 2 else hide2, hi=SEAM, hem=hem)
    train(i)


def ragged_shroud(i):
    a, b, c = '5e5a55', '74706a', '4a4744'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62),
                (96, 25, 11, 10, 64, .1), (64, 30, 13, 12.5, 67, .45), (36, 32, 14, 13.5, 69, 1)])
    hem = seq([0, -14, 2, -18, 0, -10, -22, -4, -16, 1, -12, -3, -8])
    tone = [a, b, a, c, b, a, c, a, b, c, a, b]
    drape(sh, lambda z, k: tone[k], n=12, lo=SEAM)
    tube([(137, 16, 12, 1, 0), (143, 24, 16, 1, .08), (149, 21, 16, 1, .06), (154, 15, 12, 1, 0)],
         lambda j, k: c if j == 0 else (b if k % 3 else a), 12)
    cape(i)
    drape(sh, lambda z, k: tone[k], n=12, hi=SEAM, hem=hem)
    deco(sh, [(6, 84), (10, 83), (11, 90), (7, 91)], c)
    train(i)


# ---------------------------------------------------------------- Rare
def leafhem_cloak(i):
    rust, ochre, dark, leaf2 = '8e4a2b', 'd99a3c', '4f3024', '6e3a24'
    sh = std(58)
    col = lambda z, k: dark if k in (0, 7) else rust
    drape(sh, col, lo=SEAM)
    m = mantle(160, 136)
    drape(m, dark, n=12, zs=[157, 150, 142, 136])
    tabs(m, 150, 10, 11, lambda k: ochre if k % 2 else leaf2, lift=1.4, shape='leaf')
    tabs(m, 156, 9, 9, lambda k: rust if k % 2 else leaf2, lift=2.2, shape='leaf', f0=.05, f1=.95)
    cord(146, 12, -15, dark)
    cape(i)
    drape(sh, col, hi=SEAM)
    tabs(sh, 59, 13, 8, lambda k: ochre if k % 2 else leaf2, lift=.4, shape='leaf')
    deco(sh, [(0, 104), (7, 92), (0, 70), (-7, 92)], ochre, 1.0)
    stripe(sh, [(0, 102), (0, 73)], .9, dark, 1.4)
    for z in (94, 86):
        stripe(sh, [(0, z-4), (4, z)], .7, dark, 1.4)
        stripe(sh, [(0, z-4), (-4, z)], .7, dark, 1.4)
    train(i)


def mariner_cape(i):
    navy, navy2, white, red = '263a5c', '1d2d48', 'e8e4d8', 'b8433a'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 24, 10, 8, 63), (96, 26, 11, 10, 65),
                (78, 28, 12, 11.5, 66, 1), (75, 28.2, 12, 11.5, 66, 1), (72, 28.4, 12.1, 11.6, 66, 1)])
    drape(sh, navy, lo=SEAM)
    drape(sh, navy2, n=6, f0=.22, f1=.78, zs=[150, 134, 118], lift=1.2)
    stripe(sh, [(-9.5, 150), (-9.5, 121), (9.5, 121), (9.5, 150)], 1.3, white, 2.0)
    tube([(139, 16, 12, 1), (143, 21, 14.5, 1), (147, 19, 14, 1), (150, 15, 11.5, 1)], navy2, 10)
    gem(0, -16, 139, 2.2, red, -1)
    for s in (-1, 1):
        quad([(s*.8, -16.5, 138), (s*4.5, -16, 130), (s*2, -16.2, 129)], red)
    cape(i)
    drape(sh, lambda z, k: white if z == 78 else (navy2 if z == 75 else navy), hi=SEAM)
    train(i)


def ashen_halfcape(i):
    char, ash, ember, dark = '3f3d40', '6b6667', 'e0703a', '2a292c'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62),
                (96, 25, 11, 10, 64, .35), (70, 29, 13, 12, 66, 1), (66, 29.2, 13.1, 12, 66, 1)])
    hem = lambda f: 30*(1-2*f)
    col = lambda z, k: ember if z == 70 else (ash if k in (6, 7) else char)
    drape(sh, col, lo=SEAM, hem=hem)
    m = mantle(170, 132)
    drape(m, lambda z, k: ember if z <= 134 else (ash if k % 2 else char), n=7, ts=(188, 338),
          zs=[157, 150, 142, 134, 132])
    tabs(m, 148, 10, 5, lambda k: ash if k % 2 else dark, lift=1.2, shape='square', ts=(205, 335))
    rod((-17, -12, 147), (15, -14, 111), 1.1, 1.1, dark, 4)
    box(-2, -15.5, 129, 3, 1.2, 3, ember)
    cape(i)
    drape(sh, col, hi=SEAM, hem=hem)
    train(i)


def owlfeather_mantle(i):
    brown, cream, dark, tawny = '6e5038', 'd9c7a2', '3f2d24', 'c08a4a'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62),
                (96, 25, 11, 10, 64), (62, 30, 13, 12, 67, 1)])
    hem = V(12)
    drape(sh, dark, lo=SEAM)
    m = mantle(155, 128)
    drape(m, dark, n=12)
    rows = [(155, 8, 9, brown), (150, 9, 11, tawny), (145, 10, 12, brown), (140, 10, 13, cream), (135, 9, 13, brown)]
    for r, (z, length, n, c) in enumerate(rows):
        alt = {brown: dark, tawny: brown, cream: tawny}[c]
        tabs(m, z, length, n, lambda k, c=c, alt=alt: c if k % 2 else alt, lift=.8+(len(rows)-r)*.7, shape='point')
    cord(145, 12, -15, tawny)
    cape(i)
    drape(sh, brown, hi=SEAM, hem=hem)
    for r, (z, n, c, alt) in enumerate([(112, 8, cream, tawny), (98, 9, brown, dark),
                                        (84, 8, tawny, brown), (70, 9, cream, tawny)]):
        span = .1*r*.6
        tabs(sh, z, 17, n, lambda k, c=c, alt=alt: c if k % 2 else alt, lift=.5+(4-r)*.4,
             shape='point', f0=span, f1=1-span)
    train(i)


def banner_cape(i):
    maroon, bone, brass = '7b2f3a', 'd8c9a8', 'b97743'
    sh = std(62).cut(66, 1)
    hem = lambda f: -14*(1-2*abs((f*3) % 1-.5))
    col = lambda z, k: brass if z == 66 else (bone if k < 6 else maroon)
    drape(sh, col, n=12, lo=SEAM, hem=hem)
    collar = Shell([(150, 13, 11, 1, 150), (157, 14, 12, 1.5, 150), (158.6, 14.2, 12.2, 1.6, 150)])
    drape(collar, lambda z, k: brass if z == 157 else (bone if k < 5 else maroon), n=10)
    boss(0, -16, 143, 2.2, brass, -1)
    cord(143, 12, -14.5, brass, .5)
    cape(i)
    drape(sh, col, n=12, hi=SEAM, hem=hem)
    for s, c in ((1, maroon), (-1, bone)):
        deco(sh, [(0, 102), (s*11, 88), (s*11, 82), (0, 95)], c, 1.2)
        deco(sh, [(0, 91), (s*7, 82), (s*7, 78), (0, 86)], c, 1.2)
    train(i)


def wolfpelt_cloak(i):
    grey, light, dark, pale = '6c6f73', '9a9da0', '45474c', 'c9ccce'
    sh = std(50)
    hem = seq([0, -6, -2, -9, -4, -14, -4, -9, -2, -6, 0])
    col = lambda z, k: dark if k in (4, 5) else (light if k in (0, 9) else grey)
    drape(sh, col, n=10, lo=SEAM)
    fur = Shell([(158, 12, 10.5, 1, 170), (151, 21, 15.5, 1, 170), (143, 27, 18, 1, 170),
                 (135, 29, 18.5, 1, 170), (131, 29.5, 18.5, 1, 170)])
    drape(fur, dark, n=12)
    for r, (z, n, length, c) in enumerate([(139, 20, 10, grey), (145, 18, 11, light), (151, 18, 10, grey), (157, 16, 8, pale)]):
        tabs(fur, z, length, n, lambda k, c=c: c if k % 3 else dark, lift=.8+r*.6, shape='spike', flare=1.0)
    for s in (-1, 1):
        rod((s*7, -18.5, 141), (s*2, -18.8, 140), .5, .5, hide, 4)
    rod((-2.5, -19, 140), (2.5, -19, 140), .8, .8, ivory, 4)
    cape(i)
    drape(sh, col, n=10, hi=SEAM, hem=hem)
    train(i)


def pilgrim_cape(i):
    ivory2, shade, red, brown = 'e2d6bc', 'c4b494', 'a8423a', '6b4a35'
    sh = std(38)
    col = lambda z, k: shade if k in (0, 7) else ivory2
    drape(sh, col, lo=SEAM)
    stripe(sh, [(0, 128), (0, 113)], 4.5, red, .5)
    c = mantle(168, 127).cut(130)
    drape(c, lambda z, k: red if z == 130 else (shade if k % 2 else ivory2), n=16)
    for k in range(5):
        a, b = radians(25+k*32.5), radians(25+(k+1)*32.5)
        deco(c, [(0, 131), (5.5*cos(a), 131+5.5*sin(a)), (5.5*cos(b), 131+5.5*sin(b))], brown if k % 2 else shade, 1.0)
    rod((-11, -15, 147), (11, -15, 147), .5, .5, brown, 4)
    box(0, -16, 147, 4, 1.6, 1.8, brown)
    cape(i)
    drape(sh, col, hi=SEAM)
    stripe(sh, [(0, 113), (0, 38.2)], 4.5, red, .5)
    train(i)


def thornvine_cloak(i):
    dark, mid, vine, berry = '23402f', '355a3c', '5b4430', '9c2f45'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62),
                (98, 25, 11, 10, 64, .3), (50, 30, 13, 12.5, 68, 1)])
    hem = NOTCH(44, .7)
    col = lambda z, k: mid if k % 2 else dark
    drape(sh, col, n=10, lo=SEAM)
    m = mantle(165, 132)
    drape(m, dark, n=12)
    tabs(m, 142, 10, 14, lambda k: mid if k % 2 else dark, lift=1.0, shape='spike')
    tabs(m, 151, 9, 12, lambda k: dark if k % 2 else mid, lift=1.8, shape='spike')
    up = [(-10, 113), (-4, 121), (-10, 128), (-5, 134)]
    stripe(sh, up, 1.2, vine, .6)
    for x, z in up[1:]:
        deco(sh, [(x-1, z), (x+3, z+1.5), (x, z+1)], vine, .8)
    cord(146, 12, -15, vine)
    cape(i)
    drape(sh, col, n=10, hi=SEAM, hem=hem)
    down = [(-10, 113), (-15, 104), (-11, 94), (-17, 84), (-13, 72), (-19, 62), (-16, 54)]
    stripe(sh, down, 1.2, vine, .6)
    for x, z in down[1:-1]:
        deco(sh, [(x-1, z), (x+3.5, z+1.5), (x, z+1.2)], vine, .8)
    for x, z in [(-15, 104), (-17, 84), (-19, 62)]:
        gem(sh.on(x+2, z-2)[0], sh.on(x+2, z-2, .9)[1], z-2, 1.2, berry)
    train(i)


# ---------------------------------------------------------------- Epic
def scaleguard_mantle(i):
    navy, navy2, steel, steel2, silver, sapphire = '27304a', '1f2740', 'a8bec7', '7f93a3', 'dfe6ee', '3f8fd8'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62),
                (96, 25, 11, 10, 64), (46, 31, 14, 13, 68, 1), (42, 31.2, 14.1, 13.1, 68, 1)])
    hem = ROUND(8)
    col = lambda z, k: steel2 if z == 46 else (navy2 if k % 2 else navy)
    drape(sh, navy, lo=SEAM)
    m = mantle(155, 127)
    drape(m, navy2, n=12)
    for r, (z, n) in enumerate([(156, 10), (151, 11), (146, 12), (141, 13), (136, 13), (131, 14)]):
        tabs(m, z, 7, n, steel if r % 2 else steel2, lift=.8+(6-r)*.45, shape='round')
    tabs(m, 131, 2, 14, silver, lift=.75, shape='square')
    for s in (-1, 1):
        boss(s*11, -15, 145, 2.6, silver, -1)
        gem(s*11, -16.4, 145, 1.5, sapphire, -1, '8fd0ff')
    for k in range(6):
        x0, x1 = -8+k*16/6, -8+(k+1)*16/6
        rod((x0, -16, 145-3*sin(pi*k/6)), (x1, -16, 145-3*sin(pi*(k+1)/6)), .45, .45, silver, 4)
    cape(i)
    drape(sh, col, hi=SEAM, hem=hem, fold=2)
    train(i)


def regal_mantle(i):
    wine2, deep, ermine, gold, ruby = '7a2236', '561829', 'f2ece0', 'ffc573', 'e0304a'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 24, 10, 8, 63),
                (96, 27, 11, 10, 66), (32, 38, 17, 15, 72, 1), (30.5, 38.1, 17, 15, 72, 1), (24, 38.4, 17.2, 15.2, 72, 1)])
    hem = ROUND(8)
    col = lambda z, k: gold if z == 32 else (ermine if z == 30.5 else (deep if k % 2 else wine2))
    drape(sh, wine2, n=10, lo=SEAM)
    e = mantle(160, 131, 31)
    drape(e, ermine, n=16)
    for z, n, off in ((152, 6, 0), (145, 8, .5), (137, 9, 0)):
        for k in range(n):
            spot(e, 30+300*(k+.5+off*.5)/n, z, 1.1, ink, .6)
    tabs(e, 131.5, 2.5, 16, gold, lift=.5, shape='square')
    for s in (-1, 1):
        boss(s*12, -15.5, 145, 2.8, gold, -1)
        gem(s*12, -17, 145, 1.6, ruby, -1, 'ff7088')
    for k in range(8):
        x0, x1 = -10+k*2.5, -10+(k+1)*2.5
        rod((x0, -16.5, 145-5*sin(pi*k/8)), (x1, -16.5, 145-5*sin(pi*(k+1)/8)), .55, .55, gold, 4)
    cape(i)
    drape(sh, col, n=10, hi=SEAM, hem=hem, fold=2.5)
    for k in range(9):
        p = sh.p(sh.t((k+.5)/9, 27), 27, 2.6)
        quad([(p[0]-.8, p[1], p[2]+hem((k+.5)/9)), (p[0], p[1], p[2]+1.6+hem((k+.5)/9)),
              (p[0]+.8, p[1], p[2]+hem((k+.5)/9)), (p[0], p[1], p[2]-1.6+hem((k+.5)/9))], ink)
    train(i)


def dune_wrap(i):
    sand, sand2, teal2, terra, brass2 = 'd6b98a', 'c4a473', '2f7c80', 'b5603e', 'b97743'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (122, 23, 10, 6.3, 62), (118, 23, 10, 7.2, 62),
                (113, 23, 10, 8, 62), (98, 25, 11, 10, 64, .2), (40, 30, 13, 12, 68, 1)])
    hem = NOTCH(38, .8)
    col = lambda z, k: terra if z == 122 else (sand2 if k in (0, 9) else sand)
    drape(sh, col, n=10, lo=SEAM)
    s = mantle(172, 133)
    s.cut(144).cut(141)
    drape(s, lambda z, k: terra if z == 144 else teal2, n=16)
    for k in range(7):
        x = -9+3*k
        p = sh.on(x, 120, 1.2)
        box(p[0], p[1], 120, 1.3, 1.3, 1.3, brass2)
    stripe(sh, [(-20, 140), (7, 113)], 6, teal2, 2.2)
    boss(0, -18.5, 143, 2.2, brass2, -1)
    gem(0, -19.8, 143, 1.3, teal2, -1, '6fd0c8')
    cape(i)
    rows = drape(sh, col, n=10, hi=SEAM, hem=hem)
    stripe(sh, [(7, 113), (16, 104)], 6, teal2, 2.2)
    bottom = rows[-1][1]
    for a, b in ((bottom[0], bottom[1]), (bottom[-1], bottom[-2])):
        x, y, z = [(a[c]+b[c])/2 for c in range(3)]
        rod((x, y, z+.5), (x, y, z-2), 1.3, 1.3, brass2, 6)
        rod((x, y, z-2), (x, y+.5, z-10), 1.8, .2, teal2, 5)
    for k in (2, 3, 6, 7):
        a, b = bottom[k], bottom[k+1]
        x, y, z = [(a[c]+b[c])/2 for c in range(3)]
        rod((x, y, z), (x, y, z-4), .5, .5, terra, 4)
        box(x, y, z-4.5, 1.4, 1.4, 1.4, brass2)
    train(i)


def duskwing_cloak(i):
    violet, mid, silver, amethyst = '2e2140', '4a3466', 'cfd6e0', 'b06ae0'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 24, 10, 8, 63),
                (96, 27, 11, 10, 68, .25), (52, 38, 16, 13, 80, 1)])
    hem = lambda f: 22*sin(pi*((f*4) % 1))**.7
    col = lambda z, k: mid if (k//4) % 2 else violet
    drape(sh, col, n=16, lo=SEAM)
    c = Shell([(176, 26, 14, 4, 65, 1), (149, 14, 11.5, 1.5, 65)])
    peak = lambda f: -16*(1-abs(2*f-1))**.6
    drape(c, violet, n=12, hem=peak)
    drape(c, silver, n=12, hem=peak, zs=[176, 174], lift=.3)
    for s in (-1, 1):
        p = c.p(180+s*65, 176, .6)
        gem(p[0]*.97, p[1], p[2]-4, 1.4, amethyst, 1, 'e0b0ff')
    for f in (.25, .75):
        drape(sh, silver, n=1, f0=f-.01, f1=f+.01, lift=.7, lo=SEAM, zs=[130, 113])
    boss(0, -16, 143, 2.6, silver, -1)
    gem(0, -17.4, 143, 1.7, amethyst, -1, 'e0b0ff')
    cord(144, 12, -14.5, silver, .45)
    cape(i)
    drape(sh, col, n=16, hi=SEAM, hem=hem)
    for f in (0, .25, .5, .75, 1):
        drape(sh, silver, n=1, f0=max(0, f-.008), f1=min(1, f+.008), lift=.7, hi=SEAM, hem=hem, zs=[113, 96, 74, 52])
    train(i)


def stormcaller_cape(i):
    slate, slate2, dark, bolt, silver, blue = '3c4656', '56627a', '2a313d', 'f2d24a', 'c8d2da', '4ab0f0'
    sh = std(46)
    hem = seq([0, -12, -2, -16, -4, -10, 0, -10, -4, -16, -2, -12, 0])
    col = lambda z, k: slate2 if k % 2 else slate
    drape(sh, col, n=12, lo=SEAM)
    c = mantle(160, 124, 30.5).cut(127, 1)
    c.L[-1] = c.L[-1][:5]+(1,)
    jag = lambda f: -7*(round(f*16) % 2)
    drape(c, lambda z, k: bolt if z == 127 else (dark if k % 2 else slate2), n=16, hem=jag)
    for s in (-1, 1):
        rod((s*18.5, -10, 147), (s*19.5, -12, 147), 3, 2.6, silver, 8)
        gem(s*19.6, -12.3, 147, 1.6, blue, -1, 'a8e4ff')
    rod((-17, -11.5, 147), (17, -11.5, 147), .4, .4, silver, 4)
    cape(i)
    drape(sh, col, n=12, hi=SEAM, hem=hem)
    deco(sh, [(4, 108), (-6, 90), (-.5, 90), (-7, 70), (8, 94), (2.5, 94), (10, 108)], bolt, 1.3, False)
    for s in (-1, 1):
        stripe(sh, [(s*14, 104), (s*17, 96), (s*14, 94), (s*18, 84)], .9, bolt, 1.1)
    train(i)


def lionmane_mantle(i):
    mane, mane2, mane3, cloth, cloth2, gold, amber = 'c88a38', 'e0a84a', 'a8742c', '8a5a2a', '6e4620', 'ffc573', 'f09a20'
    sh = std(44, wb=32)
    hem = ROUND(6)
    col = lambda z, k: cloth2 if k % 2 else cloth
    drape(sh, cloth, lo=SEAM)
    m = mantle(170, 124, 29)
    drape(m, mane3, n=14)
    for r, (z, n, length, c) in enumerate([(140, 18, 15, mane3), (146, 16, 18, mane), (152, 16, 16, mane2), (158, 14, 12, mane)]):
        alt = {mane3: mane, mane: mane2, mane2: mane3}[c]
        tabs(m, z, length, n, lambda k, c=c, alt=alt: c if k % 2 else alt, lift=.6+r*.8, shape='spike', flare=1.2)
    for s in (-1, 1):
        boss(s*11, -16.5, 145, 2.6, gold, -1)
        gem(s*11, -17.9, 145, 1.6, amber, -1, 'ffd070')
        rod((s*11, -17, 145), (s*3, -18, 141), .6, .6, gold, 4)
    gem(0, -18.5, 141, 1.4, amber, -1, 'ffd070')
    cape(i)
    rows = drape(sh, col, hi=SEAM, hem=hem, fold=2)
    tabs(sh, 47, 7, 8, lambda k: mane2 if k % 2 else mane, lift=1.6, shape='spike', flare=.5)
    train(i)


def arcanist_mantle(i):
    teal3, teal4, brass2, gold, jade2 = '15404d', '1e5a66', 'b97743', 'ffc573', '68d8c8'
    sh = std(38).cut(42, 1)
    col = lambda z, k: brass2 if z == 42 else (teal4 if k in (0, 7) else teal3)
    drape(sh, col, lo=SEAM)
    c = Shell([(164, 17, 15.5, 3.5, 125), (163, 16.8, 15.3, 3.4, 125), (149, 13, 11.5, 1.5, 125)])
    drape(c, lambda z, k: brass2 if z == 164 else teal4, n=10)
    m = mantle(160, 137, 28).cut(139)
    drape(m, lambda z, k: brass2 if z == 139 else teal3, n=14)
    for f in (.03, .97):
        drape(sh, brass2, n=1, f0=f-.012, f1=f+.012, lift=.5, lo=SEAM)
    boss(0, -16, 143, 2.6, brass2, -1)
    gem(0, -17.4, 143, 1.6, jade2, -1, 'b8fff0')
    cape(i)
    rows = drape(sh, col, hi=SEAM)
    for f in (.03, .97):
        drape(sh, brass2, n=1, f0=f-.012, f1=f+.012, lift=.5, hi=SEAM, zs=[113, 96, 42])
    bottom = rows[-1][1]
    for p in (bottom[0], bottom[-1]):
        box(p[0], p[1], p[2]-1, 3, 3, 3.5, brass2)
    cx, cz, ro, ri = 0, 80, 11.5, 9.8
    for k in range(16):
        a, b = 2*pi*k/16, 2*pi*(k+1)/16
        deco(sh, [(cx+ro*cos(a), cz+ro*sin(a)), (cx+ro*cos(b), cz+ro*sin(b)),
                  (cx+ri*cos(b), cz+ri*sin(b)), (cx+ri*cos(a), cz+ri*sin(a))], brass2, 1.0)
    for k in range(8):
        a = 2*pi*k/8+pi/8
        r0, r1 = (6.5, 8.6) if k % 2 else (4, 8.6)
        stripe(sh, [(cx+r0*cos(a), cz+r0*sin(a)), (cx+r1*cos(a), cz+r1*sin(a))], .8, gold, 1.1)
    for k in range(4):
        a = pi/2*k
        deco(sh, [(cx+3*cos(a-.5), cz+3*sin(a-.5)), (cx+6*cos(a), cz+6*sin(a)), (cx+3*cos(a+.5), cz+3*sin(a+.5))], gold, 1.1)
    p = sh.on(cx, cz, 1.2)
    gem(p[0], p[1], cz, 2, jade2, 1, 'b8fff0')
    train(i)


def warden_cloak(i):
    forest, forest2, moss2, leather, leather2, bronze, jade2 = '2d4a32', '263f2b', '4c6a3a', 'a0673f', '7d4c2e', 'c08040', '5ad0a0'
    sh = std(40).cut(44, 1)
    col = lambda z, k: leather2 if z == 44 else (forest2 if k % 2 else forest)
    drape(sh, forest, lo=SEAM)
    c = Shell([(157, 12, 10.5, 1, 160), (150, 21, 15.5, 1, 160), (141, 27, 17.5, 1, 160),
               (130, 29.5, 18.5, 1.5, 160), (121, 30, 18.5, 2, 160)])
    drape(c, lambda z, k: leather2 if k % 2 else leather, n=12)
    tabs(c, 121.5, 5, 12, leather2, lift=.4, shape='round')
    stripe(c, [(-15, 130), (15, 130)], .8, bronze, .8)
    for k in range(7):
        p = c.on(-12+4*k, 125, .8)
        box(p[0], p[1], p[2], 1, 1, 1, bronze)
    quad([(0, -18, 147), (3.5, -18.2, 143), (0, -18, 137), (-3.5, -18.2, 143)], bronze)
    gem(0, -18.6, 143, 1.6, jade2, -1, 'aaffd8')
    cape(i)
    drape(sh, col, hi=SEAM)
    mid = Shell(sh.L[2:4]+[(80, 28.5, 12.5, 11.7, 66, 1), (77, 28.6, 12.6, 11.8, 66, 1)])
    drape(mid, lambda z, k: leather if z == 80 else moss2, lift=1.2, hem=lambda f: -9*abs(2*f-1))
    train(i)


# ---------------------------------------------------------------- Legendary
def emberwing_mantle(i):
    crimson, dark, ember, flame, glow, gold, red = '8a1c1c', '5a1010', 'e8502a', 'ff9a3c', 'ffe08a', 'ffc94a', 'ff6a2a'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 9, 8, 62),
                (96, 25, 10, 9.5, 64), (25, 36, 16, 13, 74)])
    drape(sh, dark, lo=SEAM)
    m = mantle(160, 130)
    drape(m, dark, n=12)
    for r, (z, length, n, c) in enumerate([(156, 8, 10, crimson), (150, 10, 12, ember), (144, 11, 13, crimson),
                                           (138, 11, 13, ember)]):
        tabs(m, z, length, n, lambda k, c=c: flame if k % 3 == 1 else c, lift=.6+(4-r)*.6, shape='point')
    for s in (-1, 1):
        for k, (ang, length, wid) in enumerate([(20, 26, 3.2), (36, 30, 3.6), (52, 27, 3.4), (68, 21, 3)]):
            a = radians(ang)
            base = (s*(19+k*1.5), 9-k*.6, 146-k*1.2)
            tip = (base[0]+s*length*cos(a), base[1]+2, base[2]+length*sin(a)*.8)
            blade(base, tip, wid, [crimson, ember, flame] if k % 2 else [ember, flame, glow])
    tube([(149, 14, 12.5, 1), (152.5, 14.5, 13, 1)], gold, 12)
    boss(0, -16.5, 143, 2.8, gold, -1)
    gem(0, -18, 143, 1.9, red, -1, glow)
    cape(i)
    lengths = [62, 74, 82, 90, 94, 90, 82, 74, 62]
    for k, L in enumerate(lengths):
        fa, fb = (k-.12)/9, (k+1.12)/9
        fa, fb = max(fa, 0), min(fb, 1)
        fm = (fa+fb)/2
        z1 = SEAM-L
        zs = [SEAM, SEAM-L*.45, SEAM-L*.72, SEAM-L*.9, z1]
        widths = [1, 1, .8, .42, 0]
        lift = .5+abs(k-4)*.35
        cols = [crimson, ember, flame, glow] if k % 2 == 0 else [dark, crimson, ember, flame]
        rows = []
        for z, wf in zip(zs, widths):
            h = (fb-fa)/2*wf
            rows.append([sh.p(sh.t(fm-h, z), z, lift), sh.p(sh.t(fm, z), z, lift+.9*wf), sh.p(sh.t(fm+h, z), z, lift)])
        for j, (a, b) in enumerate(zip(rows, rows[1:])):
            quad((a[0], a[1], b[1], b[0]), cols[j])
            quad((a[1], a[2], b[2], b[1]), cols[j])
    train(i)


def aurora_cloak(i):
    night2, deep, teal2, green, violet, cyan, silver = '182446', '24305a', '1fa39a', '58e0a0', '8a5ad8', 'aaf4ff', 'd8e2f0'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 24, 10, 8, 63), (100, 25.5, 10.8, 9.5, 64, .1),
                (86, 27, 11.6, 10.6, 65, .3), (72, 28.5, 12.4, 11.4, 66, .55), (58, 30, 13.2, 12.2, 67, .8),
                (44, 31.5, 14, 13, 68, 1)])
    hem = lambda f: -6*sin(f*2*pi*2)
    zs = [113, 100, 86, 72, 58]
    curtain = [deep, teal2, green, teal2, violet]

    def col(z, k):
        if z > SEAM:
            return night2 if k % 2 else deep
        r = zs.index(z) if z in zs else 0
        if (k+r) % 4 == 1:
            return curtain[r]
        if (k+r) % 4 == 2 and r >= 2:
            return curtain[r-1]
        return night2 if k % 2 else deep
    drape(sh, col, n=12, lo=SEAM)
    c = Shell([(165, 16.5, 15, 3, 120, 1), (149, 13, 11.5, 1.5, 120)])
    drape(c, silver, n=10, hem=lambda f: -6*abs(2*f-1)**3)
    m = mantle(160, 134).cut(136)
    drape(m, lambda z, k: cyan if z == 136 else (deep if k % 2 else night2), n=14)
    boss(0, -16, 143, 2.6, silver, -1)
    gem(0, -17.4, 143, 1.7, cyan, -1, 'ffffff')
    cape(i)
    drape(sh, col, n=12, hi=SEAM, hem=hem)
    for z0, amp in ((101, 2.5), (78, 3), (60, 3.5)):
        w = sh.at(z0)[1]*.8
        stripe(sh, [(x, z0+amp*sin(x/4)) for x in [-w+k*2*w/10 for k in range(11)]], 1.1, cyan, 1.4)
    train(i)


def frostcrown_mantle(i):
    ice, blue2, deep, cyan, white2, silver = 'cfe8f4', '6aa8d8', '2a4a78', '9ff4ff', 'f6fbff', 'dbe6f0'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62), (96, 25, 11, 10, 64),
                (80, 27, 12, 11, 65), (64, 29, 13, 12, 66, 1), (60, 29.2, 13.1, 12.1, 66, 1)])
    hem = seq([0, -12, 0, -20, 0, -16, 0, -28, 0, -16, 0, -20, 0, -12, 0])
    band = {113: deep, 96: blue2, 80: blue2, 64: cyan}
    col = lambda z, k: band.get(z, ice) if z < 120 else (deep if k in (0, 13) else blue2)
    drape(sh, col, n=14, lo=SEAM)
    tube([(136, 17, 13, 1, 0), (141, 26, 18, 1, .1), (147, 27, 18.5, 1, .12), (153, 19, 15, 1, .1), (157, 13, 11, 1, 0)],
         lambda j, k: ice if (j+k) % 3 == 0 else white2, 16)
    for s in (-1, 1):
        for base, tip, r in [((22, 3, 147), (33, 6, 166), 2.6), ((26, 0, 143), (40, 2, 156), 2.2),
                             ((19, 7, 150), (25, 12, 169), 2), ((28, -4, 140), (39, -6, 148), 1.6)]:
            bx, by, bz = base
            tx, ty, tz = tip
            mid = (bx+(tx-bx)*.55, by+(ty-by)*.55, bz+(tz-bz)*.55)
            rod((s*bx, by, bz), (s*mid[0], mid[1], mid[2]), r, r*.75, blue2, 4)
            rod((s*mid[0], mid[1], mid[2]), (s*tx, ty, tz), r*.75, .1, cyan, 4)
    boss(0, -18.5, 143, 2.4, silver, -1)
    gem(0, -19.9, 143, 1.6, cyan, -1, white2)
    cape(i)
    drape(sh, col, n=14, hi=SEAM, hem=hem)
    cx, cz = 0, 90
    for k in range(3):
        a = pi/3*k+pi/2
        dx, dz = 8*cos(a), 8*sin(a)
        stripe(sh, [(cx-dx, cz-dz), (cx+dx, cz+dz)], 1.2, cyan, 1.4)
        for s in (-1, 1):
            ex, ez = cx+s*dx*.6, cz+s*dz*.6
            for b in (-.7, .7):
                stripe(sh, [(ex, ez), (ex+s*3*cos(a+b), ez+s*3*sin(a+b))], .8, white2, 1.4)
    p = sh.on(cx, cz, 1.6)
    gem(0, p[1], cz, 1.6, white2, 1, cyan)
    train(i)


def worldroot_cloak(i):
    moss3, moss4, gold, leaf, glow, barkc = '2b4a2a', '355a33', 'ffc94a', 'a8e060', 'd8ff9a', '5a3a28'
    sh = std(36, wb=32).cut(40, 1)
    hem = lambda f: -6*abs(sin(f*pi*3))
    col = lambda z, k: barkc if z == 40 else (moss4 if k % 2 else moss3)
    drape(sh, moss3, lo=SEAM)
    m = mantle(165, 136)
    drape(m, moss3, n=12)
    tabs(m, 143, 10, 13, lambda k: leaf if k % 2 else moss4, lift=1.0, shape='leaf')
    tabs(m, 151, 9, 11, lambda k: moss4 if k % 2 else '7bbf50', lift=1.8, shape='leaf')
    stripe(sh, [(0, 113), (0, 123)], 3, gold, .8)
    for s in (-1, 1):
        stripe(sh, [(0, 122), (s*8, 129), (s*14, 136)], 1.8, gold, .8)
        stripe(sh, [(s*8, 129), (s*6, 136)], 1.2, gold, .8)
        for x, z in ((s*14, 136), (s*6, 136), (s*17, 131)):
            deco(sh, [(x, z+3), (x+2, z), (x, z-3), (x-2, z)], glow if x*s > 10 else leaf, 1.3)
    for s in (-1, 1):
        stripe(sh, [(s*8, 129), (s*17, 131)], 1.2, gold, .8)
    boss(0, -16.5, 143, 2.6, gold, -1)
    gem(0, -17.9, 143, 1.7, '7be860', -1, glow)
    cape(i)
    rows = drape(sh, col, hi=SEAM, hem=hem)
    stripe(sh, [(0, 113), (0, 60)], 3, gold, .8)
    for path in ([(0, 62), (-7, 52), (-12, 40)], [(0, 62), (7, 52), (12, 40)], [(0, 60), (0, 40)],
                 [(-7, 52), (-16, 46)], [(7, 52), (16, 46)]):
        stripe(sh, path, 1.6, gold, .8)
    p = sh.on(0, 84, 1.3)
    gem(0, p[1], 84, 2, glow, 1, 'ffffff')
    bottom = rows[-1][1]
    for k in (1, 3, 5, 7):
        x, y, z = bottom[k]
        rod((x, y, z+1), (x*1.05, y+1.5, z-6), 1, .6, gold, 4)
        rod((x*1.05, y+1.5, z-6), (x*1.1+(2 if x > 0 else -2), y+2.5, z-10), .6, .1, gold, 4)
    train(i)


def voidglass_shroud(i):
    void, void2, glass, cyan, magenta, pale = '1a1030', '2c1a4a', '3a2a6a', '4af0ff', 'd04ae0', 'b0f8ff'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62),
                (96, 25, 11, 10, 64, .1), (60, 30, 13, 12, 67, .5), (30, 33, 14.5, 13.5, 70, 1)])
    hem = seq([0, -18, -4, -26, -8, -14, -30, -10, -22, -2, -20, -6, 0])
    col = lambda z, k: void2 if k in (0, 1, 10, 11) else (glass if k in (4, 7) else void)
    drape(sh, col, n=12, lo=SEAM)
    m = mantle(160, 132)
    drape(m, lambda z, k: void2 if k % 2 else void, n=12)
    for s in (-1, 1):
        for base, tip, r in [((16, 8, 150), (22, 16, 174), 2.4), ((21, 5, 148), (33, 9, 168), 2.6),
                             ((25, 1, 145), (40, 2, 158), 2.2), ((12, 11, 149), (14, 19, 168), 1.8)]:
            bx, by, bz = base
            tx, ty, tz = tip
            mid = (bx+(tx-bx)*.7, by+(ty-by)*.7, bz+(tz-bz)*.7)
            rod((s*bx, by, bz), (s*mid[0], mid[1], mid[2]), r, r*.6, glass, 4)
            rod((s*mid[0], mid[1], mid[2]), (s*tx, ty, tz), r*.6, .1, cyan, 4)
    stripe(sh, [(-3, 113), (-5, 120), (-2, 126), (-6, 134)], 1, cyan, .7)
    boss(0, -16.5, 143, 2.4, glass, -1)
    gem(0, -18, 143, 2, magenta, -1, 'ff9af0')
    cape(i)
    drape(sh, col, n=12, hi=SEAM, hem=hem)
    for path in ([(-3, 113), (-1, 104), (-6, 94), (-3, 84), (-8, 72), (-5, 60), (-10, 46)],
                 [(9, 108), (6, 98), (11, 86), (8, 74), (14, 62), (12, 52)],
                 [(-14, 96), (-17, 84), (-14, 74), (-19, 62)]):
        stripe(sh, path, 1, cyan, .7)
    p = sh.on(0, 92, 1.3)
    gem(0, p[1], 92, 1.8, magenta, 1, 'ff9af0')
    train(i)


def sunforged_mantle(i):
    white2, cream, gold, dgold, amber, lum = 'f4ecd8', 'e0d4b4', 'ffc94a', 'd08a2a', 'ff9a20', 'fff2b0'
    sh = std(48, wb=32).cut(51, 1)
    col = lambda z, k: gold if z == 51 else (cream if k % 2 else white2)
    drape(sh, lambda z, k: cream if k % 2 else white2, lo=SEAM)
    m = mantle(160, 136).cut(138)
    drape(m, lambda z, k: gold if z == 138 else white2, n=14)
    for s in (-1, 1):
        loft([(135, 9.5, 10.5, s*23, 0), (141, 9, 10, s*23.5, 0), (146, 6.5, 7.5, s*23, 0), (148.5, 2, 2.5, s*22.5, 0)],
             [gold, dgold, gold], 8)
        for k in range(6):
            a = radians(8+k*11)
            length = 24 if k % 2 else 18
            base = (s*24, 11, 147)
            tip = (s*(24+length*cos(a)), 12, 147+length*sin(a))
            blade(base, tip, 2.3, [dgold, gold, lum] if k % 2 else [gold, gold, lum])
    boss(0, -18.5, 143, 2.8, gold, -1)
    gem(0, -20, 143, 1.9, amber, -1, lum)
    cape(i)
    rows = drape(sh, col, hi=SEAM)
    tabs(sh, 48.5, 7, 10, lambda k: gold if k % 2 else dgold, lift=.4, shape='point')
    cx, cz = 0, 86
    disc(sh, cx, cz, 5, gold, 1.3, 10)
    for k in range(12):
        a = 2*pi*k/12
        r1 = 12 if k % 2 else 9.5
        deco(sh, [(cx+5.2*cos(a-.2), cz+5.2*sin(a-.2)), (cx+r1*cos(a), cz+r1*sin(a)),
                  (cx+5.2*cos(a+.2), cz+5.2*sin(a+.2))], gold if k % 2 else dgold, 1.2)
    p = sh.on(cx, cz, 1.4)
    gem(0, p[1], cz, 2.2, amber, 1, lum)
    train(i)


def wyrmscale_cloak(i):
    em, em2, dark, gold, ember, bone = '1d5a3e', '2a7a50', '0f3326', 'd8b04a', 'ff6a2a', 'e8d8b0'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 23, 10, 8, 62),
                (96, 25, 10.5, 10, 64, .15), (56, 32, 14, 13, 70, 1)])
    hem = lambda f: -26*(1-abs(2*f-1))**1.3
    drape(sh, dark, lo=SEAM)
    m = mantle(160, 132)
    drape(m, dark, n=12)
    for r, (z, n) in enumerate([(156, 9), (150, 11), (144, 12), (138, 12)]):
        tabs(m, z, 8, n, lambda k, r=r: em2 if (k+r) % 2 else em, lift=.6+(4-r)*.5, shape='round')
    for r, (z, n) in enumerate([(132, 8), (124, 9), (116, 8)]):
        tabs(sh, z, 9, n, lambda k, r=r: em2 if (k+r) % 2 else em, lift=.4+(3-r)*.3, shape='round', f0=.06, f1=.94)
    for s in (-1, 1):
        pts = [(s*20, 4, 148), (s*27, 9, 157), (s*32, 15, 162), (s*34, 21, 163)]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            rod(a, b, [2.4, 1.7, 1][k], [1.7, 1, .1][k], bone if k < 2 else gold, 5)
    boss(0, -16.5, 143, 2.6, gold, -1)
    gem(0, -18, 143, 1.8, ember, -1, 'ffc080')
    cape(i)
    drape(sh, lambda z, k: dark if k in (0, 7) else em, hi=SEAM, hem=hem)
    for r, (z, n, sp) in enumerate([(111, 8, .04), (101, 9, .04), (91, 8, .06), (81, 9, .1), (71, 8, .16), (61, 7, .24), (51, 5, .34)]):
        tabs(sh, z, 11, n, lambda k, r=r: (gold if r == 6 else em2) if (k+r) % 2 else em, lift=.4+(7-r)*.17,
             shape='round', f0=sp, f1=1-sp)
    for k, z in enumerate((92, 80, 68, 56, 44)):
        y = sh.on(0, z, 3.0)[1]
        quad([(0, y-2.5, z+5), (0, y+4.5-k*.4, z-3), (0, y-2.5, z-4)], gold if k % 2 else ember)
    p = sh.on(0, 94, 2)
    gem(0, p[1], 94, 1.6, ember, 1, 'ffc080')
    train(i)


def moonveil(i):
    silver, silver2, lav, lav2, indigo, lum, cyan = 'dfe4f0', 'c8cfe2', 'a8a0d0', '8f86c0', '3a3a6a', 'e8fbff', '9ff0ff'
    sh = Shell([(148, 21, 11, 1.5, 60), (130, 23, 10, 4.5, 62), (113, 24, 10, 8, 63), (96, 26, 11, 10, 65),
                (50, 34, 15, 14, 72, .7), (20, 38, 18, 17, 76, 1), (16, 38.2, 18.1, 17.1, 76, 1)])
    hem = ROUND(6)
    col = lambda z, k: indigo if z == 20 else (silver2 if k % 2 else silver)
    drape(sh, col, n=12, lo=SEAM)
    m = mantle(160, 134).cut(136)
    drape(m, lambda z, k: lav2 if z == 136 else lav, n=14)
    for s in (-1, 1):
        pts = [(s*14, 9, 149), (s*21, 11, 156), (s*25, 12, 164), (s*24, 12, 172), (s*20, 11, 177)]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            rod(a, b, [1.6, 2, 1.6, 1][k], [2, 1.6, 1, .1][k], silver if k < 3 else cyan, 5)
    boss(0, -16, 143, 2.4, silver, -1)
    gem(0, -17.4, 143, 1.6, cyan, -1, lum)
    cape(i)
    drape(sh, col, n=12, hi=SEAM, hem=hem)
    veil = Shell(sh.L[2:4]+[(70, 30, 13, 12.2, 68, 1)])
    drape(veil, lambda z, k: lav2 if k % 2 else lav, n=12, lift=1.0, hem=lambda f: 6*abs(sin(f*pi*4)))
    cz, R = 85, 9
    arc = [radians(d) for d in range(50, 311, 26)]
    for k in range(len(arc)-1):
        pts = []
        for a, u in ((arc[k], k), (arc[k+1], k+1)):
            pts.append((R*cos(a), cz+R*sin(a)))
        for a, u in ((arc[k+1], k+1), (arc[k], k)):
            r = R-5*sin(pi*u/(len(arc)-1))
            pts.append((r*cos(a), cz+r*sin(a)))
        deco(veil, pts, lum, 1.8)
    for k, x in enumerate((-20, -10, 0, 10, 20)):
        disc(sh, x, 34-(abs(x)*.2), 2 if k != 2 else 2.6, lum if k == 2 else cyan, 1.0, 8)
    train(i)


ITEMS = [wool_shawl, road_cloak, patched_mantle, oilskin_cape, striped_wrap, fleece_mantle, scout_capelet, ragged_shroud,
         leafhem_cloak, mariner_cape, ashen_halfcape, owlfeather_mantle, banner_cape, wolfpelt_cloak, pilgrim_cape, thornvine_cloak,
         scaleguard_mantle, regal_mantle, dune_wrap, duskwing_cloak, stormcaller_cape, lionmane_mantle, arcanist_mantle, warden_cloak,
         emberwing_mantle, aurora_cloak, frostcrown_mantle, worldroot_cloak, voidglass_shroud, sunforged_mantle, wyrmscale_cloak, moonveil]
for index, build in enumerate(ITEMS, 4):
    build(index)
