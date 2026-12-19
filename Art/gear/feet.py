# Feet slot: 32 boots, shoes, greaves and sabatons (items 3-34).
# Runs inside a copy of hero.py's globals. Each item is a Boot{i} shin piece (ankle z=-92 up to
# the knee z=-46, leg-local) and a Foot{i} piece (sole z=-101 up to the ankle z=-88), built in the
# same frames as Boot0/Foot0. Angles are degrees around the leg: 0 front (-Y), 90 outer (+X).
from math import sin, cos, tau, radians, pi
from mathutils import Vector

V = lambda *a: Vector(a)
PANTS = '342c36'
LEG = {}
TRIS = {}
ITEMS = []


def ax(z):
    # Shin centre line of Boot0: x=3 at the ankle, easing to x=1 below the knee.
    if z <= -87:
        return 3.0
    if z >= -65:
        return 1.0
    return 3 - 2*(z+87)/22


def ring(z, w, d, x=0, y=0, toe=0, flute=0, n=7):
    out = []
    for i in range(n):
        s, c = sin(tau*i/n), cos(tau*i/n)
        f = 1 - flute*(i % 2)
        out.append((x + w*f*s, y - d*f*c*(1 + toe*max(0, c)**3), z))
    return out


def shape(rings, palette, n=7):
    last = None
    for j, r in enumerate(rings):
        cur = ring(*r, n=n)
        if last:
            bridge(last, cur, palette[min(j-1, len(palette)-1)])
        else:
            poly(cur[::-1], palette[0])
        last = cur
    poly(last, palette[-1])


def shin(rings, palette, n=7):
    full = []
    for z, w, d, *rest in rings:
        full.append((z, w, d, ax(z), rest[0] if rest else 0, 0, rest[1] if len(rest) > 1 else 0))
    LEG['shin'] = (full, n)
    shape(full, palette, n)


def foot(rings, palette, n=7):
    full = [tuple(r) + (0,)*(7-len(r)) for r in rings]
    LEG['foot'] = (full, n)
    shape(full, palette, n)


def ring_at(z, src='shin'):
    rs = LEG[src][0]
    if z <= rs[0][0]:
        r = rs[0]
    elif z >= rs[-1][0]:
        r = rs[-1]
    else:
        for a, b in zip(rs, rs[1:]):
            if a[0] <= z <= b[0] and b[0] > a[0]:
                t = (z-a[0])/(b[0]-a[0])
                r = tuple(p+(q-p)*t for p, q in zip(a, b))
                break
    return (z,) + tuple(r[1:])


def on(z, a, k=1.0, src='shin'):
    _, w, d, x, y, toe, fl = ring_at(z, src)
    s, c = sin(radians(a)), cos(radians(a))
    return V(x + w*k*s, y - d*k*c*(1 + toe*max(0, c)**3), z)


def out(a, up=0):
    return V(sin(radians(a)), -cos(radians(a)), up)


def band(z0, z1, color, k=1.06, src='shin', top=None):
    rows = []
    for z in (z0, z1):
        r = ring_at(z, src)
        rows.append((z, r[1]*k, r[2]*k) + r[3:])
    shape(rows, [color, top or color], LEG[src][1])


def shell(z0, z1, a0, a1, color, k=1.15, t=.6, rows=2, cols=4, src='shin', ridge=0, rim=None):
    mid, half = (a0+a1)/2, (a1-a0)/2

    def kk(a):
        return k + ridge*(1-abs(a-mid)/half)
    outer, inner = [], []
    for j in range(rows+1):
        z = z0+(z1-z0)*j/rows
        r = ring_at(z, src)
        rad = (r[1]+r[2])/2
        angles = [a0+(a1-a0)*i/cols for i in range(cols+1)]
        outer.append([on(z, a, kk(a), src) for a in angles])
        inner.append([on(z, a, kk(a)-t/rad, src) for a in angles])
    for j in range(rows):
        for i in range(cols):
            poly((outer[j][i], outer[j][i+1], outer[j+1][i+1], outer[j+1][i]), color)
            poly((inner[j+1][i], inner[j+1][i+1], inner[j][i+1], inner[j][i]), color)
    for j in (0, rows):
        for i in range(cols):
            patch((outer[j][i], outer[j][i+1], inner[j][i+1], inner[j][i]), rim or color)
    for i in (0, cols):
        for j in range(rows):
            patch((outer[j][i], outer[j+1][i], inner[j+1][i], inner[j][i]), rim or color)


def tube(a, b, rings, palette, n=6, ref=(0, 0, 1)):
    a, b = Vector(a), Vector(b)
    axis = b-a
    w = axis.normalized()
    r = Vector(ref)
    r = r - w*r.dot(w)
    if r.length < 1e-3:
        r = w.orthogonal()
    v = -r.normalized()
    u = v.cross(w)
    last = None
    for j, (t, rw, rd, *o) in enumerate(rings):
        ox, oy = o or (0, 0)
        c = a + axis*t + u*ox + v*oy
        cur = [c + u*rw*sin(tau*i/n) - v*rd*cos(tau*i/n) for i in range(n)]
        if last:
            bridge(last, cur, palette[min(j-1, len(palette)-1)])
        else:
            poly(cur[::-1], palette[0])
        last = cur
    poly(last, palette[-1])


def cone(a, b, r, color, n=4, ref=(0, 0, 1), tip=None):
    tube(a, b, [(0, r, r), (1, .06, .06)], [color, tip or color], n, ref)


def chain(points, radii, colors, n=5):
    for i in range(len(points)-1):
        rod(Vector(points[i]), Vector(points[i+1]), radii[i], radii[i+1], colors[min(i, len(colors)-1)], n)


def gem(p, d, r, color, shine=None, n=6):
    d = Vector(d).normalized()
    p = Vector(p)
    tube(p-d*r*.3, p+d*r*.8, [(0, r*.55, r*.55), (.4, r, r), (1, r*.5, r*.5)],
         [color, color, shine or color], n, (0, 0, 1) if abs(d.z) < .9 else (0, -1, 0))


def strip(p, q, wd, color, normal):
    p, q = Vector(p), Vector(q)
    side = (q-p).cross(Vector(normal)).normalized()*wd/2
    patch((p-side, p+side, q+side, q-side), color)


def leaf(base, tip, wd, color, normal, mid=.45):
    base, tip = Vector(base), Vector(tip)
    m = base+(tip-base)*mid
    side = (tip-base).cross(Vector(normal)).normalized()*wd/2
    patch((base, m+side, tip, m-side), color)


def star(c, r, normal, color, points=4, inner=.38, up=(0, 0, 1)):
    nrm = Vector(normal).normalized()
    u = Vector(up) - nrm*nrm.dot(Vector(up))
    u.normalize()
    v = nrm.cross(u)
    c = Vector(c)
    patch([c + (u*cos(tau*i/(2*points)) + v*sin(tau*i/(2*points)))*(r if i % 2 == 0 else r*inner)
           for i in range(2*points)], color)


def spiral(z0, z1, a0, turns, k, color, wd=.9, step=2.0, src='shin'):
    count = max(2, int(abs(z1-z0)/step))
    pts = [on(z0+(z1-z0)*i/count, a0+360*turns*i/count, k, src) for i in range(count+1)]
    for p, q in zip(pts, pts[1:]):
        mid = (p+q)/2
        strip(p, q, wd, color, out(math.degrees(math.atan2(mid.x-ax(mid.z), -mid.y))))
    return pts


def lames(spans, color, edge, a=85, k0=1.08, dk=.025, src='foot'):
    for j, (z0, z1) in enumerate(spans):
        k = k0+dk*j
        shell(z0, z1, -a, a, color, k, .45, 1, 6, src)
        if edge:
            shell(z1-.55, z1, -a, a, edge, k+.03, .35, 1, 6, src)


def finish(kind):
    name = kind+str(ITEMS_INDEX[0])
    TRIS[name] = sum(len(f)-2 for f in faces)
    if TRIS[name] > 1200:
        print('WARNING', name, 'has', TRIS[name], 'triangles')
    if kind == 'Boot':
        part(name, 53, 11, show=False)
    else:
        part(name, 11, 11, show=False)


ITEMS_INDEX = [0]
B = lambda: finish('Boot')
F = lambda: finish('Foot')


def item(fn):
    ITEMS.append(fn)
    return fn


STD = [(-101, 5.6, 10, 5, -4), (-99.4, 5.7, 10, 5, -4), (-96, 5, 9, 4, -3), (-90, 3.8, 4.6, 3, 0), (-88, 3.7, 4.5, 3, 0)]


def plain_foot(sole, upper, toe=0, wide=1.0, top=None):
    rings = [(-101, 5.6*wide, 10.1, 5, -4, toe), (-99.4, 5.7*wide, 10.1, 5, -4, toe),
             (-96, 5*wide, 9, 4, -3, toe*.85), (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)]
    foot(rings, [sole, upper, upper, upper, top or upper])


# ---------------------------------------------------------------- Common
@item
def linen_wraps():
    lin, lin2 = 'cdb894', 'a28a69'
    rings, pal = [], []
    z = -92.0
    while z < -62:
        t = (z+92)/30
        w, d = 3.9+t, 4.7+.6*t
        rings += [(z, w, d), (z+1.9, w*1.09, d*1.08)]
        pal += [lin, lin2]
        z += 3.4
    rings += [(-61, 4.95, 5.35), (-46, 5.2, 5.4)]
    pal += [PANTS, PANTS]
    shin(rings, pal)
    knot = on(-62.6, 95, 1.14)
    box(knot.x, knot.y, knot.z, 1.2, 1.4, 1.4, lin2)
    rod(knot, knot+V(1.0, .3, -5.5), .5, .3, lin2, 4)
    rod(knot, knot+V(2.0, 1.4, -4.4), .5, .3, lin, 4)
    B()
    foot([(-101, 5.4, 9.8, 5, -4), (-100, 5.5, 9.8, 5, -4), (-96, 4.9, 8.7, 4, -3),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], [ink, hide, hide, lin, lin])
    band(-95.6, -94.3, lin, 1.07, 'foot')
    band(-93.2, -92, lin2, 1.08, 'foot')
    F()


@item
def oak_clogs():
    wool = 'b7a58a'
    shin([(-92, 4.0, 4.8), (-80, 4.4, 5.0), (-66, 4.9, 5.3), (-58.5, 5.0, 5.3), (-58.5, 5.7, 6.0),
          (-53, 5.8, 6.1), (-53, 5.0, 5.3), (-46, 5.2, 5.4)],
         [wool, wool, wool, fern, sage, fern, PANTS, PANTS])
    for z in (-86, -79, -72, -65):
        band(z, z+.8, '9c8b71', 1.03)
    knot = on(-55.5, 100, 1.06)
    rod(knot, knot+V(1.2, .8, -4.5), .55, .3, sage, 4)
    rod(knot, knot+V(.4, 1.6, -3.8), .55, .3, sage, 4)
    B()
    foot([(-101, 6, 10.6, 5, -4.4, .12), (-98.5, 6.1, 10.8, 5, -4.4, .12), (-95, 5.5, 9.4, 4.5, -3.4, .1),
          (-92.8, 4.9, 7, 3.8, -1.8, .05), (-92.8, 4.2, 5.6, 3.4, -.8), (-90.5, 4.1, 5.1, 3.2, -.4),
          (-88, 3.9, 4.8, 3, 0)],
         ['5a3426', '93583b', '864c38', '6d4036', wool, wool, wool], 6)
    band(-97.6, -97, '5a3426', 1.025, 'foot')
    F()


@item
def fur_boots():
    fur, fur2 = 'dccfb8', 'b9a98f'
    shin([(-92, 4.6, 5.4), (-80, 5.0, 5.6), (-71, 5.4, 5.8), (-71, 6.4, 6.8), (-66, 7.4, 7.6),
          (-61, 6.6, 7.0), (-61, 4.95, 5.35), (-46, 5.2, 5.4)],
         [bark, bark, fur2, fur, fur, fur2, PANTS, PANTS])
    for a in range(0, 360, 40):
        patch([on(-70.6, a-15), on(-70.6, a+15), on(-74.5, a+4, 1.13)], fur if a % 80 else fur2)
        patch([on(-61.4, a+5), on(-61.4, a+35), on(-58.5, a+20, .92)], fur)
    strip(on(-90, 0, 1.05), on(-72, 0, 1.08), .5, hide, (0, -1, 0))
    B()
    foot([(-101, 6.1, 10.4, 5, -3.8), (-99, 6.2, 10.4, 5, -3.8), (-95, 5.6, 9, 4, -2.4),
          (-90, 4.7, 5.6, 3, 0), (-88, 4.6, 5.5, 3, 0)], [ink, bark, bark, bark, bark])
    band(-97.4, -96.8, hide, 1.03, 'foot')
    F()


@item
def ironcap_boots():
    brown, collar = '9a6440', '5e3424'
    shin([(-92, 4.4, 5.2), (-78, 4.7, 5.4), (-78, 5.3, 6.0), (-75.5, 5.3, 6.0), (-75.5, 4.5, 5.0),
          (-46, 5.2, 5.4)], [brown, collar, collar, ink, PANTS, PANTS])
    patch([on(-79, -26, 1.06), on(-79, 26, 1.06), on(-73.2, 22, 1.22), on(-73.2, -22, 1.22)], brown)
    for j in range(4):
        z0, z1 = -90.5+j*2.8, -87.7+j*2.8
        strip(on(z0, -32, 1.07), on(z1, 32, 1.07), .6, 'd9c7a3', (0, -1, 0))
        strip(on(z0, 32, 1.07), on(z1, -32, 1.07), .6, 'd9c7a3', (0, -1, 0))
    B()
    foot([(-101, 5.9, 10.3, 5, -4), (-99.2, 5.9, 10.3, 5, -4), (-96, 5.2, 9.1, 4, -3),
          (-90, 4.2, 5.0, 3, 0), (-88, 4.1, 4.9, 3, 0)], ['2a2228', brown, brown, brown, brown])
    shell(-99.2, -96.2, -78, 78, '5d6270', 1.07, .5, 1, 4, 'foot')
    F()


@item
def fringed_moccasins():
    buck, fringe = 'b4824f', 'dcb383'
    shin([(-92, 4.1, 4.9), (-80, 4.5, 5.1), (-64, 5.0, 5.4), (-52.5, 5.2, 5.5), (-51, 5.35, 5.65),
          (-46, 5.3, 5.5)], [buck, buck, buck, hide, buck, buck])
    for z in range(-89, -53, 3):
        root = on(z, 92)
        patch([on(z-.6, 88), on(z+.8, 94), root+V(2.8, .6, -1.8)], fringe)
    B()
    foot([(-101, 5.5, 9.9, 5, -4), (-100, 5.6, 9.9, 5, -4), (-96, 5.0, 8.8, 4, -3), (-91.5, 4.3, 5.4, 3, -.3),
          (-91.5, 5.0, 6.3, 3, -.3), (-88.6, 5.2, 6.4, 3, 0), (-88.6, 4.2, 5.0, 3, 0)],
         ['8d5c33', 'c4935f', 'c4935f', buck, buck, fringe, buck])
    for a in range(-60, 61, 30):
        patch([on(-91.4, a-8, 1.0, 'foot'), on(-91.4, a+8, 1.0, 'foot'), on(-93.5, a, 1.08, 'foot')], fringe)
    band(-97.3, -96.7, '8d5c33', 1.03, 'foot')
    F()


@item
def riding_boots():
    dk = '2e2228'
    shin([(-92, 4.0, 4.8), (-80, 4.3, 4.9), (-66, 4.9, 5.3), (-52, 5.4, 5.6), (-47, 5.7, 5.9),
          (-47, 6.0, 6.2), (-45.5, 6.0, 6.2), (-45.5, 5.3, 5.5)],
         [dk, dk, dk, dk, bark, bark, '1d161c', '1d161c'])
    patch([on(-47, -42), on(-47, 42), on(-41.5, 26, 1.2), on(-40.5, 0, 1.24), on(-41.5, -26, 1.2)], dk)
    band(-57, -55.6, ink, 1.05)
    p = on(-56.3, 92, 1.08)
    box(p.x, p.y, p.z, .6, 1.6, 2, '6f7480')
    B()
    foot([(-101, 5.3, 10.2, 5, -4.2, .18), (-99.6, 5.3, 10.2, 5, -4.2, .18), (-96, 4.6, 8.8, 4, -3, .15),
          (-90, 3.8, 4.6, 3, 0), (-88, 3.8, 4.6, 3, 0)], [ink, dk, dk, dk, dk])
    box(5, 3.9, -99.6, 5, 4.4, 2.8, ink)
    F()


@item
def quilted_gaiters():
    rings, pal = [], []
    z = -92
    for j in range(6):
        t = (z+92)/36
        w, d = 4.6+.6*t, 5.4+.4*t
        rings += [(z, w, d), (z+3, w*1.1, d*1.09)]
        pal += [sage, fern]
        z += 6
    rings += [(-56, 5.4, 5.9), (-54.5, 5.4, 5.9), (-54.5, 4.9, 5.3), (-46, 5.2, 5.4)]
    pal += [ink, ink, ink, PANTS, PANTS]
    shin(rings, pal)
    for z in (-87, -81, -75, -69, -63):
        p = on(z, 98, 1.12)
        box(p.x, p.y, p.z, .9, 1.1, 1.1, 'c9a46a')
    B()
    plain_foot(ink, bark)
    shell(-97.6, -90.4, -88, 88, sage, 1.1, .5, 2, 6, 'foot')
    F()


@item
def hobnail_boots():
    leather, lining = '5a3a2c', 'b08a5e'
    shin([(-92, 4.3, 5.1), (-80, 4.6, 5.2), (-67, 4.9, 5.4), (-67, 5.6, 6.1), (-61, 5.8, 6.3),
          (-61, 5.0, 5.4), (-46, 5.2, 5.4)], [leather, leather, '8f6c47', lining, '8f6c47', PANTS, PANTS])
    band(-86, -84.6, ink, 1.06)
    p = on(-85.3, 92, 1.1)
    box(p.x, p.y, p.z, .7, 1.6, 1.8, '8c929c')
    B()
    foot([(-101, 5.8, 10.2, 5, -4), (-99.4, 5.8, 10.2, 5, -4), (-96, 5.2, 9.1, 4, -3),
          (-90, 4.0, 4.8, 3, 0), (-88, 3.9, 4.7, 3, 0)], ['3a3440', leather, leather, leather, leather])
    for a in range(0, 360, 30):
        p = on(-100.2, a, 1.02, 'foot')
        box(p.x, p.y, p.z, .8, .8, .8, '9aa0aa')
    F()


# ---------------------------------------------------------------- Rare
@item
def greenwood_striders():
    accent = 'a9cf54'
    shin([(-92, 4.1, 4.9), (-78, 4.5, 5.1), (-64, 4.9, 5.3), (-58, 5.0, 5.3), (-58, 5.9, 6.2),
          (-49, 6.3, 6.5), (-49, 5.3, 5.5), (-47.5, 5.3, 5.5)],
         [pine, pine, pine, fern, fern, '0d2224', '0d2224', '0d2224'])
    for z in (-85, -75, -65.5):
        band(z, z+1.4, hide, 1.07)
        p = on(z+.7, 92, 1.12)
        box(p.x, p.y, p.z, .7, 1.7, 2, brass)
    for a in range(-165, 180, 30):
        leaf(on(-57.8, a, 1.02), on(-61.8, a, 1.26), 2.6, accent if a % 60 == 15 else fern, out(a))
    leaf(on(-56, 0, 1.06), on(-50, 0, 1.08), 3, accent, (0, -1, 0))
    strip(on(-55.6, 0, 1.08), on(-50.6, 0, 1.1), .3, pine, (0, -1, 0))
    B()
    foot([(-101, 5.5, 10.1, 5, -4, .12), (-99.4, 5.5, 10.1, 5, -4, .12), (-96, 4.9, 8.9, 4, -3, .1),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], [ink, pine, pine, pine, pine])
    shell(-99.4, -96.4, -70, 70, fern, 1.06, .45, 1, 4, 'foot')
    F()


@item
def courier_laceups():
    shin([(-92, 4.2, 5.0), (-76, 4.6, 5.2), (-62, 5.0, 5.5), (-62, 5.6, 6.1), (-59, 5.6, 6.1),
          (-59, 4.9, 5.3), (-46, 5.2, 5.4)], [lake, lake, night, night, night, PANTS, PANTS])
    patch([on(-63, -24, 1.08), on(-63, 24, 1.08), on(-55.5, 19, 1.26), on(-55.5, -19, 1.26)], blue)
    patch([on(-60, 165, 1.0), on(-60, 195, 1.0), on(-56, 192, 1.14), on(-56, 168, 1.14)], night)
    for j in range(6):
        z0, z1 = -90+j*4.4, -85.6+j*4.4
        strip(on(z0, -30, 1.07), on(z1, 30, 1.07), .55, honey, (0, -1, 0))
        strip(on(z0, 30, 1.07), on(z1, -30, 1.07), .55, honey, (0, -1, 0))
        for s in (-1, 1):
            p = on(z0, 33*s, 1.06)
            box(p.x, p.y, p.z, .75, .75, .75, brass)
    B()
    foot([(-101, 5.4, 10, 5, -4), (-99.5, 5.4, 10, 5, -4), (-96, 4.8, 8.8, 4, -3),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], [ink, lake, lake, lake, lake])
    shell(-99.5, -96.2, -80, 80, night, 1.06, .45, 1, 4, 'foot')
    shell(-99.5, -93, 125, 235, night, 1.06, .45, 1, 3, 'foot')
    band(-100.2, -99.5, honey, 1.02, 'foot')
    F()


@item
def ribbon_slippers():
    stocking, ribbon = 'e8dcc8', '8e2f3c'
    shin([(-92, 3.9, 4.7), (-80, 4.3, 4.9), (-65, 4.8, 5.2), (-52, 5.0, 5.3), (-46, 5.2, 5.4)],
         [stocking, stocking, stocking, stocking, stocking])
    spiral(-90, -64, -40, 1.0, 1.07, ribbon, 1.0, 2.2)
    spiral(-90, -64, 40, -1.0, 1.07, ribbon, 1.0, 2.2)
    c = on(-63.2, 0, 1.12)
    patch([c, c+V(-2.8, -.5, 1.4), c+V(-2.9, -.5, -1.1)], ribbon)
    patch([c, c+V(2.8, -.5, 1.4), c+V(2.9, -.5, -1.1)], ribbon)
    strip(c, c+V(-1.3, -.7, -4.6), .8, ribbon, (0, -1, 0))
    strip(c, c+V(1.5, -.7, -4.2), .8, ribbon, (0, -1, 0))
    box(c.x, c.y, c.z, 1.1, 1.0, 1.1, gilt)
    B()
    foot([(-101, 5.0, 9.8, 5, -4, .45), (-100.3, 5.1, 9.9, 5, -4, .45), (-96.6, 4.7, 8.6, 4.2, -3, .4),
          (-96.0, 4.7, 8.6, 4.2, -3, .4), (-96.0, 4.1, 7.2, 3.9, -2.2, .2), (-90, 3.8, 4.6, 3, 0),
          (-88, 3.7, 4.5, 3, 0)], [ink, ribbon, gilt, stocking, stocking, stocking, stocking])
    p = on(-98.2, 0, 1.0, 'foot')
    gem(p+V(0, .4, .6), (0, -.5, 1), .8, gilt)
    F()


@item
def scale_greaves():
    leather, accent = '4e352c', '2f8f8a'
    shin([(-92, 4.2, 5.0), (-76, 4.6, 5.2), (-60, 5.0, 5.5), (-56, 5.1, 5.5), (-56, 5.6, 6.0),
          (-52, 5.7, 6.1), (-52, 5.95, 6.35), (-51, 5.95, 6.35), (-51, 5.0, 5.3), (-46, 5.2, 5.4)],
         [leather, leather, leather, steel, steel, accent, accent, '1d1a22', PANTS, PANTS])
    for row in range(7):
        zt = -57-row*4.2
        for col in range(-3, 4):
            a = col*21+(10 if row % 2 else 0)
            if abs(a) > 66:
                continue
            color = lightsteel if (row+col) % 2 else steel
            patch([on(zt, a-11, 1.1), on(zt, a+11, 1.1), on(zt-3.6, a+9, 1.16), on(zt-5, a, 1.2),
                   on(zt-3.6, a-9, 1.16)], color)
    B()
    plain_foot(ink, leather)
    shell(-99.4, -95.6, -72, 72, steel, 1.07, .5, 1, 4, 'foot')
    shell(-95.8, -91.6, -60, 60, lightsteel, 1.1, .5, 1, 4, 'foot')
    p = on(-93.7, 0, 1.18, 'foot')
    box(p.x, p.y, p.z, 1.0, .8, 1.0, accent)
    F()


@item
def spurred_jackboots():
    jet, cuff = '2b1f27', '6e2430'
    shin([(-92, 4.0, 4.8), (-78, 4.4, 5.0), (-64, 4.9, 5.3), (-56, 5.2, 5.5), (-56, 5.6, 5.9),
          (-50, 7.4, 7.4), (-45, 8.4, 8.2), (-45, 8.7, 8.5), (-44, 8.6, 8.4), (-44, 6.4, 6.4)],
         [jet, jet, jet, gilt, cuff, cuff, gilt, gilt, '1a1218', '1a1218'], 8)
    band(-57.5, -56.2, gilt, 1.06)
    B()
    foot([(-101, 5.4, 10.2, 5, -4.2, .22), (-99.6, 5.4, 10.2, 5, -4.2, .22), (-96, 4.7, 8.8, 4, -3, .18),
          (-90, 3.8, 4.6, 3, 0), (-88, 3.8, 4.6, 3, 0)], [ink, jet, jet, jet, jet])
    box(5, 4.0, -99.6, 5, 4.4, 2.8, ink)
    band(-95.6, -94.4, cuff, 1.07, 'foot')
    p = on(-95, 95, 1.12, 'foot')
    box(p.x, p.y, p.z, .7, 1.6, 1.6, brass)
    heel = V(4.3, 5.9, -97.2)
    for s in (-1, 1):
        rod(on(-97.2, 100*s, 1.04, 'foot'), heel, .35, .35, brass, 4)
    rod(heel, heel+V(0, 4.0, .4), .45, .35, brass, 4)
    star(heel+V(0, 4.6, .45), 1.7, (1, 0, 0), gilt, 6, .4)
    F()


@item
def marsh_waders():
    wade, dark, toggle = '2f5651', '1c302d', 'e0a040'
    shin([(-92, 4.8, 5.6), (-75, 5.4, 6.0), (-58, 5.9, 6.4), (-44, 6.6, 7.0), (-44, 6.9, 7.3),
          (-43, 6.9, 7.3), (-43, 6.0, 6.4)], [wade, wade, wade, dark, dark, dark, dark], 8)
    patch([on(-44.5, -58, 1.04), on(-44.5, 58, 1.04), on(-38, 36, 1.1), on(-37, 0, 1.13),
           on(-38, -36, 1.1)], wade)
    for z in (-72, -49):
        band(z, z+1.5, honey, 1.05)
        p = on(z+.75, 90, 1.12)
        box(p.x, p.y, p.z, 1.1, 1.0, 2.4, toggle)
    B()
    foot([(-101, 6.0, 10.6, 5, -3.8), (-100, 6.1, 10.7, 5, -3.8), (-99.6, 5.8, 10.3, 5, -3.8),
          (-98.8, 6.0, 10.5, 5, -3.8), (-95, 5.4, 9.2, 4, -2.6), (-90, 4.6, 5.6, 3, 0), (-88, 4.6, 5.5, 3, 0)],
         [dark, dark, dark, wade, wade, wade, wade])
    F()


@item
def snow_boots():
    snow, snow2, seam, fur, accent = 'ebe7e0', 'cfd6e2', 'a9b8cc', 'f7f4ee', '4f86c6'
    rings, pal = [], []
    for j in range(4):
        z = -92+j*8
        t = j/4
        w, d = 4.8+.7*t, 5.5+.6*t
        rings += [(z, w, d), (z+2, w*1.17, d*1.15), (z+6, w*1.17, d*1.15)]
        pal += [snow, snow, snow2]
    rings += [(-60, 5.5, 6.1), (-60, 6.6, 7.1), (-55, 7.0, 7.5), (-53, 6.2, 6.7), (-53, 5.0, 5.4), (-46, 5.2, 5.4)]
    pal += [seam, fur, fur, fur, PANTS, PANTS]
    shin(rings, pal, 8)
    for z in (-76.6, -68.6):
        band(z, z+1.4, accent, 1.06)
        p = on(z+.7, 90, 1.12)
        box(p.x, p.y, p.z, .8, 1.6, 1.8, lightsteel)
    B()
    foot([(-101, 6.2, 10.6, 5, -3.6), (-99.6, 6.4, 10.8, 5, -3.6), (-98.6, 6.4, 10.8, 5, -3.6),
          (-95.5, 6.0, 9.6, 4.2, -2.6), (-91, 4.8, 6.0, 3, 0), (-88, 4.6, 5.8, 3, 0)],
         ['5b6e85', '5b6e85', snow, snow, snow, snow], 8)
    shell(-100, -97, -62, 62, '5b6e85', 1.04, .5, 1, 4, 'foot')
    band(-94.6, -93.2, accent, 1.07, 'foot')
    F()


@item
def felt_boots():
    felt, felt2, red = 'e3d6bd', 'c7b89c', 'b0353d'
    shin([(-92, 5.0, 5.8), (-60, 5.5, 6.1), (-50, 5.6, 6.2), (-50, 5.9, 6.5), (-48, 5.9, 6.5),
          (-48, 5.0, 5.4)], [felt, felt, red, red, felt2, felt2], 8)
    for a in range(0, 360, 45):
        patch([on(-53, a, 1.06), on(-56.2, a+11, 1.06), on(-59.4, a, 1.06), on(-56.2, a-11, 1.06)], red)
        patch([on(-55.2, a, 1.08), on(-56.2, a+4, 1.08), on(-57.2, a, 1.08), on(-56.2, a-4, 1.08)], felt)
        patch([on(-62, a+22.5, 1.05), on(-63.2, a+27, 1.05), on(-64.4, a+22.5, 1.05), on(-63.2, a+18, 1.05)], red)
    pts = [on(-67 if i % 2 else -68.6, i*22.5, 1.05) for i in range(17)]
    for p, q in zip(pts, pts[1:]):
        strip(p, q, .55, red, out(math.degrees(math.atan2((p+q).x/2-ax(p.z), -(p+q).y/2))))
    B()
    foot([(-101, 6, 10.4, 5, -3.8), (-97.5, 6.0, 10.4, 4.6, -3.6), (-97.5, 5.6, 9.8, 4.6, -3.6),
          (-94, 5.3, 8.4, 4, -2.5), (-90, 4.9, 6, 3, 0), (-88, 4.8, 5.9, 3, 0)],
         ['2a2430', '2a2430', '3a3440', felt, felt, felt], 8)
    F()


# ---------------------------------------------------------------- Epic
def knee_cop(z, color, rim, stone, r=4.6, depth=3.0, k=1.12, wings=None, n=8):
    c = on(z, 0, k)
    front = V(0, -1, 0)
    tube(c+V(0, .6, 0), c-front*.0+V(0, -.9, 0), [(0, r*1.12, r*1.04), (1, r*1.12, r*1.04)], [rim], n)
    tube(c+V(0, -.8, 0), c+V(0, -.8-depth, 0), [(0, r, r*.92), (.55, r*.86, r*.8), (1, r*.42, r*.4)],
         [color, color, color], n)
    if stone:
        gem(c+V(0, -.8-depth, 0), front, r*.34, stone[0], stone[1])
    if wings:
        for s in (-1, 1):
            span = 1 if s > 0 else .7
            patch([c+V(s*r*.9, -.4, 1.8), c+V(s*(r+4.2*span), 1.4, 4.2), c+V(s*(r+3.6*span), 1.8, -1.6),
                   c+V(s*r*.9, -.4, -2.2)], wings)
    return c


@item
def silvered_greaves():
    under = '2e2632'
    shin([(-92, 4.1, 4.9), (-80, 4.4, 5.0), (-66, 4.9, 5.3), (-52, 5.2, 5.5), (-48, 5.3, 5.6),
          (-48, 5.6, 5.9), (-46, 5.6, 5.9), (-46, 4.8, 5.0)], [under, under, under, under, bark, bark, ink, ink], 8)
    shell(-88, -56.5, -95, 95, lightsteel, 1.18, .7, 4, 6, ridge=.08)
    shell(-57.2, -55.6, -97, 97, gilt, 1.27, .5, 1, 6, ridge=.08)
    shell(-89, -87.4, -97, 97, gilt, 1.27, .5, 1, 6, ridge=.08)
    for z in (-80, -64):
        band(z, z+1.3, hide, 1.06)
    knee_cop(-50, lightsteel, gilt, ('3fc7a8', 'b8fff0'), wings=lightsteel)
    B()
    foot([(-101, 5.4, 10.2, 5, -4, .35), (-99.5, 5.5, 10.2, 5, -4, .35), (-96, 4.8, 8.8, 4, -3, .3),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], [ink, '3a2a2c', '3a2a2c', '3a2a2c', '3a2a2c'])
    lames([(-99.3, -97.4), (-97.8, -95.6), (-96.1, -93.6), (-94.2, -91.4)], lightsteel, gilt, 88)
    F()


@item
def winged_striders():
    feather = 'e8f0f5'
    shin([(-92, 4.0, 4.8), (-80, 4.4, 5.0), (-69, 4.7, 5.1), (-69, 5.3, 5.7), (-64.5, 5.6, 6.0),
          (-64.5, 5.9, 6.3), (-63.4, 5.9, 6.3), (-63.4, 4.85, 5.25), (-46, 5.2, 5.4)],
         [lake, lake, night, night, gilt, gilt, night, PANTS, PANTS], 8)
    band(-84, -82.8, night, 1.05)
    for s in (-1, 1):
        root = on(-66.5, 100*s, 1.08)
        size = 1 if s > 0 else .65
        flat = V(s*.75, .66, 0).normalized()
        normal = V(s*.66, -.75, 0).normalized()
        for j in range(4):
            th = radians(22+j*21)
            d = flat*cos(th)+V(0, 0, sin(th))
            L = (14-j*1.8)*size
            perp = d.cross(normal).normalized()
            tip = root+d*L
            m = root+d*L*.45
            patch([root, m+perp*1.7*size, tip, m-perp*1.3*size],
                  gilt if j == 0 else (lightsteel if j % 2 else feather))
    gem(on(-66.8, 0, 1.1), (0, -1, 0), 1.2, '3d7be6', 'a8d0ff')
    B()
    foot([(-101, 5.2, 10.1, 5, -4, .3), (-99.6, 5.3, 10.1, 5, -4, .3), (-96, 4.7, 8.6, 4, -3, .28),
          (-90, 3.8, 4.6, 3, 0), (-88, 3.7, 4.5, 3, 0)], [ink, lake, lake, lake, lake])
    shell(-99.6, -97.2, -36, 36, gilt, 1.06, .45, 1, 3, 'foot')
    band(-91.6, -90.4, gilt, 1.08, 'foot')
    shell(-99.6, -94.5, 140, 220, night, 1.06, .45, 1, 3, 'foot')
    F()


@item
def briarguard_boots():
    wood, vine, thorn, red = '3b2a24', '4f7a3a', 'd8c8a0', '9c1f3a'
    shin([(-92, 4.2, 5.0), (-76, 4.6, 5.2), (-60, 5.1, 5.5), (-50, 5.5, 5.8), (-50, 6.0, 6.3),
          (-48, 6.0, 6.3), (-48, 5.0, 5.3)], [wood, wood, wood, moss[0], moss[0], '1d1816', '1d1816'], 8)
    pts = [on(-90+i*2.6, -70+i*26, 1.08) for i in range(15)]
    chain(pts, [.6]*15, [vine])
    for i in (2, 6, 10):
        p = pts[i]
        leaf(p, p+V(0, 0, 2.6)+out(-70+i*26)*1.8, 1.6, 'a9cf54', out(-70+i*26))
    for z, a in [(-84, -25), (-77, 30), (-70, -30), (-63, 25), (-56, -20), (-80, 95), (-66, 100), (-73, -95)]:
        cone(on(z, a, .98), on(z+2.8, a, 1.5), .8, thorn, 4)
    for a in (-60, -25, 25, 60, 120, 180, 240):
        base = on(-48.6, a, 1.0)
        cone(base, base+out(a)*2.2+V(0, 0, 4.6 if abs(a) < 90 else 3.4), 1.0, thorn, 4, tip='f4ecd8')
    gem(on(-49, 0, 1.08), (0, -1, 0), 1.3, red, 'e0506a')
    B()
    foot([(-101, 5.4, 10.2, 5, -4, .3), (-99.5, 5.5, 10.2, 5, -4, .3), (-96, 4.8, 8.8, 4, -3, .26),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], [ink, wood, wood, wood, wood])
    p = on(-97.4, 0, .97, 'foot')
    cone(p, p+V(0, -2.2, 3), .9, thorn, 4)
    band(-93.5, -92.4, vine, 1.08, 'foot')
    F()


@item
def duskplate_sabatons():
    plate, dark2, edge, amethyst = '4a4c5e', '3b3d4e', gilt, '9b5de5'
    shin([(-92, 4.2, 5.0), (-78, 4.5, 5.1), (-62, 5.0, 5.4), (-50, 5.3, 5.6), (-47, 5.3, 5.6)],
         [ink, ink, ink, ink, ink], 8)
    shell(-89, -55, -100, 100, plate, 1.17, .7, 4, 6, ridge=.14)
    shell(-86, -58, 112, 248, dark2, 1.1, .6, 3, 4)
    shell(-56, -54.6, -102, 102, edge, 1.25, .5, 1, 6, ridge=.14)
    strip(on(-88.5, 0, 1.33), on(-56, 0, 1.33), .5, edge, (0, -1, 0))
    for s in (-1, 1):
        p = on(-88, 90*s, 1.02)
        tube(p, p+V(s*1.3, 0, 0), [(0, 2.5, 2.5), (1, 1.9, 1.9)], [plate, dark2], 6)
        box(p.x+s*1.4, p.y, p.z, .5, .9, .9, edge)
    c = knee_cop(-50.5, plate, edge, (amethyst, 'd8b8ff'), r=4.2, depth=2.4)
    tube(c+V(0, -.4, 4.4), c+V(0, -2.4, 4.0), [(0, 3.8, 1.2), (1, 3.4, 1.0)], [dark2], 6, (0, -1, 0))
    gem(on(-84.5, 0, 1.34), (0, -1, 0), 1.0, amethyst, 'd8b8ff')
    B()
    foot([(-101, 5.8, 10.4, 5, -4, .2), (-99.5, 5.8, 10.4, 5, -4, .2), (-96, 5.2, 9.2, 4, -3, .15),
          (-90, 4.1, 4.9, 3, 0), (-88, 4.0, 4.8, 3, 0)], [ink, dark2, dark2, dark2, dark2])
    lames([(-99.3, -97.6), (-98.0, -96.0), (-96.4, -94.3), (-94.8, -92.2)], plate, edge, 95, 1.08, .03)
    F()


@item
def sunstep_sandals():
    tan, ruby = 'a86a3a', 'd2283c'
    shin([(-92, 3.9, 4.7), (-80, 4.3, 4.9), (-65, 4.8, 5.2), (-54, 5.0, 5.3), (-46, 5.2, 5.4)],
         [skin, skin, skin, skin, skin])
    for j, z in enumerate(range(-90, -58, 5)):
        band(z, z+1.2, gilt if j % 2 else hide, 1.06)
    band(-57.5, -55, gilt, 1.08)
    shell(-84, -62, -50, 50, gilt, 1.16, .55, 3, 4, ridge=.05)
    shell(-85, -61, -54, 54, honey, 1.13, .4, 1, 4, ridge=.05)
    gem(on(-73, 0, 1.22), (0, -1, 0), 1.6, ruby, 'ff7a8a')
    for a in (-30, 30):
        p = on(-73, a, 1.2)
        box(p.x, p.y, p.z, .8, .8, .8, ivory)
    B()
    foot([(-101, 5.9, 10.5, 5, -4), (-99.4, 5.9, 10.5, 5, -4)], [tan, gilt])
    foot([(-99.4, 5.1, 9.4, 5, -4), (-97.5, 5.0, 9.2, 4.6, -3.6), (-94, 4.4, 7.6, 3.8, -2),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], ['e9a46a', skin, skin, skin, skin])
    band(-98.6, -97.6, gilt, 1.07, 'foot')
    band(-95.6, -94.5, hide, 1.07, 'foot')
    band(-92, -90.9, gilt, 1.07, 'foot')
    p = on(-95, 0, 1.12, 'foot')
    gem(p, (0, -.6, .8), .9, ruby, 'ff7a8a')
    F()


@item
def vizier_slippers():
    silk, silk2, red, jewel = '1f5a63', '2b7480', 'b34c43', '2fd0c0'
    shin([(-92, 4.4, 5.1), (-89, 4.5, 5.2), (-88, 5.6, 6.2, 0, .12), (-80, 7.2, 7.6, 0, .12),
          (-68, 7.6, 8.0, 0, .12), (-57, 6.6, 7.0, 0, .12), (-49, 5.6, 5.9, 0, .1), (-46, 5.3, 5.5)],
         [gilt, gilt, silk, silk2, silk, silk2, silk, silk], 10)
    band(-87.2, -86.2, gilt, 1.0)
    for a in range(0, 360, 36):
        p = on(-86.7, a, 1.0)
        box(p.x, p.y, p.z, .7, .7, .7, red)
    B()
    foot([(-101, 5.2, 9.8, 5, -4, .5), (-100.4, 5.3, 9.9, 5, -4, .5), (-96.5, 4.7, 8.4, 4.2, -3, .45),
          (-94, 4.4, 7.0, 3.8, -2, .3), (-94, 4.0, 6.2, 3.6, -1.6), (-90, 3.8, 4.6, 3, 0)],
         [ink, red, red, gilt, silk, silk])
    band(-100.4, -99.7, gilt, 1.02, 'foot')
    tipx = 5
    chain([(tipx, -17.6, -99.6), (tipx, -20.2, -98.6), (tipx, -21.5, -96.6), (tipx, -21.0, -94.6),
           (tipx, -19.6, -93.8)], [1.4, 1.0, .75, .5, .3], [red, red, gilt, gilt], 5)
    gem((tipx, -19.4, -93.8), (0, .4, 1), .55, gilt)
    gem(on(-95.4, 0, 1.06, 'foot'), (0, -.6, .8), 1.0, jewel, 'b8fff4')
    F()


@item
def tidecrest_boots():
    sea, deep, foam = '1d5a62', '123a40', 'a8e6d6'
    pearl = 'f4efe6'
    shin([(-92, 4.2, 5.0), (-76, 4.6, 5.2), (-60, 5.1, 5.5), (-52, 5.4, 5.7), (-52, 5.8, 6.1),
          (-50.5, 5.8, 6.1), (-50.5, 5.0, 5.3)], [sea, sea, sea, deep, deep, deep, deep], 8)
    for row, (z, k) in enumerate([(-50.8, 1.0), (-52.2, 1.06)]):
        for a in range(0 if row else 18, 360, 36):
            base0, base1 = on(z, a-17, k), on(z, a+17, k)
            tip = on(z, a+14, k+.12)+V(0, 0, 4.2-row*1.4)
            patch([base0, base1, tip], foam if row == 0 else jade)
    pts = [on(-82 + (1.2 if i % 2 else -1.2), i*30, 1.05) for i in range(13)]
    for p, q in zip(pts, pts[1:]):
        strip(p, q, .7, foam, out(math.degrees(math.atan2((p+q).x/2-ax(p.z), -(p+q).y/2))))
    for s, size in ((1, 1), (-1, .55)):
        rays = [on(-76+j*4, 95*s, 1.02) for j in range(4)]
        tips = [r+V(s*(3.2+j*.8)*size, (2.6+j*1.3)*size, (2.2+j*1.6)*size) for j, r in enumerate(rays)]
        for j in range(3):
            patch([rays[j], tips[j], tips[j+1], rays[j+1]], '5fb8b0' if j % 2 else jade)
        for r, t in zip(rays, tips):
            rod(r, t, .35, .15, foam, 4)
    for a in range(-150, 181, 60):
        gem(on(-89.5, a, 1.08), out(a), .65, pearl, 'ffffff')
    gem(on(-55, 0, 1.08), (0, -1, 0), 1.2, '7ef0e0', 'e0fffb')
    B()
    foot([(-101, 5.4, 10.1, 5, -4, .15), (-99.5, 5.5, 10.1, 5, -4, .15), (-96, 4.9, 8.8, 4, -3, .12),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], [deep, sea, sea, sea, sea])
    shell(-99.5, -96.6, -70, 70, jade, 1.06, .45, 1, 4, 'foot')
    for j in range(3):
        b = on(-97+j*2, 180, 1.0, 'foot')
        patch([b+V(0, -.4, -1), b+V(0, 3.4-j*.6, 1.8), b+V(0, -.6, 1.2)], foam if j % 2 else '5fb8b0')
    F()


@item
def rampart_greaves():
    plate, under, rivet = steel, '2a2733', brass
    rings = [(-92, 4.6, 5.2)]
    pal = []
    for j, z in enumerate((-90, -82, -74, -66)):
        r = 5.9+j*.25
        rings += [(z, r*.9, r*.98), (z, r, r*1.08), (z+7.5, r*1.04, r*1.1), (z+7.5, r*.94, r*1.0)]
        pal += [under, plate, lightsteel if j % 2 else plate, plate]
    rings += [(-56, 6.3, 6.6), (-50, 6.0, 6.3), (-50, 5.0, 5.3)]
    pal += [under, under, ink, ink]
    shin(rings, pal, 8)
    for z in (-86, -78, -70, -62):
        for a in (-60, 0, 60):
            p = on(z, a, 1.08)
            box(p.x, p.y, p.z, .9, .9, .9, rivet)
    c = on(-51, 0, 1.1)
    box(c.x, c.y-1.6, c.z, 10, 3.2, 10, plate)
    box(c.x, c.y-3.6, c.z, 5.6, 1.4, 5.6, lightsteel)
    box(c.x, c.y-1.2, c.z+5.6, 11, 4, 1.4, '5a6478')
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(c.x+sx*3.9, c.y-3.4, c.z+sz*3.9, 1, 1, 1, rivet)
    B()
    box(5, -4, -100.2, 12.6, 21, 1.6, under)
    box(5, -4.4, -97.8, 11.6, 19.2, 3.2, plate)
    box(4.4, -1.6, -94.6, 10.2, 13, 3.4, lightsteel)
    box(3.6, .6, -91.2, 9.2, 9.6, 3.6, plate)
    box(5, -14.4, -98.4, 11.2, 1.4, 4.2, lightsteel)
    for x in (1, 5, 9):
        box(x, -15.3, -97.6, .9, .7, .9, rivet)
    F()


# ---------------------------------------------------------------- Legendary
@item
def emberwalk_boots():
    obs, obs2, ember, flare, deep = '1d1a22', '2b2530', 'ff7a2c', 'ffd35a', '8a2a1a'
    shin([(-92, 4.2, 5.0), (-78, 4.6, 5.2), (-62, 5.1, 5.5), (-52, 5.5, 5.8), (-52, 6.0, 6.3),
          (-49, 6.2, 6.5), (-49, 5.0, 5.3)], [obs, obs, obs, deep, deep, '120f14', '120f14'], 8)
    shell(-88, -55, -85, 85, obs2, 1.15, .7, 4, 6, ridge=.06)
    for a0 in (-38, 0, 38):
        pts = [on(-86+i*4, a0+(7 if i % 2 else -7), 1.235 - abs(a0)*.0012) for i in range(8)]
        for p, q in zip(pts, pts[1:]):
            strip(p, q, .75, ember, out(a0))
            strip(p, q, .3, flare, out(a0)*1.0001)
    band(-90.6, -89.4, ember, 1.06)
    for j, a in enumerate(range(0, 360, 40)):
        base = on(-49.4, a, 1.0)
        h = (7.5 if j % 2 == 0 else 5.2) * (1 if abs(((a+180) % 360)-180) < 100 else .7)
        lean = out(a)*2.4
        tube(base, base+lean+V(0, 0, h), [(0, 1.5, 1.1), (.5, 1.0, .8, .4, 0), (1, .08, .08, -.3, 0)],
             [ember, flare], 4, (0, 0, 1) if False else out(a))
    knee_cop(-52.5, obs2, deep, (ember, flare), r=3.8, depth=2.2, k=1.12)
    B()
    foot([(-101, 5.5, 10.3, 5, -4, .3), (-100.2, 5.5, 10.3, 5, -4, .3), (-96, 4.9, 8.9, 4, -3, .25),
          (-90, 4.0, 4.8, 3, 0), (-88, 3.9, 4.7, 3, 0)], [ember, obs, obs, obs, obs])
    shell(-100, -95.8, -75, 75, obs2, 1.06, .5, 1, 4, 'foot')
    for a in (-50, 0, 50):
        p, q = on(-99.6, a+8, 1.1, 'foot'), on(-96.4, a-8, 1.1, 'foot')
        strip(p, q, .55, ember, out(a))
    gem(on(-92.5, 0, 1.1, 'foot'), (0, -.6, .8), .9, ember, flare)
    F()


@item
def starwake_boots():
    mid, mid2, silver, cyan = '161a3a', '232a5c', 'dfe7f2', '5ff2ff'
    shin([(-92, 4.1, 4.9), (-78, 4.5, 5.1), (-62, 5.0, 5.4), (-50, 5.4, 5.7), (-50, 5.8, 6.1),
          (-48.5, 5.8, 6.1), (-48.5, 5.0, 5.3)], [mid2, mid, mid, silver, silver, mid, mid], 8)
    band(-51.2, -50.4, cyan, 1.06)
    band(-90.8, -89.8, silver, 1.07)
    for z, a, r, col in [(-84, -22, 1.5, cyan), (-78, 34, 1.1, 'ffffff'), (-71, -42, 1.2, cyan),
                         (-66, 12, 1.6, 'ffffff'), (-60, -18, 1.0, cyan), (-75, 72, 1.3, cyan),
                         (-62, 58, .9, 'ffffff'), (-81, -72, 1.0, 'ffffff'), (-87, 40, .9, cyan),
                         (-69, 150, 1.2, cyan), (-79, 205, 1.0, 'ffffff')]:
        star(on(z, a, 1.06), r, out(a), col, 4, .32)
    c = on(-51, 0, 1.18)
    steps = 9
    outer = [c+V(5.2*cos(radians(200+i*140/steps)), 0, 5.2*sin(radians(200+i*140/steps))) for i in range(steps+1)]
    for i in range(steps):
        th0, th1 = (max(.35, 2.1*sin(pi*j/steps)) for j in (i, i+1))
        o0, o1 = outer[i], outer[i+1]
        i0 = c+(o0-c)*(1-th0/5.2)
        i1 = c+(o1-c)*(1-th1/5.2)
        patch([o0+V(0, -.4, 0), o1+V(0, -.4, 0), i1+V(0, -.4, 0), i0+V(0, -.4, 0)], silver)
    gem(c+V(0, -.6, -2.6), (0, -1, 0), 1.1, cyan, 'e8ffff')
    B()
    foot([(-101, 5.3, 10.2, 5, -4, .25), (-100.3, 5.3, 10.2, 5, -4, .25), (-96, 4.7, 8.7, 4, -3, .22),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], [cyan, mid, mid2, mid, mid])
    shell(-100.2, -97, -45, 45, silver, 1.06, .45, 1, 3, 'foot')
    heel = on(-95.5, 180, 1.06, 'foot')
    star(heel+V(0, .3, 0), 2.6, (0, 1, 0), silver, 8, .45)
    star(heel+V(0, .5, 0), 1.1, (0, 1, 0), cyan, 4, .4)
    F()


@item
def dawnplate_sabatons():
    gold_, gilt_, pale, ember, padding = gold, gilt, 'ffe29a', 'ff6a2a', ivory
    shin([(-92, 4.2, 5.0), (-78, 4.5, 5.1), (-62, 5.0, 5.4), (-50, 5.3, 5.6), (-47, 5.3, 5.6)],
         [padding]*5, 8)
    shell(-89, -56, -100, 100, gold_, 1.17, .7, 4, 6, ridge=.1)
    shell(-58, -55.4, -102, 102, pale, 1.26, .5, 1, 6, ridge=.1)
    shell(-89.6, -87.6, -102, 102, gilt_, 1.27, .5, 1, 6, ridge=.1)
    for a in (-45, 0, 45):
        strip(on(-86, a*.3, 1.29), on(-60, a, 1.29 - abs(a)*.001), .45, ember, out(a*.6))
    for s in (-1, 1):
        shell(-86, -60, 118*s if s > 0 else -150, 150 if s > 0 else -118, gilt_, 1.12, .5, 2, 2)
    c = on(-50.5, 0, 1.16)
    tube(c+V(0, .4, 0), c+V(0, -1.4, 0), [(0, 4.4, 4.4), (1, 4.2, 4.2)], [gilt_, gold_], 12)
    for i in range(12):
        th = radians(i*30+15)
        L = 8.2 if i % 2 else 6.4
        d = V(cos(th), 0, sin(th))
        side = V(-sin(th), 0, cos(th))
        base = c+V(0, -.9, 0)+d*3.6
        patch([base+side*1.25, base+d*(L-3.4)+V(0, .6, 0), base-side*1.25], pale if i % 2 else gilt_)
    tube(c+V(0, -1.4, 0), c+V(0, -2.2, 0), [(0, 2.6, 2.6), (1, 2.4, 2.4)], ['ff9b3d'], 10)
    gem(c+V(0, -2.2, 0), (0, -1, 0), 1.7, ember, 'ffd08a')
    B()
    foot([(-101, 5.6, 10.4, 5, -4, .38), (-99.8, 5.6, 10.4, 5, -4, .38), (-96, 4.9, 8.9, 4, -3, .32),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], ['7a4a1c', padding, padding, padding, padding])
    lames([(-99.7, -97.8), (-98.2, -96.1), (-96.5, -94.3), (-94.8, -92.0)], gold_, pale, 92, 1.07, .03)
    gem(on(-93.3, 0, 1.22, 'foot'), (0, -.5, .8), 1.0, ember, 'ffd08a')
    shell(-99.7, -95, 135, 225, gilt_, 1.07, .5, 1, 3, 'foot')
    F()


@item
def rimeshard_greaves():
    base, plate, fur, ice, glow = '2a3550', 'a8bec7', 'f2f4f7', 'bff6ff', '5ee8ff'
    shin([(-92, 4.2, 5.0), (-78, 4.6, 5.2), (-62, 5.0, 5.4), (-54, 5.3, 5.6), (-54, 6.6, 7.0),
          (-50, 7.2, 7.5), (-47, 6.6, 6.9), (-47, 5.2, 5.4)], [base, base, base, fur, fur, fur, 'd6dbe3', 'd6dbe3'], 8)
    shell(-88, -56, -90, 90, plate, 1.16, .7, 4, 6, ridge=.09)
    shell(-89, -87.4, -92, 92, 'dff4ff', 1.24, .5, 1, 6, ridge=.09)
    gem(on(-72, 0, 1.25), (0, -1, 0), 1.9, glow, 'ffffff', 6)
    for a in (-35, 35):
        strip(on(-80, a*.4, 1.23), on(-64, a, 1.2), .4, glow, out(a*.5))
    for a, h, lean in [(-50, 11, 2.0), (-15, 14, 1.6), (22, 12.5, 1.8), (58, 10, 2.2), (98, 8, 2.6), (150, 6, 2.0)]:
        b = on(-50.5, a, .92)
        tube(b, b+out(a)*lean+V(0, 0, h), [(0, 1.1, 1.1), (.72, 1.0, 1.0), (1, .08, .08)], [ice, ice, glow], 6, out(a))
    for a in range(0, 360, 30):
        patch([on(-54.2, a-14, 1.0), on(-54.2, a+14, 1.0), on(-56.6, a, 1.06)], fur)
    B()
    foot([(-101, 5.5, 10.2, 5, -4, .2), (-99.6, 5.6, 10.2, 5, -4, .2), (-96, 4.9, 8.9, 4, -3, .18),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], [base, steel, steel, steel, steel])
    lames([(-99.4, -97.4), (-97.8, -95.6)], plate, None, 80, 1.07)
    for a, h in ((-25, 3.6), (8, 4.6), (35, 3.2)):
        b = on(-95.4, a, 1.0, 'foot')
        tube(b, b+V(0, -1.6, h), [(0, .7, .7), (.7, .65, .65), (1, .06, .06)], [ice, ice, glow], 6)
    F()


@item
def rootwoven_boots():
    wood, root, root2, leafc, leafc2, glow, core = '5a3d2a', '6b4a30', '7d5a3a', '4f9a3a', '7cc94a', 'baff5c', 'ffe066'
    shin([(-92, 4.2, 5.0), (-80, 4.5, 5.1), (-64, 5.0, 5.4), (-52, 5.4, 5.7), (-49, 5.5, 5.8), (-49, 4.9, 5.2)],
         [moss[0], wood, wood, wood, '2c1f17', '2c1f17'], 8)
    nodes_ = []
    for r, a0 in enumerate((0, 120, 240)):
        pts = [on(-91+i*3.3, a0+i*24, 1.09) for i in range(13)]
        chain(pts, [1.0-i*.035 for i in range(13)], [root if r % 2 else root2], 5)
        nodes_ += [(pts[4], a0+96), (pts[9], a0+216)]
    for p, a in nodes_:
        nrm = out(a)
        for k in range(5):
            th = tau*k/5
            u = V(0, 0, 1)
            side = nrm.cross(u).normalized()
            d = u*cos(th)+side*sin(th)
            leaf(p+nrm*.9, p+nrm*.9+d*1.9, 1.2, glow, nrm, .5)
        gem(p+nrm*.9, nrm, .55, core)
    for j, a in enumerate(range(0, 360, 40)):
        b = on(-49.6, a, 1.02)
        tip = b+out(a)*3.2+V(0, 0, 7.5 if j % 2 == 0 else 5.8)
        leaf(b, tip, 3.0, leafc if j % 2 else leafc2, out(a))
    B()
    foot([(-101, 5.6, 10.3, 5, -4, .1), (-99.4, 5.6, 10.3, 5, -4, .1), (-96, 5.0, 9, 4, -3, .08),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], ['3b2a1e', wood, wood, wood, wood])
    for a in (-35, 0, 35):
        p = on(-98, a, .96, 'foot')
        d = out(a)
        chain([p, p+d*2.6+V(0, 0, -.6), p+d*4.2+V(0, 0, -2.2)], [.9, .6, .2], [root2], 5)
    gem(on(-93.6, 0, 1.08, 'foot'), (0, -.5, .8), .9, glow, core)
    band(-97, -96, moss[1], 1.04, 'foot')
    F()


@item
def galeborn_boots():
    slate_, plate, silver, gold_, cyan = '2f3447', '414a63', 'c9d3e0', 'ffc94a', '5ff2ff'
    shin([(-92, 4.1, 4.9), (-78, 4.5, 5.1), (-62, 5.0, 5.4), (-50, 5.4, 5.7), (-50, 5.8, 6.1),
          (-48.5, 5.8, 6.1), (-48.5, 5.0, 5.3)], [slate_, slate_, slate_, silver, silver, '1c2030', '1c2030'], 8)
    shell(-88, -56, -75, 75, plate, 1.13, .6, 3, 4, ridge=.05)
    for a0, flip in ((-22, 1), (26, -1)):
        zs = [-86, -79, -76, -68, -65, -58]
        pts = [on(z, a0+(9*flip if i % 2 else -9*flip), 1.2) for i, z in enumerate(zs)]
        for p, q in zip(pts, pts[1:]):
            strip(p, q, 1.1, gold_, out(a0))
            strip(p, q, .4, cyan, out(a0)*1.0)
    for z0, z1, reach in ((-82, -66, 7), (-68, -54, 8.5)):
        b0, b1 = on(z0, 180, .98), on(z1, 180, .98)
        x = (b0.x+b1.x)/2
        fin = [V(x, b0.y, z0), V(x, b1.y, z1), V(x, b1.y+reach, z1+2.5), V(x, b1.y+reach*.55, z1-3)]
        patch(fin, silver)
        strip(fin[1]+V(0, .1, 0), fin[2], .6, cyan, (1, 0, 0))
    band(-51.2, -50.4, cyan, 1.06)
    gem(on(-53, 0, 1.08), (0, -1, 0), 1.3, cyan, 'e8ffff')
    B()
    foot([(-101, 5.4, 10.2, 5, -4, .3), (-100.3, 5.4, 10.2, 5, -4, .3), (-96, 4.8, 8.8, 4, -3, .26),
          (-90, 3.9, 4.7, 3, 0), (-88, 3.8, 4.6, 3, 0)], [cyan, slate_, slate_, slate_, slate_])
    shell(-100.2, -96.6, -70, 70, silver, 1.06, .45, 1, 4, 'foot')
    for s in (-1, 1):
        pts = [on(z, 90*s+a, 1.08, 'foot') for z, a in ((-99.2, -50*s), (-96.6, -20*s), (-97.6, 10*s), (-94.6, 40*s))]
        for p, q in zip(pts, pts[1:]):
            strip(p, q, .6, gold_, out(90*s))
    F()


@item
def cinderwyrm_greaves():
    wine_, wine2, ember, gold_, claw, dark_ = '6e2430', 'c4503f', 'ff7a2c', gilt, 'f2e6c8', '3a1418'
    shin([(-92, 4.2, 5.0), (-78, 4.6, 5.2), (-62, 5.1, 5.5), (-52, 5.4, 5.7), (-52, 5.9, 6.2),
          (-49.5, 5.9, 6.2), (-49.5, 5.0, 5.3)], [wine_, wine_, wine_, gold_, gold_, dark_, dark_], 8)
    for row in range(8):
        zt = -54.5-row*4.2
        for col in range(-5, 6):
            a = col*20+(10 if row % 2 else 0)
            if abs(a) > 105:
                continue
            color = wine2 if (row+col) % 3 else '9c3943'
            patch([on(zt, a-10, 1.08), on(zt, a+10, 1.08), on(zt-4.4, a, 1.18)], color)
    c = knee_cop(-52, '5a1c24', gold_, (ember, 'ffd35a'), r=4.0, depth=2.6, k=1.12)
    for s in (-1, 1):
        chain([c+V(s*3.2, -1.6, 1.6), c+V(s*5.6, -1.0, 4.4), c+V(s*6.6, .4, 8.4), c+V(s*6.0, 2.2, 11.2)],
              [1.2, .9, .55, .12], [claw, claw, gold_], 5)
    B()
    foot([(-101, 5.8, 10.4, 5, -4), (-99.4, 5.8, 10.4, 5, -4), (-96, 5.2, 9.2, 4, -3),
          (-90, 4.0, 4.8, 3, 0), (-88, 3.9, 4.7, 3, 0)], [dark_, wine_, wine_, wine_, wine_])
    for a in (-30, 0, 30):
        b = on(-98.4, a, .97, 'foot')
        d = out(a)
        chain([b, b+d*2.6+V(0, 0, .2), b+d*4.4+V(0, 0, -1.2), b+d*5.0+V(0, 0, -2.4)], [1.0, .8, .45, .08],
              [claw], 5)
    for j in range(3):
        zt = -95.5+j*2
        for a in (-40, 0, 40):
            patch([on(zt, a-18, 1.06, 'foot'), on(zt, a+18, 1.06, 'foot'), on(zt-2.6, a, 1.14, 'foot')],
                  gold_ if j == 1 else wine2)
    hb = on(-97.5, 180, 1.0, 'foot')
    cone(hb, hb+V(0, 3, -1.2), .9, claw, 4)
    F()


@item
def moonveil_boots():
    pale, lav, deep_, silver, cyan = 'd9d4f0', 'b7a9f0', '8f7fd0', 'e3e9f5', '8ff8ff'
    shin([(-92, 3.9, 4.7), (-78, 4.3, 4.9), (-62, 4.8, 5.2), (-50, 5.1, 5.4), (-50, 5.5, 5.8),
          (-48.5, 5.5, 5.8), (-48.5, 4.9, 5.1)], [pale, pale, pale, silver, silver, deep_, deep_], 8)
    for row, (z, k, col) in enumerate([(-76, 1.12, lav), (-80.5, 1.22, 'e9e4ff'), (-84.5, 1.3, deep_)]):
        for a in range(0 if row % 2 else 20, 360, 40):
            leaf(on(z, a, 1.0), on(z-5.5, a+6, k), 3.6, col, out(a))
    for s in (-1, 1):
        a = 92*s
        chain([on(-50.5, a, 1.04), on(-46.5, a+10*s, 1.32), on(-42.5, a+4*s, 1.42), on(-39.6, a-12*s, 1.36)],
              [1.1, .8, .45, .1], [silver, silver, cyan], 6)
    gem(on(-52.5, 0, 1.08), (0, -1, 0), 1.2, cyan, 'ffffff')
    setting = on(-68, 0, 1.08)
    star(setting, 4.2, (0, -1, 0), deep_, 4, .42)
    star(setting+V(0, -.2, 0), 3.0, (0, -1, 0), silver, 4, .4, (1, 0, 1))
    gem(setting+V(0, -.3, 0), (0, -1, 0), 1.2, cyan, 'ffffff')
    for s in (-1, 1):
        strip(on(-74, 40*s, 1.06), on(-62, 40*s, 1.06), .5, silver, out(40*s))
        strip(on(-62, 40*s, 1.06), on(-56, 22*s, 1.06), .5, silver, out(30*s))
    for z in (-79, -60, -56):
        p = on(z, 0, 1.05)
        star(p, .7, (0, -1, 0), cyan, 4, .35)
    B()
    foot([(-101, 5.0, 9.9, 5, -4, .45), (-100.3, 5.1, 9.9, 5, -4, .45), (-96, 4.6, 8.6, 4, -3, .4),
          (-90, 3.8, 4.6, 3, 0), (-88, 3.7, 4.5, 3, 0)], [silver, pale, pale, pale, pale])
    gem(on(-99.2, 0, 1.0, 'foot')+V(0, .6, .9), (0, -.5, 1), .7, 'f4efe6', 'ffffff')
    hb = on(-99, 180, 1.0, 'foot')
    steps = 6
    pts = [hb+V(0, 2.2*sin(pi*i/steps), -1.1+4.2*i/steps) for i in range(steps+1)]
    for p, q in zip(pts, pts[1:]):
        strip(p, q, 1.4, silver, (1, 0, 0))
    gem(on(-94, 180, 1.05, 'foot'), (0, 1, 0), .7, cyan, 'ffffff')
    F()


assert len(ITEMS) == 32, len(ITEMS)
for n, build in enumerate(ITEMS):
    ITEMS_INDEX[0] = 3+n
    build()
