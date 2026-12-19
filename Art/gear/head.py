# Headgear Hood4..Hood35, authored in the pre-transform head space of Hood0/Hood1.
# Indices 4-11 Common, 12-19 Rare, 20-27 Epic, 28-35 Legendary (see Source/Cyradil/Gear/Head.inl).
from math import sin, cos, tau, pi
from mathutils import Vector, Quaternion


def ring(z, rx, rf, rb=None, cy=0, n=12, tilt=0, cx=0, lift=None, grow=None, spin=0):
    """Horizontal ellipse, counter-clockwise from above, a=0 at the front (-y).
    rf/rb are the front/back half depths; tilt shears z by y; lift/grow vary by angle."""
    rb = rf if rb is None else rb
    out = []
    for i in range(n):
        a = tau*(i+spin)/n
        k = grow(a) if grow else 1
        c = -cos(a)
        y = cy + c*(rf if c < 0 else rb)*k
        out.append((cx + rx*sin(a)*k, y, z + tilt*(y-cy) + (lift(a) if lift else 0)))
    return out


def at(a, z, rx, rf, rb=None, cy=0):
    rb = rf if rb is None else rb
    c = -cos(a)
    return (rx*sin(a), cy + c*(rf if c < 0 else rb), z)


def tint(c, k, i):
    if callable(c):
        return c(k, i)
    return c if isinstance(c, str) else c[i % len(c)]


def rib(*cs):
    return lambda k, i: cs[i % len(cs)]


def sweep(rings, cols, apex=None, cap0=True, cap1=True):
    """Bridge rings in order (rings run along the outward-facing direction like loft)."""
    bands = len(rings) - 1 + (apex is not None)
    if not isinstance(cols, list):
        cols = [cols]*bands
    cols = cols + [cols[-1]]*(bands-len(cols))
    if cap0:
        poly(rings[0][::-1], cap0 if isinstance(cap0, str) else tint(cols[0], 0, 0))
    for k in range(1, len(rings)):
        a, b = rings[k-1], rings[k]
        for i in range(len(a)):
            poly((a[i-1], a[i], b[i], b[i-1]), tint(cols[k-1], k-1, i))
    if apex is not None:
        a, k = rings[-1], len(rings)-1
        for i in range(len(a)):
            poly((a[i-1], a[i], tuple(apex)), tint(cols[k], k, i))
    elif cap1:
        poly(rings[-1], cap1 if isinstance(cap1, str) else tint(cols[-1], 0, 0))


def skirt(a, b, cols, closed=True):
    """Double-sided strip between two point rows."""
    for i in (range(len(a)) if closed else range(1, len(a))):
        patch((a[i-1], a[i], b[i], b[i-1]), tint(cols, 0, i))


def dome(z0, h, rx, rf, rb=None, cy=0, n=12, steps=4, cols='888888', tilt=0, lean=0,
         lift=None, grow=None, spin=0, under=True, apex=True):
    """Elliptic dome from z0 up to z0+h; returns surf(a, t, off) -> (point, normal)."""
    rb = rf if rb is None else rb
    rings = []
    for k in range(steps):
        p = k/steps*pi/2
        f = cos(p)
        rings.append(ring(z0+h*sin(p), rx*f, rf*f, rb*f, cy+lean*sin(p), n, tilt*f,
                          lift=(lambda a, f=f: lift(a)*f) if lift else None, grow=grow, spin=spin))
    if apex:
        sweep(rings, cols, apex=(0, cy+lean, z0+h), cap0=under)
    else:
        sweep(rings, cols, cap0=under)

    def surf(a, t, off=0):
        p = t*pi/2
        f = cos(p)
        c = -cos(a)
        r = rf if c < 0 else rb
        k = grow(a) if grow else 1
        cc = cy + lean*sin(p)
        y = cc + c*r*f*k
        x = rx*f*sin(a)*k
        z = z0 + h*sin(p) + tilt*f*(y-cc) + (lift(a)*f if lift else 0)
        nv = Vector((x/rx**2, (y-cc)/r**2, (z-z0)/h**2 + 1e-4)).normalized()
        return Vector((x, y, z)) + nv*off, nv
    return surf


def band(z, h, rx, rf, rb=None, th=1.5, cy=0, n=12, cols='888888', tilt=0, lift=None,
         grow=None, spin=0, inset=1.5):
    rb = rf if rb is None else rb
    def r(zz, d):
        return ring(zz, rx+d, rf+d, rb+d, cy, n, tilt, lift=lift, grow=grow, spin=spin)
    sweep([r(z, -inset), r(z, th), r(z+h, th), r(z+h, -inset)], cols, cap0=False, cap1=False)


def move(mark, at=(0, 0, 0), aim=(0, 0, 1), roll=0, size=1):
    q = Vector((0, 0, 1)).rotation_difference(Vector(aim).normalized())
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    o = Vector(at)
    if not isinstance(size, tuple):
        size = (size, size, size)
    verts[mark:] = [tuple(o + q @ Vector((v[0]*size[0], v[1]*size[1], v[2]*size[2]))) for v in verts[mark:]]


def frames(path):
    pts = [Vector(p) for p in path]
    ts = [(pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)]).normalized() for i in range(len(pts))]
    u = ts[0].orthogonal().normalized()
    out = []
    for t in ts:
        u = (u - t*u.dot(t)).normalized()
        out.append((t, u, t.cross(u)))
    return out


def tube(path, radii, cols, n=6, apex=False, cap0=True, squash=1.0, up=None):
    fr = frames(path)
    if up is not None:
        t0 = fr[0][0]
        u = (Vector(up) - t0*Vector(up).dot(t0)).normalized()
        fr2 = []
        for t, _, _ in fr:
            u = (u - t*u.dot(t)).normalized()
            fr2.append((t, u, t.cross(u)))
        fr = fr2
    if not isinstance(radii, (list, tuple)):
        radii = [radii]*len(path)
    rings = []
    for (t, u, v), p, r in zip(fr, path, radii):
        rings.append([tuple(Vector(p) + r*(u*cos(tau*i/n) + v*sin(tau*i/n)*squash)) for i in range(n)])
    if apex:
        sweep(rings[:-1], cols, apex=tuple(path[-1]), cap0=cap0)
    else:
        sweep(rings, cols, cap0=cap0)


def loop(points, r, col, n=4):
    """Closed trim tube through points."""
    tube(list(points) + [points[0], points[1]], r, col, n)


def blob(c, r, col, n=8, sy=1, sz=1, sx=1):
    rings = []
    for p in (-70, -35, 0, 35, 70):
        f, s = cos(p*pi/180), sin(p*pi/180)
        rings.append([(c[0]+r*sx*f*sin(tau*i/n), c[1]-r*sy*f*cos(tau*i/n), c[2]+r*sz*s) for i in range(n)])
    sweep(rings, col, apex=(c[0], c[1], c[2]+r*sz))


def plate(p, nrm, outline, col, depth=1.6, front=.45, roll=0):
    m = len(verts)
    sweep([[(x, y, front-depth) for x, y in outline], [(x, y, front) for x, y in outline]], col)
    move(m, p, nrm, roll)


def gem(p, nrm, r, col, setting=None, n=6, roll=0, high=None):
    m = len(verts)
    if setting:
        sweep([ring(-1.2, r*1.45, r*1.45, n=n, spin=.5), ring(.35, r*1.45, r*1.45, n=n, spin=.5)], setting)
    hi = r*.75 if high is None else high
    sweep([ring(-.6, r, r, n=n), ring(.6, r, r, n=n), ring(hi, r*.5, r*.5, n=n, spin=.5)],
          [col, col], cap1=col)
    move(m, p, nrm, roll)


def diamond(w, h):
    return [(0, -h), (w, 0), (0, h), (-w, 0)]


def leaf(w, h, k=.35):
    return [(0, -h), (w*.8, -h*k), (w, h*.2), (0, h), (-w, h*.2), (-w*.8, -h*k)]


def blade(a, b, w, col, bend=(0, 0, 0)):
    """Flat double-sided tapered feather from a to b, widest at 40%."""
    a, b = Vector(a), Vector(b)
    d = b - a
    side = d.cross(Vector(bend) if Vector(bend).length else Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = d.cross(Vector((1, 0, 0)))
    side = side.normalized()*w
    m1 = a + d*.4
    patch([tuple(a), tuple(m1+side), tuple(b), tuple(m1-side)], col)


RIM = [(0, -25, 180), (14, -22, 173), (21, -15, 163), (25, -12, 143), (20, -9, 131),
       (0, -6, 121), (-20, -9, 131), (-25, -11, 143), (-22, -16, 163), (-14, -22, 174)]
CROWN = [(0, -1, 197), (18, -2, 185), (25, 1, 171), (27, 7, 143), (21, 11, 132),
         (0, 14, 121), (-21, 11, 132), (-27, 7, 143), (-25, 1, 171), (-18, -2, 185)]


def hood(edge, mid, base, lining, trim, tip, back=25, grow=1.0, top=0, rr=.55, edgeset=(0, 1, 2),
         rim=None, crown=None):
    """Hood0-style cowl: rim around the face, crown over the head, back ring and a tip."""
    def sc(p):
        return (p[0]*grow, p[1]*grow, 158+(p[2]-158)*grow + top*max(0, p[2]-170)/27)
    rim = [sc(p) for p in (rim or RIM)]
    crown = [sc(p) for p in (crown or CROWN)]
    back = [(x*.85, back, 158+(z-158)*.72) for x, y, z in crown]
    for i in range(len(rim)):
        a, b = rim[i-1], rim[i]
        c, d = crown[i-1], crown[i]
        e, f = back[i-1], back[i]
        patch((a, b, c), edge if i in edgeset else mid)
        patch((b, d, c), mid if i in edgeset else base)
        patch((c, d, e), mid)
        patch((d, f, e), base)
        patch((e, f, tip), base)
        rod(a, b, rr, rr, trim, 4)
        patch((a, b, (b[0]*.8, b[1]+6, b[2]-5), (a[0]*.8, a[1]+6, a[2]-5)), lining)
    return rim, crown, back


def spread(lo, hi, k):
    return [lo + (hi-lo)*i/(k-1) for i in range(k)]


# ---------------------------------------------------------------- Common

def knit_cap():
    oat, oat2, cuff, cuff2, pom = 'b3a080', 'a08c6c', '7a6853', '6b5a47', 'e0d3bb'
    s = dome(167, 27, 24.5, 24, 27, n=14, steps=5, lean=6, cols=rib(oat, oat2), under=cuff)
    band(163, 8, 25.2, 24.6, 27.6, th=1.6, n=14, cols=rib(cuff, cuff2), inset=2.5)
    p, _ = s(0, 1)
    blob((p.x, p.y+1, p.z+3.6), 5.2, pom)


def felt_hat():
    felt, felt2, ribbon, dk = '6f6a5c', '5f5a4e', '3c3830', '2e2b26'
    T = -.06
    dent = lambda a: -2.5*max(0, cos(a))**2
    crown = [ring(170, 22.5, 22, 24, tilt=T, n=16), ring(183, 21.4, 20.8, 22.8, tilt=T, n=16),
             ring(189, 18, 17.4, 19.4, tilt=T, n=16, lift=dent), ring(191, 11, 10.5, 12, tilt=T, n=16, lift=dent)]
    sweep(crown, [rib(felt, felt2), felt, felt2], apex=(0, 1.5, 188), cap0=dk)
    band(171, 4, 22.4, 21.9, 23.9, th=.8, tilt=T, n=16, cols=ribbon)
    droop = lambda a: -3.2*cos(a)**2 + 1.2*sin(a)**2
    inner = ring(171.2, 22, 21.5, 23.5, tilt=T, n=16)
    mid = ring(171, 29, 27, 29.5, tilt=T, n=16, lift=lambda a: droop(a)*.4)
    outer = ring(170.4, 35, 31, 35, tilt=T, n=16, lift=droop)
    skirt(inner, mid, felt2)
    skirt(mid, outer, rib(felt, felt2))
    p = at(1.9, 173, 23.4, 22.9, 24.9)
    blade((p[0], p[1], p[2]+.5), (p[0]+3, p[1]+13, p[2]+9), 2, 'a8a091', bend=(1, 0, 0))


def trapper_cap():
    leather, leather2, fleece, dk = '7a5139', '6c4732', 'c4b08e', '553726'
    s = dome(165, 25, 24.8, 24.5, 27.5, n=12, cols=rib(leather, leather2), under=dk)
    arc = spread(-1.15, 1.15, 8)
    inner = [at(a, 166.5, 24.9, 24.6) for a in arc]
    outer = [at(a, 175, 28.6, 28.4) for a in arc]
    outer = [(x, y, z - 2*abs(x)/28) for x, y, z in outer]
    skirt(inner, outer, fleece, closed=False)
    for sx in (-1, 1):
        a, b = (sx*24.2, -6, 169), (sx*25.4, 11, 167.5)
        c, d = (sx*31.5, 12, 176), (sx*31.5, -4, 178)
        patch([a, b, c, d], leather2)
        patch([d, c, (sx*33, 12.5, 177.5), (sx*33, -4.5, 179.5)], fleece)
    p, _ = s(0, 1)
    blob((p.x, p.y, p.z+.6), 2.2, dk, n=6)


def kettle_helm():
    iron, iron2, iron3 = '687080', '4a505e', '9aa1ab'
    s = dome(167.5, 24, 24, 23.5, 26, n=16, cols=iron, under=iron2)
    path = [s(0, t)[0] for t in spread(0, .97, 6)] + [s(pi, t)[0] for t in spread(.97, 0, 6)]
    tube(path, 1.4, iron3, n=4)
    band(166.5, 3.2, 24.3, 23.8, 26.3, th=1, n=16, cols=iron2)
    inner = ring(168.3, 23.8, 23.3, 25.8, n=16)
    outer = ring(165.2, 33, 29, 32, n=16)
    skirt(inner, outer, rib(iron2, iron))
    loop(outer, .6, iron2, n=4)
    for k in range(10):
        a = tau*(k+.5)/10
        p = at(a, 168, 25.6, 25.1, 27.6)
        box(p[0], p[1], p[2], 1.4, 1.4, 1.4, iron3)


def kerchief():
    rag, rag2, dot, dk = '8c4b3d', '7a4034', 'c8b089', '5e322a'
    s = dome(165.5, 21, 24.6, 24.3, 27.4, n=12, steps=4, cols=rib(rag, rag2), under=dk, lean=2)
    band(164.5, 2.6, 24.9, 24.5, 27.6, th=.8, n=12, cols=dk)
    for a, t in [(0, .35), (-.55, .35), (.55, .35), (-.3, .65), (.3, .65), (0, .9), (-1.1, .3), (1.1, .3)]:
        p, nv = s(a, t)
        plate(p, nv, diamond(1.6, 1.9), dot, roll=0)
    for sx in (-1, 1):
        blob((sx*2.6, 28.5, 167.5), 3.4, rag2, n=6, sy=.8)
        patch([(sx*1.5, 28.6, 166), (sx*4.5, 29.2, 166.5), (sx*9, 33.5, 146), (sx*3, 32, 144)], rag)
        patch([(sx*3, 32, 144), (sx*9, 33.5, 146), (sx*8, 34, 143.5), (sx*4, 33, 142)], dk)


def archer_cap():
    felt, felt2, dk, quill = '9c6b3c', '87592f', '5f3f23', 'd9d1bf'
    dome(167, 27, 23.5, 23, 26.5, n=14, steps=5, lean=7, cols=rib(felt, felt2), under=dk)
    lift = lambda a: 8.5*(1-cos(a)) + 3*max(0, cos(a))**8
    grow = lambda a: 1 + .42*max(0, cos(a))**10
    inner = ring(167.2, 23.8, 23.3, 26.8, n=20)
    outer = ring(167.2, 28, 27, 30, n=20, lift=lift, grow=grow)
    skirt(inner, outer, felt2)
    loop(outer, .5, dk, n=4)
    band(167.6, 3, 23.8, 23.3, 26.8, th=.7, n=14, cols=dk)
    q = [(22, 6, 176), (24, 16, 183), (25, 27, 192), (25.5, 36, 201)]
    tube(q, [.6, .5, .4, .2], dk, n=4)
    blade((22.5, 7, 177), (25.5, 37, 202), 2.8, quill, bend=(1, 0, 0))
    blade((23, 9, 176.5), (27, 30, 193), 2, 'a8a091', bend=(1, 0, 0))


def fur_hat():
    fur, fur2, top, cross = 'a28c72', '806c58', '7a3f35', '5f2f28'
    lobes = lambda a: 1 + .035*cos(9*a)
    rings = [ring(164.5, 24.6, 24.2, 27.2, n=18, grow=lobes), ring(168, 26, 25.6, 28.4, n=18, grow=lobes),
             ring(190, 25.8, 25.2, 27.6, n=18, grow=lobes), ring(193.5, 23.2, 22.6, 24.8, n=18, grow=lobes),
             ring(194.5, 20, 19.4, 21.4, n=18)]
    sweep(rings, [rib(fur, fur2), rib(fur2, fur), rib(fur, fur2), fur2], cap0=fur2, cap1=False)
    sweep([ring(193.8, 20.6, 20, 22, n=18), ring(195.5, 15, 14.5, 16, n=18)], top, apex=(0, 1, 197.5), cap0=False)
    for a in (pi/4, -pi/4):
        p1, p2 = at(a, 194.6, 17, 16.5, 18), at(a+pi, 194.6, 17, 16.5, 18)
        tube([p1, (0, .7, 197.9), p2], .8, cross, n=4)


def wool_cowl():
    wool, wool2, wool3, dk = '8f897e', '78726a', 'aca596', '4c4842'
    hood(wool3, wool, wool2, dk, wool3, tip=(0, 33, 162), back=27, grow=1.04, rr=1.3)
    rings = [ring(108, 39, 29, 34, cy=4, n=18, lift=lambda a: 2.2*cos(9*a)),
             ring(122, 31, 24, 28, cy=4, n=18), ring(134, 26, 18.5, 23, cy=4, n=18)]
    sweep(rings, [rib(wool2, wool), rib(wool, wool2)], cap0=False, cap1=False)
    tube([(x, y, z+.3) for x, y, z in rings[0]] + [rings[0][0], rings[0][1]], .7, dk, n=4)
    box(0, -21.5, 128, 4, 3, 4, dk)


# ---------------------------------------------------------------- Rare

def tricorn():
    navy, navy2, dk, brass = '2d3551', '3a4466', '1d2238', 'c08a4a'
    dome(169.5, 17, 22, 21.5, 24, n=12, cols=rib(navy, navy2), under=dk)
    grow = lambda a: 1 + .24*cos(3*a)
    lift = lambda a: 12 - 6.5*max(0, cos(3*a))**.6
    inner = ring(170, 22.2, 21.7, 24.2, n=24)
    outer = ring(170, 30, 30, 31, n=24, grow=grow, lift=lift)
    skirt(inner, outer, navy2)
    loop([(x, y, z+.4) for x, y, z in outer], .75, brass, n=4)
    p = at(2.2, 177, 27.5, 27, 28)
    gem(p, (p[0], p[1]+3, 2), 2.4, dk, setting=brass, n=8)


def turban():
    sand, sand2, teal_, brass, plume = 'd8c29a', 'bea67c', '2f7c83', 'c08a4a', 'ece4d3'
    rings = [ring(165.5, 26, 25, 28, n=14), ring(174, 27.6, 26.6, 29.6, n=14),
             ring(182.5, 25, 24, 27, n=14), ring(189, 18, 17.5, 20, n=14), ring(193, 9, 9, 10.5, n=14)]
    sweep(rings, [sand, sand2, sand, sand2], apex=(0, 1, 194.5), cap0=sand2)
    band(166.5, 4.5, 26.3, 25.3, 28.3, th=1.2, n=14, cols=sand2, tilt=.12)
    band(172, 4.5, 27.4, 26.4, 29.4, th=1.2, n=14, cols=teal_, tilt=-.13)
    band(179.5, 4.5, 26.4, 25.4, 28.4, th=1.1, n=14, cols=sand2, tilt=.1)
    gem((0, -27.5, 177), (0, -1, .15), 2.8, teal_, setting=brass, n=8)
    tube([(0, -27.5, 180), (0, -27.8, 186), (0, -25, 193)], [.5, .4, .2], brass, n=4)
    blade((0, -27.5, 181), (0, -23, 199), 2.6, plume, bend=(0, -1, 0))
    patch([(-8, 28, 174), (-15, 26, 173), (-19, 30, 147), (-12, 32, 146)], sand2)


def wolf_hood():
    fur, fur2, fur3, dk, tooth, eye = '7a736b', '5c5651', 'a59d92', '2f2b29', 'e8dfcd', 'e0a33c'
    hood(fur3, fur, fur2, dk, fur3, tip=(0, 31, 163), back=26, grow=1.05, top=3, rr=1)
    # muzzle reaching over the brow
    m = [(0, -14, 191), (0, -22, 189), (0, -30, 186), (0, -35, 184)]
    tube(m, [7.5, 6.5, 4.6, 3], [fur, fur2, fur], n=8, squash=.75, up=(0, 0, 1))
    blob((0, -36, 184.8), 2, dk, n=6)
    for sx in (-1, 1):
        for k in range(4):
            y = -22 - k*3.6
            w = 5.8 - k*.8
            patch([(sx*w, y, 183.2+k*.4), (sx*(w-.4), y-1.8, 183.2+k*.4), (sx*(w-.2), y-1, 180+k*.5)], tooth)
        patch([(sx*5, -18.5, 191), (sx*7.4, -16, 191), (sx*6.5, -15.5, 189), (sx*4.6, -18, 189)], eye)
        rod((sx*8, -6, 196), (sx*12, -2, 207), 4, .3, fur2, 3)
        rod((sx*8, -6.8, 196), (sx*11.6, -3.2, 205), 2.4, .2, 'c9a690', 3)


def golden_straw_hat():
    # The user's reference: shallow faceted straw cone, navy seam lashed with orange cord,
    # a navy 金 painted on the front, straw ends poking out of the rim.
    straw, pale, dry, navy, cord = 'd8c58a', 'e9dbb0', 'b9a466', '1f3550', 'f0902a'
    R, H, n = 40, 20, 14
    apex = Vector((1.5, 1.5, H))
    rim = [Vector((R*sin(tau*i/n), -R*cos(tau*i/n), 0)) for i in range(n)]
    m = len(verts)
    for i in range(n):
        a, b = rim[i-1], rim[i]
        poly((tuple(a), tuple(b), tuple(apex)), (straw, pale, straw, dry)[i % 4] if i % 7 else pale)
        poly((tuple(apex - Vector((0, 0, .5))), tuple(b - Vector((0, 0, .5))), tuple(a - Vector((0, 0, .5)))), dry)
    tube([tuple(p) for p in rim] + [tuple(rim[0]), tuple(rim[1])], .75, pale, n=4)
    sweep([ring(2, 22, 23.4, 23), ring(8, 21.5, 22.8, 22.5)], dry, cap0=False, cap1=False)

    L = (Vector((R, 0, 0)) - apex).length

    def surf(a, t, off=.4):
        f = (a % tau)/(tau/n)
        i = int(f) % n
        u = f - int(f)
        c = rim[i].lerp(rim[(i+1) % n], u)
        nv = (rim[(i+1) % n]-rim[i]).cross(apex-rim[i]).normalized()
        return apex.lerp(c, t) + nv*off

    def stroke(a0, t0, p0, p1, w, col, pieces=3, off=.6):
        p0, p1 = Vector(p0), Vector(p1)
        pieces = max(pieces, int((p1-p0).length/1.4) + 1)
        d = (p1-p0).normalized()
        side = Vector((-d.y, d.x))*w/2
        def go(g):
            t = t0 - g.y/L
            return tuple(surf(a0 + g.x/(t*R), t, off))
        for k in range(pieces):
            a, b = p0.lerp(p1, k/pieces), p0.lerp(p1, (k+1)/pieces)
            patch([go(a-side), go(b-side), go(b+side), go(a+side)], col)

    # the glyph, in a 16 x 16 box centred on the front-right of the cone
    g0, gt, gs, gv = .2, .6, 1.3, 1.6
    for p0, p1, w, k in [((0, 8), (-7.5, 2.2), 1.9, 4), ((0, 8), (7.5, 2.2), 1.9, 4),
                         ((-4, 1.2), (4, 1.2), 1.6, 3), ((-5.2, -2), (5.2, -2), 1.6, 4),
                         ((0, 1.2), (0, -7), 1.7, 3), ((-7.5, -7), (7.5, -7), 1.8, 5),
                         ((-4.2, -3.4), (-2.8, -5.6), 1.4, 1), ((4.2, -3.4), (2.8, -5.6), 1.4, 1)]:
        stroke(g0, gt, (p0[0]*gs, p0[1]*gv), (p1[0]*gs, p1[1]*gv), w*gs, navy, k)
    # navy seam from the apex down the left side, lashed twice with orange cord
    s0 = -1.15
    for k in range(8):
        t0, t1 = .1 + .9*k/8, .1 + .9*(k+1)/8
        q = [surf(s0 - 1.4/(t0*R), t0, .35), surf(s0 - 1.4/(t1*R), t1, .35),
             surf(s0 + 1.4/(t1*R), t1, .35), surf(s0 + 1.4/(t0*R), t0, .35)]
        patch([tuple(v) for v in q], navy)
    for t in (.5, .68):
        w = 4.5/(t*R)
        tube([tuple(surf(s0 + w*j, t + .02*abs(j), .7)) for j in (-1, -.35, .35, 1)], .55, cord, n=4)
        e = surf(s0 + w, t + .02, .7)
        tube([tuple(e), tuple(e + Vector((-1.2, -1.5, -3.2)))], [.45, .3], cord, n=3)
    # straw ends poking out past the rim, mostly at the back and sides
    rng = __import__('random').Random(15)
    for k in range(20):
        a = rng.uniform(.6, tau-.6)
        t = rng.uniform(.9, .98)
        base = surf(a, t, -.1)
        out = Vector((sin(a), -cos(a), 0))
        d = (out + Vector((-out.y, out.x, 0))*rng.uniform(-.5, .5) + Vector((0, 0, rng.uniform(-.45, .2)))).normalized()
        tube([tuple(base), tuple(base + d*rng.uniform(5, 11))], [.75, .12], (pale, dry, straw)[k % 3], n=3)
    move(m, (0, 0, 168.5), (0, .12, 1))


def sallet():
    steel_, light, dk, crest = '75849a', 'a8bec7', '3e4554', '9c3943'
    rings = [ring(163, 26, 25, 37, n=16, tilt=-.32), ring(166, 25.6, 24.6, 34, n=16, tilt=-.25),
             ring(176, 25, 24, 29, n=16, tilt=-.08), ring(186, 20, 19.5, 22, n=16),
             ring(192, 12, 12, 13, n=16)]
    sweep(rings, [steel_, rib(steel_, light), steel_, light], apex=(0, 1, 194.5), cap0=dk)
    loop([(x, y, z+.2) for x, y, z in rings[0]], .7, light, n=4)
    # raised visor resting on the brow, with its eye slit
    vis_lo = [at(a, 173, 26, 25.5) for a in spread(-1.25, 1.25, 9)]
    vis_hi = [at(a, 183, 23, 22.5) for a in spread(-1.25, 1.25, 9)]
    skirt(vis_lo, vis_hi, steel_, closed=False)
    mid = [at(a, 177.6, 25.2, 24.7) for a in spread(-1.0, 1.0, 7)]
    tube([(x, y-.2, z) for x, y, z in mid], .7, dk, n=4)
    tube(vis_lo, .55, light, n=4)
    for sx in (-1, 1):
        gem((sx*25.6, 1, 176), (sx, 0, 0), 1.5, light, n=6)
    path = [(0, -20, 188), (0, -12, 194.5), (0, 0, 196.4), (0, 12, 194), (0, 22, 186), (0, 30, 175)]
    tube(path, [1, 1.8, 2.1, 2, 1.6, .8], crest, n=4, squash=.5, up=(1, 0, 0))


def beret():
    wine_, wine2, band_, gold_, plume = '7a2e3e', '682634', '2d2230', 'e0a84a', 'ece0c8'
    lift = lambda a: -4*sin(a)
    rings = [ring(167, 23.6, 23.2, 26, n=16), ring(171, 24, 23.6, 26.4, n=16, lift=lambda a: -1*sin(a)),
             ring(174, 31, 29, 31.5, n=16, cx=3, lift=lift), ring(177.5, 32, 30, 32.5, n=16, cx=4, lift=lift),
             ring(181, 26, 24, 27, n=16, cx=4, lift=lift), ring(183.5, 14, 13, 15, n=16, cx=3, lift=lambda a: -2*sin(a))]
    sweep(rings, [band_, band_, wine2, rib(wine_, wine2), wine_], apex=(2, 1, 184.5), cap0=band_)
    loop([(x, y, z) for x, y, z in rings[3]], .55, gold_, n=4)
    gem((-24, -12, 175), (-1, -.5, .1), 2.2, gold_, setting=band_, n=6)
    tube([(-24, -11, 176), (-27, 2, 184), (-27, 16, 195), (-22, 30, 202)], [.6, .5, .4, .2], gold_, n=4)
    blade((-24.5, -9, 177), (-22.5, 31, 203), 3.4, plume, bend=(1, 0, .4))
    blade((-25, -7, 176.5), (-30, 22, 192), 2.4, gold_, bend=(1, 0, .2))


def mail_coif():
    mail, mail2, leather, brass, dk = '7f858d', '646a73', '6c4834', 'c08a4a', '3a3d44'
    dome(166, 25, 25.2, 24.8, 27.8, n=18, steps=5, cols=rib(mail, mail2), under=dk)
    arc = spread(.95, tau-.95, 14)
    top = [at(a, 167, 25.4, 25, 28) for a in arc]
    bot = [at(a, 131, 30, 26, 32, cy=4) for a in arc]
    bot = [(x, y, z + 3*abs(sin(a*7))) for (x, y, z), a in zip(bot, arc)]
    skirt(top, bot, rib(mail2, mail), closed=False)
    band(165.5, 4, 25.3, 24.9, 27.9, th=1.2, n=18, cols=leather)
    box(0, -26.8, 167.5, 4.5, 1.8, 4.5, brass)
    box(0, -27.6, 167.5, 2.2, 1, 2.2, dk)


def toadstool():
    red, red2, spot, gill, stalk = 'a33f33', '8c3329', 'efe2c6', 'dccaa4', 'e8dcc0'
    T = -.12
    s = dome(173, 24, 35, 33, 35, n=16, steps=5, cols=rib(red, red2), tilt=T, under=False)
    lo = ring(173, 35, 33, 35, n=16, tilt=T)
    lip = ring(171, 33, 31, 33, n=16, tilt=T)
    sweep([lip, lo], red2, cap0=False, cap1=False)
    sweep([ring(170.5, 24, 23.5, 26, n=16, tilt=T), lip], gill, cap0=gill, cap1=False)
    for a, t, r in [(0, .3, 3.4), (-.9, .5, 2.6), (.8, .55, 3), (2.2, .35, 3.2), (-2.4, .4, 2.8),
                    (pi, .62, 2.4), (.2, .78, 2.2), (-1.6, .2, 2.4), (1.6, .25, 2.6), (-.4, .55, 1.8)]:
        p, nv = s(a, t)
        plate(p, nv, [(r*cos(tau*k/7), r*sin(tau*k/7)) for k in range(7)], spot, depth=2.2, front=.5)
    p, nv = s(-1.2, .62)
    tube([tuple(p - nv*1.5), tuple(p + nv*3.5)], [1.1, .9], stalk, n=6)
    q = p + nv*3.5
    m = len(verts)
    dome(0, 2.6, 3.8, 3.8, n=8, steps=2, cols=rib(red, red2), under=gill)
    move(m, tuple(q), nv)


# ---------------------------------------------------------------- Epic

def winged_helm():
    silver, steel_, gilt_, sapphire, wing, wing2 = 'c9d3dd', '7f8c9e', 'ffbd50', '3d7fe0', 'f2f5f8', 'c3ced8'
    s = dome(165, 27, 25, 24.6, 27.4, n=16, steps=5, cols=rib(silver, 'b6c1cc'), under=steel_)
    band(164.5, 5, 25.2, 24.8, 27.6, th=1.4, n=16, cols=gilt_)
    path = [s(0, t, .2)[0] for t in spread(.12, .97, 5)] + [s(pi, t, .2)[0] for t in spread(.97, .1, 5)]
    tube(path, [1.2]*10, steel_, n=4, squash=1.6)
    p, nv = s(0, .2)
    gem(p + nv*.6, nv, 2.7, sapphire, setting=gilt_, n=8)
    for sx in (-1, 1):
        root = Vector((sx*25.5, 3, 175))
        box(root.x, root.y, root.z, 2.6, 7, 7, gilt_)
        for k, (dy, dz, ln) in enumerate([(-.15, 1, 24), (.3, .95, 30), (.75, .75, 31), (1, .4, 27), (1, .08, 21), (.9, -.2, 14)]):
            d = Vector((sx*.5, dy, dz)).normalized()
            blade(root, root + d*ln, 4.4 - k*.3, wing if k % 2 == 0 else wing2, bend=(sx, 0, 0) if k % 2 else (0, 0, 1))
        tube([tuple(root), tuple(root + Vector((sx*.5, .3, .95)).normalized()*26)], [1, .3], gilt_, n=4)


def mitre():
    ivory_, ivory2, gilt_, ruby, jade_ = 'f2e2bd', 'ddc8a0', 'ffbd50', 'c0283a', '36a88f'
    n = 16
    face = lambda k, i: gilt_ if i in (0, n//2) else (ivory_ if i % 2 else ivory2)
    rings = [ring(165.5, 23, 23, 26, n=n, spin=.5), ring(186, 21.5, 15.5, 17, n=n, spin=.5),
             ring(203, 17, 8.5, 9, n=n, spin=.5), ring(214, 10, 5, 5.2, n=n, spin=.5)]
    sweep(rings, [face, face, face], apex=(0, 0, 226), cap0=ivory2)
    band(165, 6.5, 23.2, 23.2, 26.2, th=1.3, n=n, cols=gilt_, spin=.5)
    gem((0, -24.5, 168.3), (0, -1, 0), 2.4, ruby, setting=gilt_, n=8)
    p = Vector((0, -17.6, 190))
    gem(p, (0, -1, .45), 2.3, jade_, setting=gilt_, n=6)
    for sx in (-1, 1):
        gem((sx*16, -19.2, 168.3), (sx*.6, -1, 0), 1.4, jade_, n=6)
        patch([(sx*6, 25.5, 168), (sx*11, 25, 168), (sx*11, 29, 141), (sx*6, 29.5, 141)], ivory_)
        patch([(sx*6, 29.5, 141), (sx*11, 29, 141), (sx*11, 29.2, 137), (sx*6, 29.7, 137)], gilt_)


def morion():
    bright, steel_, dk, gilt_, plume, ruby = 'bcc7cf', '6d7888', '3c4250', 'ffbd50', 'c43a2e', 'c0283a'
    s = dome(167.5, 21, 23.5, 23, 25.5, n=16, steps=4, cols=rib(bright, 'a6b2bc'), under=dk)
    comb = [(-21, 179), (-16, 190), (-7, 200), (5, 203), (16, 198), (23, 186), (25, 177), (0, 186)]
    pts = comb[:-1]
    for sx in (-1, 1):
        patch([(sx*.9, y, z) for y, z in pts], bright)
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        patch([(-.9, y0, z0), (.9, y0, z0), (.9, y1, z1), (-.9, y1, z1)], steel_)
    tube([(0, y, z+.6) for y, z in pts[:-1]], .9, gilt_, n=4)
    for sx in (-1, 1):
        gem((sx*1, 3, 192), (sx, 0, 0), 2, ruby, setting=gilt_, n=6)
    lift = lambda a: 10*cos(a)**4 - .5
    grow = lambda a: 1 + .5*abs(cos(a))**3
    inner = ring(168, 23.6, 23.1, 25.6, n=24)
    outer = ring(167.5, 28, 26, 28, n=24, lift=lift, grow=grow)
    skirt(inner, outer, rib(bright, steel_))
    loop(outer, .6, gilt_, n=4)
    tube([(0, 26, 181), (0, 30, 187)], [1.3, 1.6], gilt_, n=6)
    for k, (dx, dy, dz) in enumerate([(0, .3, 1), (.5, .7, .6), (-.5, .7, .6), (0, 1, .25), (.3, .9, -.1), (-.3, .9, -.1)]):
        d = Vector((dx, dy, dz)).normalized()
        blade((0, 30, 187), Vector((0, 30, 187)) + d*(15 - k), 3, plume if k % 2 == 0 else 'e05a40', bend=(0, -d.z, d.y))


def spellbinder():
    plum, plum2, dk, gilt_, jade_, lining = '3e2a52', '503668', '241a30', 'ffbd50', '3fc0a0', '6c4a8c'
    hood(plum2, plum, dk, lining, gilt_, tip=(0, 40, 176), back=25, grow=1.02, top=2, rr=.8)
    arc = spread(1.15, tau-1.15, 11)
    for k in range(len(arc)-1):
        a0, a1 = arc[k], arc[k+1]
        am = (a0+a1)/2
        lo0, lo1 = at(a0, 128, 25, 22, 22, cy=6), at(a1, 128, 25, 22, 22, cy=6)
        hi0, hi1 = at(a0, 182, 31, 30, 30, cy=8), at(a1, 182, 31, 30, 30, cy=8)
        tip_ = at(am, 197 + 6*abs(cos(am)), 34, 33, 33, cy=9)
        patch([lo0, lo1, hi1, hi0], plum2 if k % 2 else plum)
        patch([hi0, hi1, tip_], plum if k % 2 else plum2)
        tube([hi0, tip_], .5, gilt_, n=3)
    for sx in (-1, 1):
        a = arc[0] if sx > 0 else arc[-1]
        lo, hi = at(a, 128, 25, 22, 22, cy=6), at(a, 182, 31, 30, 30, cy=8)
        tube([lo, hi], .7, gilt_, n=4)
    gem((0, -16.5, 128), (0, -1, -.2), 3, jade_, setting=gilt_, n=6)
    gem((0, -26.2, 180.5), (0, -1, .5), 2, jade_, setting=gilt_, n=6)


def lacquer_helm():
    lac, lac2, dk, gilt_, cord, jade_ = '1f4d55', '2a6068', '132f35', 'ffbd50', '9c3943', '4cc9a8'
    s = dome(166, 24, 24.8, 24.3, 27.3, n=16, steps=5, cols=rib(lac, lac2), under=dk)
    for k in range(16):
        a = tau*(k+.5)/16
        path = [s(a, t, .15)[0] for t in spread(.03, .7, 4)]
        tube(path, .45, dk, n=3)
    band(165, 3.6, 25, 24.5, 27.5, th=1.3, n=16, cols=gilt_)
    arc = spread(1.85, tau-1.85, 9)
    for j in range(3):
        z = 166 - j*6.2
        r0 = 26 + j*3.2
        top = [at(a, z, r0-1, r0-1, r0+1.5, cy=1) for a in arc]
        bot = [at(a, z-7.5, r0+2.6, r0+2.6, r0+4.6, cy=1) for a in arc]
        skirt(top, bot, rib(lac, lac2) if j % 2 == 0 else rib(lac2, lac), closed=False)
        tube([(x, y, zz-3.6) for x, y, zz in (at(a, z, r0+.9, r0+.9, r0+3.4, cy=1) for a in arc)], .4, cord, n=3)
    tube([at(a, 159.3-12.4, 33.3, 33.3, 35.3, cy=1) for a in arc], .45, gilt_, n=3)
    for sx in (-1, 1):
        path = [(sx*2, -26, 173), (sx*10, -28, 180), (sx*17, -28, 191), (sx*21, -25, 204), (sx*20, -21, 214)]
        tube(path, [2.2, 2, 1.6, 1.1, .3], gilt_, n=4, squash=.45, up=(0, 1, 0))
    gem((0, -26.8, 172), (0, -1, .2), 2.4, jade_, setting=gilt_, n=6)


def moon_diadem():
    silver, silver2, moon, amethyst, pale = 'd6dee8', 'a9b5c4', 'e8f4ff', '8a5bc4', 'bcd8f0'
    cy = -1
    band(170, 4, 21.6, 22.6, 21.4, th=1.1, cy=cy, n=20, cols=rib(silver, silver2), tilt=-.12, inset=1)
    for k in range(20):
        a = tau*k/20
        if abs(a-pi) > 2.3:
            continue
        x, y, z = at(a, 174, 22.4, 23.4, 22.2, cy=cy)
        z += -.12*(y-cy)
        h = 3.2 if k % 2 else 5
        nv = Vector((x, y-cy, 0)).normalized()
        patch([(x, y, z-.5), (x+nv.y*1.3, y-nv.x*1.3, z), (x, y, z+h), (x-nv.y*1.3, y+nv.x*1.3, z)], silver)
    # crescent above the brow, horns up
    outer = [(9*sin(t), -24.6, 180 - 9*cos(t)) for t in spread(-2.2, 2.2, 11)]
    inner = [(6.2*sin(t), -24.6, 183.2 - 6.2*cos(t)) for t in spread(-2.2, 2.2, 11)]
    for (a, b), (c, d) in zip(zip(outer, outer[1:]), zip(inner, inner[1:])):
        patch([a, b, d, c], silver)
        patch([(a[0], a[1]+1.2, a[2]), (b[0], b[1]+1.2, b[2]), (d[0], d[1]+1.2, d[2]), (c[0], c[1]+1.2, c[2])], silver2)
    tube(outer, .45, silver2, n=4)
    gem((0, -25.4, 173), (0, -1, .1), 3, moon, setting=silver2, n=8)
    gem((0, -25.4, 180), (0, -1, 0), 1.4, pale, n=6)
    for sx in (-1, 1):
        p = Vector(at(sx*1.25, 172, 22.8, 23.8, cy=cy)) + Vector((0, 0, .12*22))
        gem(p, (sx, -.4, 0), 1.6, amethyst, setting=silver, n=6)
        q = Vector(at(sx*1.55, 171, 22.6, 23.6, cy=cy))
        tube([tuple(q), tuple(q + Vector((sx*.5, 0, -6)))], .3, silver2, n=3)
        gem(tuple(q + Vector((sx*.5, 0, -7.6))), (sx, 0, 0), 1.2, pale, n=4)


def ramhorn():
    iron2, iron3, horn, horn2, gilt_, ember_ = '3e3a44', '55505c', 'cbb68b', 'a8926a', 'ffbd50', 'e0482a'
    s = dome(166, 25, 24.8, 24.4, 27.4, n=16, steps=5, cols=rib(iron2, iron3), under='2a2730')
    band(165, 4, 25, 24.6, 27.6, th=1.4, n=16, cols=gilt_)
    for a in spread(-1.2, 1.2, 4):
        p, nv = s(a, .55)
        stud = p + nv*.4
        box(stud.x, stud.y, stud.z, 1.4, 1.4, 1.4, gilt_)
    path = [s(0, t, .1)[0] for t in spread(.1, .97, 5)] + [s(pi, t, .1)[0] for t in spread(.97, .1, 5)]
    tube(path, 1.1, gilt_, n=4)
    p, nv = s(0, .14)
    gem(p + nv*.8, nv, 2.6, ember_, setting=gilt_, n=6)
    for sx in (-1, 1):
        pts, rad = [], []
        steps = 18
        for k in range(steps):
            th = 1.75*pi*k/(steps-1)
            r = 12 - 6.5*k/(steps-1)
            x = sx*(19 + 11*min(1, k/7))
            pts.append((x, 9 + r*sin(th), 177 + r*cos(th) - 1.5))
            rad.append(4.6 - 3.4*k/(steps-1))
        tube(pts, rad, [(horn if j % 2 else horn2) for j in range(steps-1)], n=7, apex=False)
        tube([pts[-1], tuple(Vector(pts[-1]) + (Vector(pts[-1]) - Vector(pts[-2])).normalized()*3)], [1.3, .2], gilt_, n=6)


def capotain():
    ink_, char, silver, ruby, dk = '25212a', '39333f', 'c3ccd4', 'c0283a', '17141a'
    T = -.08
    rings = [ring(170, 21.8, 21.3, 23.8, n=16, tilt=T), ring(199, 18, 17.6, 19, n=16, tilt=T - .02)]
    sweep(rings, [rib(ink_, char)], cap1=char, cap0=dk)
    band(171, 5.5, 22, 21.5, 23.9, th=.9, n=16, tilt=T, cols=silver)
    inner = ring(171, 21.6, 21.1, 23.5, n=20, tilt=T)
    outer = ring(170.8, 35, 31, 34, n=20, tilt=T, lift=lambda a: 3.2*sin(a)**2)
    skirt(inner, outer, rib(ink_, char))
    loop(outer, .5, silver, n=4)
    box(0, -23, 173.5, 8, 1.6, 7.5, silver)
    box(0, -23.4, 173.5, 5, 1.4, 4.6, dk)
    gem((0, -24.3, 173.5), (0, -1, 0), 1.7, ruby, n=6)
    for sx in (-1, 1):
        blade((sx*20, 6, 178), (sx*26, 22, 192), 2.2, 'e9e3d8', bend=(sx, 0, 0))


# ---------------------------------------------------------------- Legendary

def sun_crown():
    gold_, gold2, ember_, bright, cloth, cloth2 = 'ffbd50', 'e8962e', 'ff7a2a', 'fff2a8', '8a2232', '6e1a28'
    dome(167, 22, 23.6, 23.2, 26, n=12, cols=rib(cloth, cloth2), under=cloth2)
    band(167, 7, 23.6, 23.4, 26.2, th=1.6, n=24, cols=rib(gold_, gold2))
    for k in range(24):
        a = tau*k/24
        long_ = k % 2 == 0
        x, y, z = at(a, 174, 24.6, 24.4, 27.2)
        base = Vector((x, y, z))
        out = Vector((x, y, 0)).normalized()
        ln = (17 if long_ else 9) + (7 if long_ and abs(sin(a/2)) < .35 else 0)
        tip_ = base + (out*.35 + Vector((0, 0, 1))).normalized()*ln
        side = Vector((-out.y, out.x, 0))*(2.1 if long_ else 1.6)
        patch([tuple(base - side), tuple(base + side), tuple(tip_)], gold_ if long_ else gold2)
        if long_:
            gtip = base + (tip_ - base)*.75
            patch([tuple(gtip - side*.25), tuple(gtip + side*.25), tuple(tip_)], bright)
    gem((0, -25.5, 171), (0, -1, .1), 3.4, ember_, setting=gold2, n=8)
    for sx in (-1, 1):
        gem(at(sx*1.4, 170.5, 25.3, 25, 27.6), (sx, -.2, 0), 1.8, ember_, n=6)
    halo = [(0 + 30*sin(t), 31, 188 + 30*cos(t)) for t in spread(-2.5, 2.5, 19)]
    tube(halo, .9, gold_, n=4)
    for t in spread(-2.2, 2.2, 7):
        p = Vector((0 + 30*sin(t), 31, 188 + 30*cos(t)))
        patch([tuple(p + Vector((0, 0, 1))*0), tuple(p + Vector((sin(t)*5, 0, cos(t)*5)) + Vector((1.2, 0, 0))),
               tuple(p + Vector((sin(t)*8, 0, cos(t)*8)))], bright)
    for sx in (-1, 1):
        tube([(sx*14, 24, 172), (sx*22, 30, 166), (sx*26, 31, 168)], .7, gold2, n=4)


def dragon_helm():
    scale_, scale2, belly, bone, bone2, ember_, gold_ = '6b1f26', '8a2a2c', 'b5432e', 'e9dcb8', 'b9a47c', 'ff8a2a', 'ffbd50'
    s = dome(165.5, 26, 25.2, 24.6, 28, n=16, steps=5, cols=rib(scale_, scale2), under='3d1216')
    band(164.5, 4, 25.3, 24.8, 28.2, th=1.2, n=16, cols=gold_)
    snout = [(0, -12, 192.5), (0, -21, 190), (0, -30, 186.5), (0, -38, 183)]
    tube(snout, [8.2, 7, 5, 3.2], [scale2, scale_, scale2], n=8, squash=.6, up=(0, 0, 1))
    blob((0, -39, 183.6), 2.6, scale2, n=6, sz=.7)
    for sx in (-1, 1):
        box(sx*1.6, -40.5, 184.4, 1.2, 1, 1, '2a0c10')
        for k in range(5):
            y = -21 - k*3.6
            w = 6.8 - k*.85
            patch([(sx*w, y, 186), (sx*(w-.3), y-2, 186), (sx*(w-.2), y-1, 182.3+k*.3)], bone)
        gem((sx*6.5, -18, 192.5), (sx*.7, -1, .4), 1.7, ember_, n=6, high=.9)
        tube([(sx*6.5, -16, 196), (sx*9, -11, 201)], [1.1, .4], bone2, n=4)
        horn = [(sx*12, -4, 192), (sx*16, 6, 200), (sx*19, 18, 205), (sx*20, 30, 207), (sx*19, 40, 205)]
        tube(horn, [3.6, 3, 2.3, 1.4, .4], [bone, bone2, bone, bone2], n=6)
        fan = Vector((sx*25, 6, 174))
        for k, (dy, dz) in enumerate([(.2, 1), (.7, .75), (1, .3)]):
            tip_ = fan + Vector((sx*.5, dy, dz)).normalized()*(14 - k*2)
            nxt = fan + Vector((sx*.5, [.7, 1, 1.1][k], [.75, .3, -.2][k])).normalized()*(11 - k*2)
            patch([tuple(fan), tuple(tip_), tuple(nxt)], belly if k % 2 else ember_)
            tube([tuple(fan), tuple(tip_)], [.6, .2], bone2, n=3)
    for t in spread(.35, .97, 4):
        p, nv = s(0, t)
        patch([tuple(p + Vector((0, -2.2, -1))), tuple(p + nv*5), tuple(p + Vector((0, 2.2, 1)))], gold_)
    for t in spread(.85, .2, 5):
        p, nv = s(pi, t)
        patch([tuple(p + Vector((0, -2.2, 1.5))), tuple(p + nv*5.5), tuple(p + Vector((0, 2.2, -1.5)))], gold_)


def frost_crown():
    snow, snow2, ice, ice2, glow, silver = 'e4eef5', 'c8d8e4', '8fe6ff', '4cc0e8', 'd8fbff', 'b8c8d6'
    dome(166.5, 22, 24.4, 24, 27, n=14, cols=rib(snow, snow2), under=snow2)
    band(166, 6, 24.6, 24.2, 27.2, th=1.5, n=14, cols=rib(silver, 'dce6ee'))
    shards = [(0, 46, 0), (.42, 31, .15), (-.42, 34, -.1), (.85, 24, .2), (-.85, 22, -.2), (1.3, 17, .3),
              (-1.3, 19, -.25), (1.85, 14, .2), (-1.85, 13, -.2), (2.5, 11, 0), (-2.5, 11, 0), (pi, 14, 0)]
    for k, (a, ln, lean) in enumerate(shards):
        x, y, z = at(a, 170, 24, 23.6, 26.4)
        out = Vector((x, y, 0)).normalized()
        d = (Vector((0, 0, 1)) + out*.22 + Vector((-out.y, out.x, 0))*lean).normalized()
        base = Vector((x, y, z)) - d*3
        r = 2.4 + ln/14
        m = len(verts)
        rings = [ring(0, r, r, n=6), ring(ln*.72, r*.85, r*.85, n=6)]
        sweep(rings, [rib(ice, ice2), glow], apex=(0, 0, ln), cap0=ice2)
        move(m, tuple(base), tuple(d), roll=k)
    for a in (.62, -.62, 1.08, -1.08):
        x, y, z = at(a, 172, 25.8, 25.4)
        gem((x, y, z), (x, y+3, 1), 1.5, glow, setting=silver, n=6)


def phoenix_helm():
    gold_, gold2, ember_, red_, flame, bright = 'ffbd50', 'd88a2a', 'ff7a1a', 'd83a26', 'ffd84a', 'fff3b0'
    s = dome(165.5, 25, 25, 24.6, 27.6, n=16, steps=5, cols=rib(gold_, 'f2aa40'), under='7a4418')
    for a, t in [(-.5, .3), (.5, .3), (-1.0, .3), (1.0, .3), (-1.5, .3), (1.5, .3), (-.75, .55), (.75, .55), (-1.25, .55), (1.25, .55)]:
        p, nv = s(a, t)
        plate(p, nv, leaf(2.1, 3.4), gold2 if t < .5 else ember_, depth=1.4, front=.45, roll=0)
    band(164.5, 4, 25.2, 24.8, 27.8, th=1.3, n=16, cols=red_)
    p, nv = s(0, .14)
    gem(p + nv*.8, nv, 2.8, flame, setting=red_, n=6)
    # flame crest: blades from the brow sweeping up and back
    for k in range(9):
        base = Vector(s(0, .28 + k*.075)[0]) if k < 9 else None
        t = k/8
        d = Vector(((-1)**k*.22*sin(t*pi), -.25 + 1.4*t, 1 - .55*t)).normalized()
        ln = 30 + 14*sin(t*pi)
        col = [flame, ember_, red_][k % 3]
        tip_ = base + d*ln
        flat = (1, 0, 0) if k % 2 else (0, 1, .3)
        blade(tuple(base - d*2), tuple(tip_), 5.2 - 1.5*t, col, bend=flat)
        blade(tuple(base + d*2), tuple(base + d*ln*.62), 2.4, bright, bend=flat)
    for sx in (-1, 1):
        root = Vector((sx*7, 25, 178))
        for k in range(3):
            d = Vector((sx*(.25 + .3*k), .75, -1)).normalized()
            blade(tuple(root), tuple(root + d*(36 - 5*k)), 4, [ember_, red_, flame][k], bend=(0, 1, 0))


def astral_hood():
    night_, night2, deep, gilt_, star, cyan = '1d2448', '2a3360', '141834', 'ffbd50', 'eaffff', '6ff2ff'
    rim, crown, back = hood(night2, night_, deep, '3a2a6a', gilt_, tip=(0, 33, 176), back=25, grow=1.04, top=2, rr=.9)
    path = [(0, 26, 178), (0, 36, 184), (0, 43, 194), (0, 45, 206), (0, 41, 216), (0, 34, 220)]
    tube(path, [9, 7, 5, 3.3, 1.8, .5], [night_, night2, night_, night2, night_], n=8, cap0=True)
    for p, r in [((0, 34.5, 220.2), 2.6)]:
        gem(p, (0, -1, .3), r, cyan, setting=gilt_, n=8)
    for (x, y, z), r in [((9, -8, 192), 1.3), ((-11, -7, 190), 1.1), ((16, 0, 183), 1), ((-18, 2, 180), 1.4),
                         ((4, 4, 198), .9), ((-5, 12, 195), 1.1), ((14, 15, 186), 1.2), ((-13, 19, 182), .9),
                         ((0, 34, 190), 1.3), ((22, 6, 166), 1)]:
        p = Vector((x, y, z))
        nv = Vector((x, y - 5, z - 160)).normalized()
        p = p + nv*6
        gem(tuple(p), tuple(nv), r, cyan if r > 1.05 else star, n=4)


def antler_crown():
    bark_, bark2, moss_, moss2, leafc, leaf2, spirit = '5e3f2b', '7a5638', '2f4a2e', '3d5c38', '9ff05a', '6fd04a', '7af0e0'
    dome(167, 21, 23.8, 23.4, 26.2, n=12, cols=rib(moss_, moss2), under=moss_)
    band(166.5, 6, 24, 23.6, 26.4, th=1.8, n=14, cols=rib(bark_, bark2))
    for k in range(7):
        a = -1.2 + k*.4
        x, y, z = at(a, 169.5, 26.1, 25.7, 28.5)
        gem((x, y, z), (x, y, 0), .9, spirit, n=4)
    for sx in (-1, 1):
        beam = [(sx*15, 2, 184), (sx*21, 5, 194), (sx*28, 9, 203), (sx*33, 14, 212), (sx*35, 20, 221)]
        tube(beam, [2.6, 2.2, 1.8, 1.3, .5], [bark_, bark2, bark_, bark2], n=6)
        for (i, d, ln) in [(1, (.1, -.6, 1), 9), (2, (.35, -.35, 1), 10), (3, (-.1, .2, 1), 9), (3, (.8, .3, .4), 8)]:
            b = Vector(beam[i])
            tip_ = b + Vector((sx*d[0], d[1], d[2])).normalized()*ln
            tube([tuple(b), tuple(tip_)], [1.2, .3], bark2, n=5)
            nv = Vector((0, -1, .2))
            plate(tuple(tip_ + Vector((sx*1.5, -.5, -1.5))), (sx*.4, -1, .3), leaf(1.8, 3.2), leafc, depth=.6, front=.3)
        for (i, off) in [(0, (0, -3, 2)), (2, (2, -2.5, -1)), (4, (0, -1, 0))]:
            b = Vector(beam[i]) + Vector((sx*off[0], off[1], off[2]))
            plate(tuple(b), (sx*.3, -1, .5), leaf(2.2, 3.8), leaf2 if i else leafc, depth=.6, front=.3)
        gem(beam[-1], (sx*.3, .2, 1), 1.4, spirit, n=6)


def clockwork_helm():
    brass_, copper, steel_, dk, cyan, ember_ = 'd09a4a', 'b8683a', '7d8796', '3a2e2a', '6ff2ff', 'ff8a3a'
    s = dome(166, 25, 25, 24.6, 27.4, n=16, steps=5, cols=rib(brass_, copper), under=dk)
    band(165, 4.5, 25.2, 24.8, 27.6, th=1.3, n=16, cols=steel_)
    for k in range(16):
        a = tau*(k+.5)/16
        for t in (.2, .5):
            p, nv = s(a, t, .3)
            box(p.x, p.y, p.z, 1, 1, 1, dk)
    for sx in (-1, 1):
        p, nv = s(sx*.42, .42)
        m = len(verts)
        sweep([ring(-.5, 5, 5, n=10), ring(3.4, 5, 5, n=10), ring(3.4, 3.6, 3.6, n=10)], [steel_, brass_], cap0=steel_, cap1=False)
        sweep([ring(2, 3.6, 3.6, n=10), ring(3.0, 3.6, 3.6, n=10)], cyan, cap0=False)
        move(m, tuple(p), tuple(nv + Vector((0, -.6, -.2))))
    tube([s(-.42, .42, 2)[0], s(0, .46, 2.8)[0], s(.42, .42, 2)[0]], .9, dk, n=4)
    # gears
    for sx, r0, zc, yc in ((1, 9, 176, 4), (-1, 6, 180, 6)):
        m = len(verts)
        teeth = 12 if r0 > 7 else 9
        outline = []
        for k in range(teeth*2):
            rr = r0 + (1.6 if k % 2 else 0)
            for j in (0, 1):
                t = tau*(k + j*.999)/(teeth*2)
                outline.append((rr*cos(t), rr*sin(t)))
        sweep([[(x, y, -1.2) for x, y in outline], [(x, y, 1.2) for x, y in outline]], steel_)
        sweep([ring(1.1, r0*.45, r0*.45, n=8), ring(2.2, r0*.3, r0*.3, n=8)], ember_ if sx > 0 else brass_)
        move(m, (sx*25.5, yc, zc), (sx, 0, 0))
    tube([(0, 6, 189), (0, 6, 198)], [1.2, 1], steel_, n=6)
    for k in range(3):
        t = tau*k/3
        blade((0, 6, 198), (13*cos(t), 6 + 13*sin(t), 199.5), 2.6, copper, bend=(0, 0, 1))
    blob((0, 6, 199.5), 1.8, cyan, n=6)
    tube([(-14, 18, 182), (-16, 22, 192), (-16, 22, 197)], [1.4, 1.4, 1.2], copper, n=6)
    blob((-16, 22, 197.5), 1.4, ember_, n=6)


def serpent_crown():
    jade_, jade2, gold_, belly, ember_, cloth = '2f9e78', '1b6b5a', 'ffbd50', 'f0d27a', 'ff6a2a', '173b3c'
    dome(167, 22, 23.6, 23.2, 26, n=12, cols=rib(cloth, '1f4a4a'), under=cloth)
    band(166.5, 4, 23.8, 23.4, 26.2, th=1.3, n=14, cols=gold_)
    path, radii = [], []
    steps = 26
    for k in range(steps):
        t = k/(steps-1)
        a = pi + 2.1*pi*t
        z = 170 + 12*t
        path.append(at(a, z, 26.6 - 3*t, 26.4 - 2*t, 29 - 3*t))
        radii.append(.8 + 2.4*min(1, t*4))
    rise = [(0, -24.5, 186), (0, -26, 192), (0, -25.5, 198)]
    path += rise
    radii += [3.1, 3.2, 3.2]
    scales = lambda k, i: belly if i in (0, 1, 7) else (jade_ if (i + k) % 2 else jade2)
    tube(path, radii, scales, n=8, up=(0, 0, -1))
    hoodp = Vector((0, -25.5, 200))
    for sx in (-1, 1):
        patch([(0, -24, 196), (sx*9, -24.5, 201), (sx*10, -25, 207), (sx*3, -26.5, 210), (0, -26, 205)], jade_)
        patch([(sx*1.5, -26.3, 199), (sx*6, -26.5, 202), (sx*6, -26.8, 205.5), (sx*1.5, -27, 205)], belly)
        gem((sx*2.8, -29.7, 213.6), (sx*.5, -1, .3), .9, ember_, n=4)
    head = [(0, -25.6, 207), (0, -27.5, 212), (0, -31.5, 213.8), (0, -35, 213.6)]
    tube(head, [3, 3.4, 2.6, 1.2], [jade_, jade2, jade_], n=8, squash=.6, up=(1, 0, 0))
    gem((0, -25.5, 211), (0, -1, 0), 1.6, gold_, n=6)
    tube([(0, -35, 213), (0, -38, 212), (0, -39.5, 213.5)], [.3, .25, .1], ember_, n=3)


ITEMS = [knit_cap, felt_hat, trapper_cap, kettle_helm, kerchief, archer_cap, fur_hat, wool_cowl,
         tricorn, turban, wolf_hood, golden_straw_hat, sallet, beret, mail_coif, toadstool,
         winged_helm, mitre, morion, spellbinder, lacquer_helm, moon_diadem, ramhorn, capotain,
         sun_crown, dragon_helm, frost_crown, phoenix_helm, astral_hood, antler_crown, clockwork_helm, serpent_crown]

for index, build in enumerate(ITEMS, start=4):
    build()
    part('Hood'+str(index), show=False)
