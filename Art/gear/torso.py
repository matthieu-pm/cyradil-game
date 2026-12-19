# Torso gear, items 3..34: Tunic{i}{sex}, Panel{i}{0,1} and Sleeve{i} for each.
# Runs inside hero.py's namespace (part, loft, rod, patch, poly, bridge, box, Vector, palettes).
# Every item is built from its own construction (cut, collar, sleeve, waist, skirt) so the
# set reads apart by silhouette first and colour second.
from math import sin, cos, tau, floor, ceil, hypot, radians

# ================================================================ body helpers
# The body is an octagon turned half a step so the chest has a flat front face.
N = 8
BASE = [(90, 17, 13), (108, 13.5, 10.5), (126, 14.5, 10.5), (137, 18.5, 11.5), (146, 9.5, 7.5)]


def lerp3(a, b, f):
    return tuple(p+(q-p)*f for p, q in zip(a, b))


def vtx(w, d, k):
    a = (k+.5)*tau/N
    return w*sin(a), -d*cos(a)


def fit(sex, R):
    """Narrow the waist for the female body exactly like the stock tunic does."""
    return [(z, w-(2*sex if 100 <= z <= 130 else sex if 130 < z <= 140 else 0), d) for z, w, d in R]


def cyc(pal, n):
    pal = pal if isinstance(pal, list) else [pal]
    return [pal[i % len(pal)] for i in range(n)]


def hull(R, pal):
    pal = cyc(pal, len(R)-1)
    last = None
    for j, (z, w, d) in enumerate(R):
        ring = [(*vtx(w, d, k), z) for k in range(N)]
        if last:
            bridge(last, ring, pal[j-1])
        else:
            poly(ring[::-1], pal[0])
        last = ring
    poly(last, pal[-1])


def size(R, z):
    if z <= R[0][0]:
        return R[0][1:3]
    for (z0, w0, d0), (z1, w1, d1) in zip(R, R[1:]):
        if z <= z1:
            f = (z-z0)/(z1-z0)
            return w0+(w1-w0)*f, d0+(d1-d0)*f
    return R[-1][1:3]


def dense(R, step):
    """Resample a profile every `step` cm so alternating colours read as rows (mail, quilting)."""
    z0, z1 = R[0][0], R[-1][0]
    zs = {z for z, _, _ in R} | {z0+step*i for i in range(1, int((z1-z0)/step)+1) if z0+step*i < z1-.6}
    return [(z, *size(R, z)) for z in sorted(zs)]


def ribhull(R, ribs, bulge, pal):
    """Elliptic hull with vertical padded channels (quilting)."""
    pal = cyc(pal, len(R)-1)
    rows = []
    for z, w, d in R:
        rows.append([((w+(bulge if k % 2 else 0))*sin(tau*(k+.5)/(2*ribs)),
                      -(d+(bulge if k % 2 else 0))*cos(tau*(k+.5)/(2*ribs)), z) for k in range(2*ribs)])
    poly(rows[0][::-1], pal[0])
    for j in range(len(rows)-1):
        bridge(rows[j], rows[j+1], pal[j])
    poly(rows[-1], pal[-1])


def fnorm(w, d, k):
    (x0, y0), (x1, y1) = vtx(w, d, k), vtx(w, d, k+1)
    L = hypot(x1-x0, y1-y0)
    return (y1-y0)/L, -(x1-x0)/L


def surf(R, z, t, off=0):
    """Point on the body surface at height z; t walks the octagon (t=-.5 is chest centre, 3.5 the back)."""
    w, d = size(R, z)
    k = floor(t)
    f = t-k
    if f > 1-1e-6:
        k, f = k+1, 0
    (x0, y0), (x1, y1) = vtx(w, d, k), vtx(w, d, k+1)
    nx, ny = fnorm(w, d, k)
    if f < 1e-6:
        px, py = fnorm(w, d, k-1)
        dot = 1+nx*px+ny*py
        nx, ny = (nx+px)/dot, (ny+py)/dot
    return (x0+(x1-x0)*f+nx*off, y0+(y1-y0)*f+ny*off, z)


def tx(R, z, x, back=False):
    w, d = size(R, z)
    for k in ((2, 3, 4) if back else (-2, -1, 0)):
        x0, x1 = vtx(w, d, k)[0], vtx(w, d, k+1)[0]
        if (x >= x1 if back else x <= x1) or k == (4 if back else 0):
            return k+max(0, min(1, (x-x0)/(x1-x0)))


def fp(R, x, z, off=0, back=False):
    return surf(R, z, tx(R, z, x, back), off)


def shell(R, t0, t1, z0, z1, off, col, edge=None, n=None):
    """A plate hugging the body between t0..t1 (numbers or (bottom, top) pairs) and z0..z1."""
    ta = t0 if isinstance(t0, tuple) else (t0, t0)
    tb = t1 if isinstance(t1, tuple) else (t1, t1)
    zs = [z0]+[z for z, *_ in R if z0+.5 < z < z1-.5]+[z1]
    n = n or max(1, ceil(max(tb[0]-ta[0], tb[1]-ta[1])*2-1e-6))

    def at(u, z, o):
        f = (z-z0)/(z1-z0)
        a = ta[0]+(ta[1]-ta[0])*f
        b = tb[0]+(tb[1]-tb[0])*f
        return surf(R, z, a+(b-a)*u, o)
    grid = [[at(i/n, z, off) for i in range(n+1)] for z in zs]
    for lo, hi in zip(grid, grid[1:]):
        for i in range(n):
            poly((lo[i], lo[i+1], hi[i+1], hi[i]), col)
    if edge:
        # a garment shell laid on its own profile (off 0) folds its rim inwards to show cloth thickness
        inner = [[at(i/n, z, off*.2 if off else -.6) for i in range(n+1)] for z in zs]
        rims = [(grid[0], inner[0]), (grid[-1], inner[-1])]
        if max(tb[0]-ta[0], tb[1]-ta[1]) < 8-1e-6:
            rims += [([r[0] for r in grid], [r[0] for r in inner]), ([r[-1] for r in grid], [r[-1] for r in inner])]
        for out, inn in rims:
            for i in range(len(out)-1):
                patch((out[i], out[i+1], inn[i+1], inn[i]), edge)


def band(R, z0, z1, off, col, edge=None):
    shell(R, 0, 8, z0, z1, off, col, edge, 16)


def xplate(R, xb, xt, z0, z1, off, col, edge=None, back=False, n=None):
    """Plate given by x extents at the bottom (xb) and top (xt), on the chest or the back."""
    tb = (tx(R, z0, xb[0], back), tx(R, z1, xt[0], back))
    te = (tx(R, z0, xb[1], back), tx(R, z1, xt[1], back))
    if back:
        tb, te = te, tb
    shell(R, tb, te, z0, z1, off, col, edge, n)


def deco(R, pts, off, col, back=False):
    patch([fp(R, x, z, off, back) for x, z in pts], col)


def lamellae(R, z0, z1, rows, per, off, pal, lace, t0=0, t1=8):
    h = (z1-z0)/rows
    for j in range(rows):
        zb = z0+j*h
        o = off+j*.12
        for i in range(per):
            a = t0+(t1-t0)*(i+.06)/per
            b = t0+(t1-t0)*(i+.94)/per
            m = (a+b)/2
            col = pal[(i+j) % len(pal)]
            poly((surf(R, zb, a, o), surf(R, zb, m, o+.2), surf(R, zb+h*.94, m, o+.2), surf(R, zb+h*.94, a, o)), col)
            poly((surf(R, zb, m, o+.2), surf(R, zb, b, o), surf(R, zb+h*.94, b, o), surf(R, zb+h*.94, m, o+.2)), col)
        if lace:
            shell(R, t0, t1, zb+h*.42, zb+h*.58, o+.35, lace)


def scales(R, z0, z1, rows, per, off, pal, t0=0, t1=8, length=1.45, step=.18):
    h = (z1-z0)/rows
    for j in range(rows):
        zt = z1-j*h
        zb = zt-h*length
        o = off+(rows-j)*step
        shift = .5 if j % 2 else 0
        for i in range(per):
            a = t0+(t1-t0)*(i+shift)/per
            b = t0+(t1-t0)*(i+shift+1)/per
            if b > t1+1e-6:
                continue
            m = (a+b)/2
            poly((surf(R, zt, a, o), surf(R, zt-h*.7, a, o+.3), surf(R, zb, m, o+.5),
                  surf(R, zt-h*.7, b, o+.3), surf(R, zt, b, o)), pal[(i+j) % len(pal)])


# ------------------------------------------------------- free-standing forms
def ell(zf, zb, w, d, ox=0, oy=0):
    """Ring around (ox, oy): a=0 is the front, tau/4 the +x side; z slopes from zf (front) to zb (back)."""
    return lambda a: (ox+w*sin(a), oy-d*cos(a), zf+(zb-zf)*(1-cos(a))/2)


def mixr(r1, r2, f):
    return lambda a: lerp3(r1(a), r2(a), f)


def sweep(rings, pal, n=16, a0=0., a1=1., double=True):
    """Bridge rings (callables or ell() tuples) over the arc a0..a1 of a turn. Returns the point rows."""
    full = a1-a0 >= 1-1e-9
    m = n if full else n+1
    rows = []
    for r in rings:
        f = r if callable(r) else ell(*r)
        rows.append([f(tau*(a0+(a1-a0)*k/n)) for k in range(m)])
    pal = pal if isinstance(pal, list) else [pal]
    for j in range(len(rows)-1):
        lo, hi = rows[j], rows[j+1]
        c = pal[j % len(pal)]
        for k in range(n):
            k1 = (k+1) % m
            col = c[k % len(c)] if isinstance(c, list) else c
            (patch if double else poly)((lo[k], lo[k1], hi[k1], hi[k]), col)
    return rows


def fringe(row, drop, out, pal, centre=(0, 0)):
    """Tufts or tongues (negative drop) off a row of points, pushed away from centre."""
    for k in range(len(row)-1):
        p, q = Vector(row[k]), Vector(row[k+1])
        if (p-q).length < 1e-4:
            continue
        m = (p+q)/2
        rad = Vector((m.x-centre[0], m.y-centre[1], 0))
        rad = rad.normalized() if rad.length > 1e-6 else Vector((0, -1, 0))
        patch((p, q, m+rad*out+Vector((0, 0, -drop))), pal[k % len(pal)])


def ruffle(zf, zb, w, d, width, count, pal, amp=1.3):
    """Pleated ruff: a zigzag disc round the neck."""
    inner = ell(zf, zb, w, d)
    outer = ell(zf, zb, w+width, d+width)
    for k in range(2*count):
        a0, a1 = tau*k/(2*count), tau*(k+1)/(2*count)
        up = amp if k % 2 else -amp
        q0, q1 = outer(a0), outer(a1)
        patch((inner(a0), inner(a1), (*q1[:2], q1[2]-up), (*q0[:2], q0[2]+up)), pal[k % len(pal)])


def torus(zf, zb, w, d, r, pal, n=16, m=6):
    path = ell(zf, zb, w, d)
    rows = []
    for k in range(n):
        a = tau*k/n
        c = Vector(path(a))
        out = Vector((sin(a), -cos(a), 0))
        rows.append([c+out*r*cos(tau*j/m)+Vector((0, 0, r*1.1*sin(tau*j/m))) for j in range(m)])
    for k in range(n):
        bridge(rows[k-1], rows[k], pal[k % len(pal)])


def hoop(c, u, v, r0, r1, pal, n=16):
    """Flat ring in the plane spanned by u, v (their lengths set the radii), scaled r0..r1."""
    c, u, v = Vector(c), Vector(u), Vector(v)
    for k in range(n):
        a0, a1 = tau*k/n, tau*(k+1)/n
        d0, d1 = u*cos(a0)+v*sin(a0), u*cos(a1)+v*sin(a1)
        patch((c+d0*r0, c+d1*r0, c+d1*r1, c+d0*r1), pal[k % len(pal)])


def orb(c, r, pal, n=6):
    x, y, z = c
    loft([(z-r*.96, r*.28, r*.28, x, y), (z-r*.6, r*.8, r*.8, x, y), (z, r, r, x, y),
          (z+r*.6, r*.8, r*.8, x, y), (z+r*.96, r*.28, r*.28, x, y)], cyc(pal, 4), n)


def gem(p, r, col, hi, depth=1.6, dirn=(0, -1, 0)):
    nx, ny, nz = dirn
    L = hypot(nx, ny) or 1
    u = Vector((-ny/L, nx/L, 0))*r
    v = Vector((0, 0, r*1.25))
    p = Vector(p)
    tip = p+Vector(dirn)*depth
    ring = [p-u, p-v, p+u, p+v]
    for i in range(4):
        patch((ring[i-1], ring[i], tip), hi if i % 2 else col)


def stud(p, r, col):
    box(p[0], p[1], p[2], r, r, r, col)


def leaf(p, along, side, col, col2=None):
    p, a, s = Vector(p), Vector(along), Vector(side)
    if col2:
        patch((p, p+a*.45+s, p+a), col)
        patch((p, p+a, p+a*.45-s), col2)
    else:
        patch((p, p+a*.45+s, p+a, p+a*.45-s), col)


def crystal(base, d, L, r, col, tip):
    base, d = Vector(base), Vector(d).normalized()
    mid = base+d*L*.72
    rod(base, mid, r, r*.92, col, 5)
    rod(mid, base+d*L, r*.92, .06, tip, 5)


def chain(pts, r0, r1, col, sides=5):
    for i in range(len(pts)-1):
        f0, f1 = i/(len(pts)-1), (i+1)/(len(pts)-1)
        rod(pts[i], pts[i+1], r0+(r1-r0)*f0, r0+(r1-r0)*f1, col, sides)


def ruff(cx, cy, z, w, d, count, drop, out, pal, phase=0, arc=(0, 1)):
    """Fur/feather tufts around an ellipse: triangles hanging outward and down."""
    for i in range(count):
        a0 = tau*(arc[0]+(arc[1]-arc[0])*(i+phase)/count)
        a1 = tau*(arc[0]+(arc[1]-arc[0])*(i+1+phase)/count)
        am = (a0+a1)/2
        p0 = (cx+w*sin(a0), cy-d*cos(a0), z)
        p1 = (cx+w*sin(a1), cy-d*cos(a1), z)
        tip = (cx+(w+out)*sin(am), cy-(d+out)*cos(am), z-drop)
        patch((p0, p1, tip), pal[i % len(pal)])


# =============================================================== panel helpers
# Panels hang from the hips (z 104). A curve is four points round one leg: front centre,
# front-side corner, back-side corner, back centre. u runs 0..1 along it (corners at 1/3
# and 2/3), v runs from the hip (0) to the hem curve (1).
HIP = [(1.5, -14.5, 104), (15, -9.5, 104), (15.5, 9, 105), (1.5, 12.5, 105)]


def hem(z, flare=0, fy=0, by=0, rise=4, inner=1.5):
    s = 22+flare
    return [(inner, -17-fy, z), (s, -11-fy*.5, z+rise), (s-1, 12+by*.5, z+rise), (inner, 15+by, z)]


def on(c, u):
    s = min(max(u, 0), 1)*3
    k = min(int(s), 2)
    return lerp3(c[k], c[k+1], s-k)


def segn(c, k):
    (x0, y0, _), (x1, y1, _) = c[k], c[k+1]
    L = hypot(x1-x0, y1-y0)
    return (y1-y0)/L, -(x1-x0)/L


def norm_at(c, u):
    s = min(max(u, 0), 1)*3
    k = min(int(s), 2)
    f = s-k
    nx, ny = segn(c, k)
    j = k-1 if f < 1e-6 and k > 0 else k+1 if f > 1-1e-6 and k < 2 else None
    if j is not None:
        px, py = segn(c, j)
        L = hypot(nx+px, ny+py)
        nx, ny = (nx+px)/L, (ny+py)/L
    return nx, ny


def P(x, u, v, lo, off=0, hi=HIP):
    p = lerp3(on(hi, u), on(lo, u), v)
    nx, ny = norm_at(hi, u)
    return (x*(p[0]+nx*off), p[1]+ny*off, p[2])


def fn(v, u0, u1):
    if callable(v):
        return v
    if isinstance(v, tuple):
        return lambda u: v[0]+(v[1]-v[0])*(u-u0)/(u1-u0)
    return lambda u: v


def cloth(x, u0, u1, v0, v1, col, lo, off=0, hi=HIP, n=1):
    """Strip of skirt; v0/v1/off may be numbers, (at u0, at u1) pairs or functions of u."""
    f0, f1, fo = fn(v0, u0, u1), fn(v1, u0, u1), fn(off, u0, u1)
    cuts = sorted({u0, u1} | {c for c in (1/3, 2/3) if u0+1e-6 < c < u1-1e-6} |
                  {u0+(u1-u0)*i/n for i in range(1, n)})
    for ua, ub in zip(cuts, cuts[1:]):
        if ub-ua < 1e-5:
            continue
        patch((P(x, ua, f0(ua), lo, fo(ua), hi), P(x, ub, f0(ub), lo, fo(ub), hi),
               P(x, ub, f1(ub), lo, fo(ub), hi), P(x, ua, f1(ua), lo, fo(ua), hi)), col)


def shape(x, uvs, col, lo, off=0, hi=HIP):
    patch([P(x, q[0], q[1], lo, q[2] if len(q) > 2 else off, hi) for q in uvs], col)


def pleats(x, u0, u1, count, v0, v1, pal, lo, depth=1, off=0, hi=HIP):
    for i in range(count):
        a = u0+(u1-u0)*i/count
        b = u0+(u1-u0)*(i+1)/count
        m = (a+b)/2
        cloth(x, a, m, v0, v1, pal[0], lo, (off, off+depth), hi)
        cloth(x, m, b, v0, v1, pal[1], lo, (off+depth, off), hi)


def teeth(x, u0, u1, v, depth, count, col, lo, off=0, hi=HIP):
    for i in range(count):
        a = u0+(u1-u0)*i/count
        b = u0+(u1-u0)*(i+1)/count
        shape(x, [(a, v), (b, v), ((a+b)/2, v+depth)], col if isinstance(col, str) else col[i % len(col)], lo, off, hi)


def pscales(x, u0, u1, v0, v1, rows, per, lo, off, pal, step=.25, length=1.5, hi=HIP):
    h = (v1-v0)/rows
    w = (u1-u0)/per
    for j in range(rows):
        vt = v0+j*h
        vb = vt+h*length
        o = off+(rows-j)*step
        sh = .5 if j % 2 else 0
        for i in range(-1, per):
            a = max(u0, u0+w*(i+sh))
            b = min(u1, u0+w*(i+sh+1))
            if b-a < w*.4:
                continue
            m = (a+b)/2
            shape(x, [(a, vt, o), (b, vt, o), (b, vt+h*.8, o+.25), (m, vb, o+.4), (a, vt+h*.8, o+.25)],
                  pal[(i+j) % len(pal)], lo, 0, hi)


# ============================================================== sleeve helpers
# Arm-local: shoulder at the top (z ~3), elbow at z -31, the arm leans out (+x) as it goes down.
AX = [(6, 0, 0), (3, 0, 0), (-3, 1, 0), (-10, 2, 0), (-18, 3, 0), (-31, 5, -2), (-40, 6, -3), (-80, 7, -4)]


def ax(z):
    if z >= AX[0][0]:
        return AX[0][1:]
    for (z0, x0, y0), (z1, x1, y1) in zip(AX, AX[1:]):
        if z >= z1:
            f = (z-z0)/(z1-z0)
            return x0+(x1-x0)*f, y0+(y1-y0)*f
    return AX[-1][1:]


def A(z, w, d, a, dx=0, dy=0):
    cx, cy = ax(z)
    return (cx+dx+w*sin(a), cy+dy-d*cos(a), z)


def arm(rings, pal, n=10, phase=0):
    """Closed sleeve loft following the arm; rings (z, w, d[, dx, dy]) bottom to top."""
    pal = cyc(pal, len(rings)-1)
    last = None
    for j, (z, w, d, *o) in enumerate(rings):
        dx, dy = o or (0, 0)
        ring = [A(z, w, d, tau*(i+phase)/n, dx, dy) for i in range(n)]
        if last:
            bridge(last, ring, pal[j-1])
        else:
            poly(ring[::-1], pal[0])
        last = ring
    poly(last, pal[-1])


def apatch(rings, a0, a1, n, pal):
    """Open sheet round the arm. rings (z, w, d[, tilt, dx, inner w]); a: 0 front, .25 outside, .5 back.
    tilt lifts the outer half of a ring so pauldron rims flare upward."""
    rows = []
    for z, w, d, *o in rings:
        tilt = o[0] if len(o) > 0 else 0
        dx = o[1] if len(o) > 1 else 0
        win = o[2] if len(o) > 2 else w
        cx, cy = ax(z)
        row = []
        for k in range(n+1):
            a = tau*(a0+(a1-a0)*k/n)
            s = sin(a)
            row.append((cx+dx+(w if s >= 0 else win)*s, cy-d*cos(a), z+tilt*max(0, s)))
        rows.append(row)
    for j in range(len(rows)-1):
        for k in range(n):
            patch((rows[j][k], rows[j][k+1], rows[j+1][k+1], rows[j+1][k]), pal[j % len(pal)])
    return rows


def dome(rings, pal, x=1.5, n=8, y=0):
    loft([(z, w, d, x, y) for z, w, d in rings], cyc(pal, len(rings)-1), n)


def lame(z, h, w, col, x=1.5, k=.88, d=None, n=8, y=0):
    d = d or w*1.04
    loft([(z, w, d, x, y), (z+h, w*k, d*k, x, y)], [col], n)


def ring_on(z, h, w, col, n=10):
    arm([(z, w, w*1.08), (z+h, w, w*1.08)], [col], n)


def arm_teeth(z, w, d, count, drop, col, dx=0, out=.5):
    for i in range(count):
        a0, a1 = tau*i/count, tau*(i+1)/count
        patch((A(z, w, d, a0, dx), A(z, w, d, a1, dx), A(z-drop, w+out, d+out, (a0+a1)/2, dx)),
              col if isinstance(col, str) else col[i % len(col)])


def spiral(z0, z1, turns, width, rad, col, steps=8, a0=0):
    total = max(1, int(turns*steps))
    for i in range(total):
        q = []
        for s in (i/total, (i+1)/total):
            z = z0+(z1-z0)*s
            a = tau*(a0+turns*s)
            r = rad(z)
            q.append((A(z, r, r*1.06, a), A(z+width, r, r*1.06, a)))
        patch((q[0][0], q[1][0], q[1][1], q[0][1]), col)


def fitted(top, cuff, pal=None, w=1.0):
    """Plain sleeve: shoulder colour `top`, elbow cuff colour `cuff`."""
    arm([(-31, 4.7*w, 5.3*w), (-28.5, 5.0*w, 5.6*w), (-27, 4.8*w, 5.4*w), (-8, 5.6*w, 6.2*w),
         (-1, 6.4*w, 7*w), (4, 4.2, 5.6)], pal or [cuff, cuff, top, top, top])


# ================================================================== the items
# ================ Common: plain garments, each a different cut ================
# 3 Hempen smock: loose tent smock, gathered yoke, balloon sleeves, wide flared hem, no belt.
def t3(sex):
    A_, B, C, K = 'c9b48a', 'b19d72', '9c865c', '6b4a2e'
    R = fit(sex, [(90, 19.5, 15), (104, 16.6, 12.8), (126, 15.2, 11), (137, 18.7, 11.7), (146, 9.6, 7.6)])
    hull(R, [A_])
    for k in range(16):
        t = k*.5+.25
        shell(R, t-.09, t+.09, 126.6, 136, .45, B)
    band(R, 125, 126.6, .55, C)
    sweep([(145.2, 146.5, 9.9, 7.9), (146.4, 147.7, 9.9, 7.9)], [K], 12)
    for s in (-1, 1):
        rod((s*1.3, -8.3, 145.3), (s*2.8, -11.6, 133), .35, .35, K, 4)
        box(s*2.8, -11.7, 132.5, 1.3, 1.3, 1.6, K)


def p3(x):
    A_, B, C = 'c9b48a', 'b19d72', '9c865c'
    lo = hem(58, 7, 3, 3, 3)
    pleats(x, 0, 1, 5, 0, 1, [A_, B], lo, .9)
    cloth(x, 0, 1, .91, 1, C, lo, 1.0, n=6)


def s3():
    A_, B, K = 'c9b48a', 'b19d72', '6b4a2e'
    arm([(-31, 4.7, 5.3), (-28, 5.0, 5.6), (-26.5, 7.4, 7.8), (-20, 8.8, 9.2), (-10, 8.9, 9.3),
         (-2, 7.6, 8), (4, 4.2, 5.6)], [K, B, A_, A_, A_, A_])


# 4 Wool poncho: square blanket worn as a diamond, striped and fringed, over a plain shirt.
def t4(sex):
    W, D, S1, S2, F, U = 'a8743a', '8a5c2c', 'e6d2a6', '4e3324', 'eadbb8', 'cdbfa0'
    R = fit(sex, BASE)
    hull(R, [U])
    corners = [(0, -18.5, 79), (33.5, -1, 114), (0, 16.5, 85), (-33.5, -1, 114)]

    def edge(a):
        s = (a/tau) % 1*4
        k = int(s+1e-9) % 4
        return lerp3(corners[k], corners[(k+1) % 4], s-int(s+1e-9))
    neck = ell(145.5, 147.3, 10.4, 8.4)
    sh = ell(141.4, 143, 24, 14.2)
    rows = sweep([neck, sh, mixr(sh, edge, .55), mixr(sh, edge, .64), mixr(sh, edge, .78),
                  mixr(sh, edge, .86), edge], [W, W, S1, D, S2, W], 24)
    fringe(rows[-1], 2.8, .3, [F])
    for s in (-1, 1):
        rod((s*1.5, -9, 145), (s*2.2, -12.6, 138), .3, .3, S2, 4)


def p4(x):
    cloth(x, 0, 1, 0, 1, 'cdbfa0', hem(92, 1, 0, 0, 2), n=3)


def s4():
    U, Ud = 'cdbfa0', 'b3a684'
    arm([(-31, 4.7, 5.3), (-28.5, 5.0, 5.6), (-27, 4.8, 5.4), (-8, 5.5, 6.1), (-2, 5.9, 6.5), (1.5, 3.6, 4.8)],
        [Ud, Ud, U, U, U])


# 5 Laced jerkin: sleeveless leather vest with big armholes over a white blouse, wide belt.
def t5(sex):
    L, D, W, Wd, K = '8a5532', '5e3820', 'ece3cf', 'cdc1a7', '3a2416'
    R = fit(sex, BASE)
    hull(R, [W, Wd, W, W])
    V = fit(sex, [(93, 17.4, 13.5), (108, 14.3, 11.2), (126, 15.3, 11.2), (137, 19.3, 12.3), (145, 11, 8.6)])
    shell(V, -.38, 7.38, 93, 124, 0, L, D, 16)
    shell(V, -.38, (1.0, .55), 124, 144.5, 0, L, D)
    shell(V, (7.0, 7.45), 7.38, 124, 144.5, 0, L, D)
    shell(V, (2.0, 2.45), (5.0, 4.55), 124, 144.5, 0, L, D)
    for s in (-1, 1):
        f, b = fp(V, 7*s, 144.5), fp(V, 7*s, 144.5, back=True)
        g, c = fp(V, 10.8*s, 144.5), fp(V, 10.8*s, 144.5, back=True)
        patch((f, g, (g[0], 0, 147.2), (f[0], 0, 147.2)), L)
        patch((b, c, (g[0], 0, 147.2), (f[0], 0, 147.2)), L)
    for z in range(98, 138, 5):
        rod(fp(V, -2, z, .3), fp(V, 2, z+2.5, .3), .3, .3, K, 4)
        rod(fp(V, 2, z, .3), fp(V, -2, z+2.5, .3), .3, .3, K, 4)
    deco(R, [(-3.4, 146), (3.4, 146), (0, 136)], .35, Wd)
    for s in (-1, 1):
        patch((fp(V, 2.5*s, 145.5, .6), fp(V, 9*s, 142.5, .8), fp(V, 4.5*s, 138.5, .9)), W)
    band(V, 99, 104.5, .9, K)
    p = fp(V, 0, 101.7, 1.4)
    box(p[0], p[1], p[2], 4, 1, 5, 'c9a050')
    box(p[0], p[1]-.4, p[2], 2.2, 1, 3, K)


def p5(x):
    cloth(x, 0, .42, 0, (1, .8), 'ece3cf', hem(76, 2, 1, 1, 3), n=2)
    cloth(x, .47, 1, 0, .8, 'ece3cf', hem(76, 2, 1, 1, 3), n=2)
    cloth(x, 0, .22, 0, (.42, .25), '8a5532', hem(76, 2, 1, 1, 3), .6)


def s5():
    W, Wd, L = 'ece3cf', 'cdc1a7', '5e3820'
    arm([(-31, 4.9, 5.4), (-28.6, 5.2, 5.7), (-28, 8.2, 8.6), (-22, 9.2, 9.6), (-12, 7.6, 8.1), (-3, 6.6, 7.1),
         (4, 4.3, 5.7)], [L, L, W, W, W, W], 12)


# 6 Padded jack: thick boxy coat with vertical quilt channels, toggles and a padded stand collar.
def t6(sex):
    A_, B, C, T = 'b89a5a', 'a3854a', '7a6236', '5a4428'
    R = fit(sex, [(89, 19.2, 14.8), (108, 16.2, 12.6), (126, 16.8, 12.6), (137, 20.4, 13.2), (146, 10.6, 8.5)])
    ribhull(R, 12, 1.1, [A_])
    for z in (101, 113, 125):
        band(R, z, z+.7, 1.1, C)
    sweep([(140.5, 141.5, 11.2, 9.1), (145.6, 149.8, 11.8, 9.6), (146.3, 150.4, 10.4, 8.3), (144, 148, 9.5, 7.7)],
          [A_, B, A_], 14)
    for z in (97, 107, 117, 128, 138):
        p = fp(R, 0, z, 1.8)
        box(p[0], p[1], p[2], 3.8, 1.3, 1.3, T)


def p6(x):
    A_, B, C = 'b89a5a', 'a3854a', '7a6236'
    lo = hem(56, 0, 0, 0, 2)
    pleats(x, .12, 1, 5, 0, 1, [A_, B], lo, .9, .3)
    cloth(x, .12, 1, .95, 1, C, lo, 1.3, n=6)
    cloth(x, .1, .12, 0, 1, C, lo, .8)


def s6():
    A_, B = 'b89a5a', 'a3854a'
    rings = [(-31, 5.2, 5.8)]
    for j, z in enumerate(range(-29, 2, 3)):
        r = 7.0 if j % 2 == 0 else 6.0
        rings.append((z, r, r*1.08))
    rings.append((4.5, 4.4, 5.8))
    arm(rings, [B, A_])


# 7 Smith's apron: heavy leather bib apron on neck strap over a plain shirt, long front flap only.
def t7(sex):
    S, Sd, L, Ld, M = '8f9a8c', '75806f', '6e4228', '4f2e1b', 'b08a5a'
    R = fit(sex, BASE)
    hull(R, [S, Sd, S, S])
    xplate(R, (-9.5, 9.5), (-6.2, 6.2), 103, 139, 1.4, L, Ld)
    deco(R, [(-5, 116), (5, 116), (5, 124), (-5, 124)], 2.0, Ld)
    rod(fp(R, -2.5, 123, 2.2), fp(R, -3.2, 130, 2.6), .45, .35, M, 4)
    rod(fp(R, 2.2, 123, 2.2), fp(R, 2.8, 128.5, 2.5), .55, .55, 'c7c2b6', 4)
    for s in (-1, 1):
        a = fp(R, 5.6*s, 139, 1.5)
        b = (7.6*s, -5.5, 146.6)
        c = (6.5*s, 4.5, 146.6)
        rod(a, b, .6, .6, Ld, 4)
        rod(b, c, .6, .6, Ld, 4)
        patch([fp(R, 1.0*s, 146, .4), fp(R, 5.5*s, 145, .7), fp(R, 3.2*s, 140.5, .9)], Sd)
        rod(fp(R, 1.2*s, 105, 1.6, back=True), (3.5*s, 14.6, 91), .45, .4, Ld, 4)
    band(R, 104, 106.4, 1.3, Ld)


def p7(x):
    S, L, Ld = '8f9a8c', '6e4228', '4f2e1b'
    cloth(x, .3, 1, 0, 1, S, hem(91, 1, 0, 0, 2), n=2)
    lo = hem(50, -4, 1.5, 0, 0)
    cloth(x, 0, 1/3, 0, 1, L, lo, .6, n=2)
    cloth(x, 0, 1/3, .95, 1, Ld, lo, .8, n=2)
    cloth(x, .31, 1/3, 0, 1, Ld, lo, .8)


def s7():
    S, Sd = '8f9a8c', '75806f'
    arm([(-31, 4.6, 5.1), (-29.5, 6.6, 7.1), (-25.5, 6.7, 7.2), (-24, 5.3, 5.8), (-8, 5.6, 6.2),
         (-1, 6.4, 7), (4, 4.1, 5.5)], [Sd, Sd, Sd, S, S, S])


# 8 Crossfold tunic: diagonal wrap closing at the left hip, tied sash, short square sleeves.
def t8(sex):
    A_, B, C, S, Sd = '3d4f73', '2f3e5c', '7c8fb6', 'c9a14a', 'a3802f'
    R = fit(sex, BASE)
    hull(R, [A_, B, A_, A_])
    xplate(R, (-13.5, 12.5), (-11, -3.5), 101, 145.5, .7, A_)
    xplate(R, (9.6, 12.9), (-6.8, -3.5), 101, 145.8, 1.1, C)
    xplate(R, (-3.5, -.5), (1.5, 4.5), 128, 146, .35, C)
    band(R, 101, 108.5, 1.5, S)
    p = fp(R, -11.5, 104.6, 2.6)
    box(p[0], p[1], p[2], 3.6, 3, 4.4, Sd)


def p8(x):
    A_, B, C, S, Sd = '3d4f73', '2f3e5c', '7c8fb6', 'c9a14a', 'a3802f'
    if x > 0:
        lo = hem(56, 5, 3, 2, 10)
        cloth(x, 0, 1, 0, 1, A_, lo, 0, n=3)
        cloth(x, 0, .05, 0, 1, C, lo, .3)
        cloth(x, 0, 1, .94, 1, B, lo, .3, n=3)
    else:
        lo = hem(74, 3, 2, 1, 4)
        cloth(x, 0, 1, 0, 1, B, lo, 0, n=3)
        cloth(x, 0, 1/3, 0, 1, A_, lo, .5, n=2)
        cloth(x, 0, .05, 0, 1, C, lo, .8)
        for u, ln, c in ((.27, 1.05, S), (.31, .85, Sd)):
            shape(x, [(u-.035, .02), (u+.035, .02), (u+.04, ln), (u, ln+.07), (u-.03, ln)], c, lo, 1.4)


def s8():
    A_, B, C, U = '3d4f73', '2f3e5c', '7c8fb6', 'd9cfb8'
    arm([(-31, 4.6, 5.1), (-28.5, 4.9, 5.4), (-27, 4.6, 5.1), (-17, 5.2, 5.7)], [U])
    arm([(-21.4, 10.4, 10.4, 0, 1), (-21.5, 11.8, 11.8, 0, 1), (-19.5, 11.8, 11.8, 0, 1), (-18, 11.6, 11.6, 0, 1),
         (-2, 10.4, 10, 0, .5), (3.5, 6.2, 6.6)], [B, C, A_, A_, A_], n=4, phase=.5)


# 9 Cropped jacket: short boxy jacket ending at the ribs, wide lapels, padded shoulder rolls.
def t9(sex):
    J, Jd, T, W, Wd, K = '9e3f2c', '762c1f', 'd9b46a', 'd8cfbb', 'bdb39d', '3a2a22'
    R = fit(sex, BASE)
    hull(R, [W, Wd, W, W])
    Jk = fit(sex, [(110, 15.8, 12.2), (126, 16.2, 12.2), (137, 20, 13), (145, 11.4, 9)])
    shell(Jk, -.32, 7.32, 110, 145, 0, J, Jd, 16)
    for s in (-1, 1):
        deco(Jk, [(2.3*s, 144.5), (9.8*s, 142), (7*s, 127), (3.2*s, 124)], 1.0, Jd)
        for z in (114, 120):
            stud(fp(Jk, 3.9*s, z, .8), 1.2, T)
    sweep([(144, 146, 11.4, 9), (146.6, 150.6, 12.2, 9.8), (142.6, 146.2, 14.4, 11.4)], [Jd, J], 14, .06, .94)
    band(R, 98, 101.5, .8, K)
    p = fp(R, 0, 99.7, 1.2)
    box(p[0], p[1], p[2], 3, 1, 3.5, T)


def p9(x):
    cloth(x, 0, 1, 0, 1, 'd8cfbb', hem(96, -3, 0, 0, 1), n=3)


def s9():
    J, Jd, T = '9e3f2c', '762c1f', 'd9b46a'
    arm([(-31, 5.5, 6.1), (-27.5, 5.8, 6.4), (-27, 5.2, 5.8), (-10, 5.7, 6.3), (-2, 6.6, 7.1), (4, 4.3, 5.7)],
        [T, T, J, J, J])
    dome([(-3, 7, 7.4), (2, 6.8, 7.2), (5, 4, 4.8)], [J, Jd], 1.2)
    for y0, y1 in ((-5, 5),):
        patch(((-1, y0, 5.2), (13, y0, 4.2), (13, y1, 4.2), (-1, y1, 5.2)), T)
        patch(((-1, y0, 4.2), (13, y0, 3.2), (13, y1, 3.2), (-1, y1, 4.2)), T)
        patch(((13, y0, 4.2), (13, y1, 4.2), (13, y1, 3.2), (13, y0, 3.2)), T)
    for k in range(7):
        y = -4.5+k*1.5
        rod((12.6, y, 3.4), (13.2, y, -.6), .45, .3, 'c49a52', 4)


# 10 Trapper's hides: patched hide tunic, double fur ruff, thong belt and pouch, fringed kilt.
def t10(sex):
    H, Hd, Hl, F, Fd, K = 'a07850', '84603e', 'b88a5e', 'ddd0b8', 'a89884', '4a3020'
    R = fit(sex, BASE)
    hull(R, [H, Hd, H, Hd])
    deco(R, [(-7, 116), (-1, 117), (-1.5, 127), (-7.5, 126)], .5, Hd)
    deco(R, [(2, 100), (7.5, 99), (8, 108), (2.5, 109)], .5, Hl)
    for z in (101, 112, 123):
        rod(fp(R, -1.2, z, .6), fp(R, 1.2, z, .6), .4, .4, K, 4)
    ruff(0, 0, 146.5, 10.4, 8.4, 14, 5, 6.5, [F, Fd])
    ruff(0, 0, 142.5, 15.5, 11, 16, 8, 6, [Fd, F], .5)
    pts = [surf(R, 102+.8*sin(t*2.1), t, 1.1) for t in [k*.5 for k in range(17)]]
    chain(pts, .5, .5, K, 4)
    p = fp(R, 10.5, 97, 3.2)
    box(p[0], p[1], p[2], 4.6, 3.4, 5.6, Hd)
    box(p[0], p[1]-.4, p[2]+1.6, 4.8, 3.4, 2.4, Hl)


def p10(x):
    H, Hd, Hl = 'a07850', '84603e', 'b88a5e'
    lo = hem(74, 3, 2, 1, 3)
    cloth(x, 0, 1, 0, 1, H, lo, 0, n=3)
    cloth(x, .5, .8, .1, .6, Hd, lo, .3)
    teeth(x, 0, 1, 1, .14, 14, [Hl, H], lo, .2)


def s10():
    H, Hd, Hl, F, Fd = 'a07850', '84603e', 'b88a5e', 'ddd0b8', 'a89884'
    arm([(-31, 4.8, 5.3), (-20, 5.7, 6.1), (-8, 6.1, 6.7), (-1, 6.6, 7.2), (4, 4.2, 5.6)], [Hd, H, H, Hd])
    apatch([(-20, 6.0, 6.4), (-27, 5.3, 5.8)], .05, .45, 3, [Hl])
    ruff(1.4, 0, 2, 7.4, 8, 10, 6, 2.6, [F, Fd])
    ruff(1.4, 0, -2, 7.2, 7.8, 10, 5, 2.2, [Fd, F], .5)


# ================ Rare: more structure and one motif ================
# 11 Puffed doublet: huge slashed puff sleeves, pleated ruff, peascod front with V girdle, peplum.
def t11(sex):
    A_, B, X, G, W, Wd = '27324f', '1c2438', 'b8363c', 'e8b84a', 'f2ecdc', 'd6cfbd'
    R = fit(sex, [(94, 15.6, 12), (108, 13.4, 10.8), (124, 15, 12.4), (137, 18.6, 12), (146, 9.5, 7.5)])
    hull(R, [A_, B, A_, B])
    for xs in (-9, -6, 6, 9):
        xplate(R, (xs-.5, xs+.5), (xs-.5, xs+.5), 112, 134, .6, X)
    for z in range(100, 142, 5):
        stud(fp(R, 0, z, .9), 1.2, G)
    for s in (-1, 1):
        deco(R, [(14*s, 108.5), (0, 98), (0, 95), (14*s, 105.5)], 1.0, G)
    ruffle(142.6, 147.2, 9.4, 7.6, 5.4, 15, [W, Wd], 1.3)


def p11(x):
    A_, X = '27324f', 'b8363c'
    lo = hem(87, 9, 4, 3, 2)
    pleats(x, 0, 1, 4, 0, 1, [A_, X], lo, 1.4)


def s11():
    A_, B, X, G = '27324f', '1c2438', 'b8363c', 'e8b84a'
    prof = [(-31, 4.7, 5.3), (-29, 4.8, 5.4), (-15, 5.2, 5.8), (-13, 6.6, 7), (-10, 9.6, 10), (-4, 10.8, 11.2),
            (1, 9.6, 10), (4.8, 5, 5.8)]
    arm(prof, [G, B, X, A_, A_, A_, B], 12)
    for k in range(6):
        a = (k+.5)/6
        apatch([(-11, 9.9, 10.3), (-4, 11.1, 11.5), (.5, 10, 10.4)], a-.025, a+.025, 1, [X])


# 12 Riveted brigandine: rigid boxy coat of plates, high riveted collar, rondel shoulders, plated skirt.
def t12(sex):
    V, Vd, Rv = '2f4a3a', '233a2d', 'c79a4a'
    R = fit(sex, [(90, 18.6, 13.8), (100, 18.4, 13.4), (126, 18.2, 13.2), (137, 20.4, 13.4), (146, 10.2, 8.2)])
    hull(R, [V, Vd, V, V])
    for z in (104, 115, 126):
        band(R, z, z+.5, .4, Vd)
    for z in (101, 107, 112, 118, 123, 129, 134):
        for xs in (-12, -8, -4, 0, 4, 8, 12):
            stud(fp(R, xs, z, .5), 1.0, Rv)
    sweep([(140.5, 141.5, 11.4, 9.2), (146, 154, 12.4, 10), (146.4, 154.4, 10.6, 8.5)], [Vd, Rv], 12)


def p12(x):
    V, Vd, Rv, K = '2f4a3a', '233a2d', 'c79a4a', '1e2a22'
    lo = hem(84, -1, 1, 1, 0)
    cloth(x, .14, 1, 0, 1, K, lo, 0, n=3)
    for j, (v0, v1, off) in enumerate(((0, .58, 2.4), (.44, 1, 3.0))):
        for i, (u0, u1) in enumerate(((.16, .4), (.42, .68), (.7, 1))):
            cloth(x, u0, u1, v0, v1, [V, Vd][(i+j) % 2], lo, off)
            for u in (u0+.04, u1-.04):
                p = P(x, u, v0+.07, lo, off+.4)
                stud(p, .9, Rv)


def s12():
    V, Vd, Rv, M, Md = '2f4a3a', '233a2d', 'c79a4a', '9aa3a8', '737b80'
    fitted(Vd, Vd)
    arm([(-20, 6.4, 6.9), (-8, 6.5, 7.1), (0, 7.1, 7.5), (4, 4.5, 5.9)], [M, Md, M])
    arm_teeth(-20, 6.4, 6.9, 10, 2.2, Md)
    dome([(-4.5, 8.6, 9), (1, 9, 9.4), (4.5, 6.8, 7.2), (6.5, 2.6, 3)], [V, Vd, V], 2)
    lame(-5, .9, 8.9, Rv, 2, 1)
    for k in range(8):
        a = tau*k/8
        stud((2+9.5*sin(a), -9.9*cos(a), -2), .9, Rv)


# 13 Herald's tabard: open-sided chevron tabard over a mail shirt, mail cowl, mail half sleeves.
def t13(sex):
    M, Md, T, G, L = 'a9b1b5', '858d93', '2b3d6b', 'e0b04a', '4a3020'
    R = fit(sex, BASE)
    hull(dense(R, 3), [M, Md])
    for back in (False, True):
        xplate(R, (-10.5, 10.5), (-9, 9), 90, 142, 1.3, T, G, back)
        for s in (-1, 1):
            deco(R, [(0, 121), (8.6*s, 111), (8.6*s, 107.5), (0, 117.5)], 2.0, G, back)
    rows = sweep([(144.6, 146.6, 10.4, 8.4), (138.5, 141.5, 20.8, 13.8), (129, 133, 23, 15)], [M, Md], 16)
    fringe(rows[-1], 2.4, .3, [Md])
    band(R, 102, 104.5, 2.1, L)
    p = fp(R, 0, 103.2, 2.6)
    box(p[0], p[1], p[2], 3, 1, 3.4, G)


def p13(x):
    M, Md, T, G = 'a9b1b5', '858d93', '2b3d6b', 'e0b04a'
    lo = hem(80, 3, 1, 1, 3)
    cloth(x, 0, 1, 0, 1, M, lo, 0, n=3)
    teeth(x, 0, 1, 1, .1, 10, Md, lo)
    fl = hem(52, -8, 1.5, 0, 0)
    cloth(x, 0, .27, 0, (1.04, .96), T, fl, 1.4)
    cloth(x, .23, .27, 0, .96, G, fl, 1.6)
    cloth(x, 0, .27, (1.0, .92), (1.04, .96), G, fl, 1.6)


def s13():
    M, Md, T = 'a9b1b5', '858d93', '1f2d50'
    arm([(-31, 4.7, 5.3), (-24, 5.1, 5.7)], [T])
    arm([(-24.5, 6.6, 7.1), (-21, 6.4, 6.9), (-17, 6.3, 6.8), (-13, 6.3, 6.8), (-9, 6.5, 7), (-5, 6.8, 7.3),
         (-1, 7.1, 7.5), (4, 4.5, 5.9)], [M, Md])
    arm_teeth(-24.5, 6.6, 7.1, 12, 2.4, Md)


# 14 Swallowtail coat: cutaway coat with long split tails, folded high collar, gauntlet cuffs, sash.
def t14(sex):
    C, Cd, G, W, Wd, S, Sd = '6b1e2a', '4e1520', 'd9a441', 'e6dcc4', 'c9bea5', '2b5d5a', '1f4442'
    R = fit(sex, BASE)
    hull(R, [W, Wd, W, W])
    Ck = fit(sex, [(92, 17.8, 13.8), (108, 14.3, 11.2), (126, 15.3, 11.2), (137, 19.3, 12.3), (145, 10.8, 8.6)])
    shell(Ck, (.15, -.36), (6.85, 7.36), 92, 145, 0, C, Cd, 16)
    for s in (-1, 1):
        deco(Ck, [(2.6*s, 144.5), (10.4*s, 142), (7.8*s, 128), (4*s, 123.5)], 1.0, Cd)
        deco(Ck, [(7.8*s, 128), (10.4*s, 142), (11*s, 141.4), (8.5*s, 128)], 1.2, G)
    sweep([(144.5, 146, 10.9, 8.7), (146, 153, 12, 9.6), (144.4, 149.5, 13.8, 11)], [Cd, C], 14, .08, .92)
    for z in range(100, 136, 6):
        stud(fp(R, 0, z, .7), 1.1, G)
    band(Ck, 100, 106, .9, S)
    p = fp(Ck, 11, 103, 1.8)
    box(p[0], p[1], p[2], 3.6, 2.6, 4.2, Sd)


def p14(x):
    C, G, W, S, Sd = '6b1e2a', 'd9a441', 'e6dcc4', '2b5d5a', '1f4442'
    cloth(x, 0, .3, 0, (.9, .5), W, hem(88, 1, 0, 0, 1))
    lo = hem(44, 6, 1, 3, 2)

    def cut(u):
        return .1 if u < .1 else min(1, .1+(u-.1)*2.6)
    cloth(x, .1, 1, 0, cut, C, lo, .5, n=6)
    cloth(x, .1, 1, lambda u: cut(u)-.035, cut, G, lo, .7, n=6)
    cloth(x, .1, .125, 0, .1, G, lo, .7)
    if x > 0:
        for u, ln, c in ((.5, .52, S), (.54, .4, Sd)):
            shape(x, [(u-.03, 0), (u+.03, 0), (u+.035, ln), (u, ln+.06), (u-.03, ln)], c, lo, 1.3)


def s14():
    C, Cd, G = '6b1e2a', '4e1520', 'd9a441'
    arm([(-26, 5.4, 6), (-10, 5.8, 6.4), (-2, 6.6, 7.2), (4, 4.2, 5.6)], [C])
    arm([(-35, 8, 8.4), (-34.8, 8.6, 9), (-33.6, 8.6, 9), (-25, 6.5, 7), (-24, 5.7, 6.2)], [Cd, G, Cd, Cd])
    for z in (-31, -28):
        stud(A(z, 7.6, 8, tau*.25), .9, G)


# 15 Sandstrider wraps: layered wraps, bulky scarf with long tails, shoulder drape, rope belt, two-tier skirt.
def t15(sex):
    A_, B, Ad, I, Id, Rp = 'd8c39a', 'c4aa7e', 'a88c5e', '3c4f7c', '2b3a5e', '8a6a3e'
    R = fit(sex, BASE)
    hull(R, [A_, B, A_, B])
    for j, z in enumerate((99, 111, 123)):
        shell(R, (-2.6, -1.2), (-.2, 1.2), z, z+8, .6, B if j % 2 else Ad)
        shell(R, (2.2, 3.6), (4.6, 6.0), z, z+8, .6, B if j % 2 else Ad)
    sweep([(146.2, 147.2, 10.8, 8.8), (140.4, 142.4, 22, 14.2), (126, 129, 28, 16.2)], [B, B], 10, .58, .95)
    torus(143.6, 146.6, 10.9, 8.9, 2.6, [I, Id], 16, 6)
    for x0, x1, z1, w in ((-5.5, -7.8, 110, 2.6), (-2.2, -1.2, 115, 2.2)):
        top, bot = Vector((x0, -11.2, 142.5)), Vector((x1, -13.4, z1))
        patch((top+Vector((-w/2, 0, 0)), top+Vector((w/2, 0, 0)), bot+Vector((w/2, 0, 0)), bot+Vector((-w/2, 0, 0))), I)
        for k in range(3):
            fx = x1-w/2+w*(k+.5)/3
            rod((fx, -13.4, z1+.2), (fx, -13.6, z1-3.2), .3, .15, Id, 3)
    pts = [surf(R, 103.5, k*.5, 1.4) for k in range(17)]
    chain(pts, .7, .7, Rp, 5)
    p = fp(R, 8, 103.5, 2.2)
    box(p[0], p[1], p[2], 2.6, 2.4, 2.6, Rp)
    rod(p, (p[0]+1, p[1]-1, 90), .55, .4, Rp, 5)
    rod(p, (p[0]+3, p[1]-.5, 92), .55, .4, Rp, 5)


def p15(x):
    A_, Ad, I = 'd8c39a', 'a88c5e', '3c4f7c'
    cloth(x, 0, 1, 0, 1, Ad, hem(30, 4, 1, 2, 3), 0, n=3)
    lo = hem(72, 7, 3, 2, 3)
    cloth(x, 0, 1, 0, 1, A_, lo, 1.2, n=3)
    cloth(x, 0, 1, .78, .86, I, lo, 1.4, n=3)
    teeth(x, 0, 1, 1, .07, 9, A_, lo, 1.2)


def s15():
    A_, B, I, Id = 'd8c39a', 'c4aa7e', '3c4f7c', '2b3a5e'
    arm([(-31, 5, 5.5), (-28.5, 5.4, 5.9), (-27, 5.1, 5.6), (-8, 5.7, 6.3), (-1, 6.4, 7), (4, 4.3, 5.7)],
        [Id, A_, A_, A_, A_])
    spiral(-26, -1, 3, 2.4, lambda z: 5.6+(z+27)*.035, B, 8)
    spiral(-25, -12, 1.2, 1.2, lambda z: 6.05+(z+27)*.035, I, 8, .4)


# 16 Outrider rig: one-sided layered shoulder guard, bandolier of pouches, pouch belt, short tabs.
def t16(sex):
    L, Ld, Lt, G, Gd, Br = 'ad7a45', '7d5530', 'c9965c', '3f5b3a', '2f4530', 'c9a050'
    R = fit(sex, BASE)
    hull(R, [G, Gd, G, G])
    J = fit(sex, [(95, 16.6, 12.8), (108, 14.2, 11.1), (126, 15.2, 11.1), (137, 19.2, 12.2), (144.5, 11, 8.6)])
    shell(J, 0, 8, 95, 144.5, 0, L, Ld, 16)
    shell(J, -.53, -.47, 96, 143, .4, Ld)
    for j in range(3):
        zt = 149-j*4.6
        sweep([(zt, zt, 4.5+j*1.2, 6.5+j*.8, -17.5, 0), (zt-7.5, zt-7.5, 9.5+j*1.6, 10.5+j*1.1, -19.5-j*1.5, 0)],
              [Lt if j % 2 else L], 10, .5, 1.0)
    for back in (False, True):
        xplate(J, (8.5, 12.5), (-9.5, -5.5), 100, 143, .9, Ld, None, back)
    for f in (.22, .47, .72):
        z = 100+43*f
        xc = 10.5-(10.5+7.5)*f
        p = fp(J, xc, z, 2.4)
        box(p[0], p[1], p[2], 3.6, 2.6, 3.8, Lt)
        box(p[0], p[1]-.3, p[2]+1.3, 3.8, 2.6, 1.4, Ld)
    band(J, 99, 104, 1.0, Ld)
    for xs in (-10, 10):
        p = fp(J, xs, 99.5, 2.6)
        box(p[0], p[1], p[2], 4.2, 3.2, 5, L)
    p = fp(J, 0, 101.5, 1.5)
    box(p[0], p[1], p[2], 3.2, 1, 3.8, Br)


def p16(x):
    L, Lt, G, Br = 'ad7a45', 'c9965c', '3f5b3a', 'c9a050'
    cloth(x, 0, 1, 0, 1, G, hem(90, 1, 0, 0, 2), n=3)
    lo = hem(80, 3, 1, 1, 2)
    for u0, u1, ln, c in ((.02, .3, 1, L), (.36, .62, .82, Lt), (.68, .96, .95, L)):
        cloth(x, u0, u1, 0, ln, c, lo, .8)
        stud(P(x, (u0+u1)/2, .2, lo, 1.2), .9, Br)


def s16():
    L, Ld, G, Gd, Br = 'ad7a45', '7d5530', '3f5b3a', '2f4530', 'c9a050'
    fitted(G, Gd)
    arm([(-15, 6, 6.5), (-11, 6.1, 6.6)], [L])
    p = A(-13, 6.3, 6.8, tau*.25)
    box(p[0], p[1], p[2], 1, 2, 2.4, Br)
    dome([(-3, 7.2, 7.6), (2, 6.8, 7.2), (5, 4.2, 4.8)], [L, Ld], 1.2)


# 17 Scholar's robe: straight ankle robe, mandarin stand collar, wide cummerbund, deep bell sleeves.
def t17(sex):
    A_, Ad, G, Rr, Rrd = '27406b', '1b2e4f', 'd8c27a', 'a8332f', '84261f'
    R = fit(sex, BASE)
    hull(R, [A_, Ad, A_, A_])
    xplate(R, (-2.2, 2.2), (-2.2, 2.2), 90, 145.5, .5, G)
    band(R, 99, 115, 1.4, Rr)
    for z in (103.5, 107.5, 111.5):
        band(R, z, z+.5, 1.7, Rrd)
    band(R, 98.4, 99.6, 1.8, G)
    band(R, 114.4, 115.6, 1.8, G)
    sweep([(144, 144.6, 9.9, 7.9), (145.8, 153, 10.3, 8.3), (146.3, 153.5, 10.3, 8.3)], [Ad, G], 14, .04, .96)


def p17(x):
    A_, Ad, G = '27406b', '1b2e4f', 'd8c27a'
    lo = hem(22, 3, 1, 2, 3)
    cloth(x, 0, 1, 0, 1, A_, lo, 0, n=3)
    cloth(x, 0, .04, 0, 1, G, lo, .3)
    cloth(x, 0, 1, .93, 1, Ad, lo, .3, n=3)
    cloth(x, 0, 1, .915, .93, G, lo, .35, n=3)


def s17():
    A_, Ad, G = '27406b', '1b2e4f', 'd8c27a'
    arm([(-37.8, 10.2, 10.6), (-38, 11.2, 11.6), (-36.4, 11.2, 11.6), (-30, 8.6, 9), (-18, 6.6, 7.2),
         (-6, 6.4, 7), (0, 6.8, 7.4), (4, 4.3, 5.7)], [Ad, G, A_, A_, A_, A_, A_], 12)


# 18 Laced bodice: wasp-waisted corset over a chemise, flutter cap sleeves, pleated flared skirt.
def t18(sex):
    P_, Pd, W, Wd, G = '6a2e4e', '4c1f37', 'efe6d6', 'd6ccb9', 'e8c070'
    R = fit(sex, [(90, 17, 13), (108, 12.2, 9.6), (126, 14.5, 10.5), (137, 18.5, 11.5), (146, 9.5, 7.5)])
    hull(R, [W, Wd, W, W])
    Co = fit(sex, [(96, 15.8, 12.2), (108, 13, 10.4), (124, 15.3, 11.2), (132.5, 16.8, 11.4)])
    shell(Co, -.42, 7.42, 96, 132.5, 0, P_, Pd, 16)
    for t in (.4, 1.2, 2.2, 4.8, 5.8, 6.6):
        shell(Co, t-.05, t+.05, 97, 131.5, .3, Pd)
    for z in range(99, 131, 4):
        rod(fp(Co, -1.9, z, .3), fp(Co, 1.9, z+2, .3), .3, .3, G, 4)
        rod(fp(Co, 1.9, z, .3), fp(Co, -1.9, z+2, .3), .3, .3, G, 4)
    ruffle(137.6, 139.8, 14, 9.9, 2.2, 18, [W, Wd], .7)


def p18(x):
    P_, Pd, W = '6a2e4e', '4c1f37', 'efe6d6'
    lo = hem(72, 15, 6, 5, 2)
    cloth(x, 0, 1, .6, 1.04, W, lo, .2, n=6)
    teeth(x, 0, 1, 1.03, .05, 16, W, lo, .2)
    pleats(x, 0, 1, 5, 0, .9, [P_, Pd], lo, 1.6, .6)


def s18():
    P_, Pd, W, Wd = '6a2e4e', '4c1f37', 'efe6d6', 'd6ccb9'
    fitted(W, Wd)
    arm([(-13.4, 8.8, 9.2), (-13.5, 9.8, 10.2), (-6, 8.2, 8.6), (0, 7.6, 8), (4.6, 4.6, 5.8)], [Pd, P_, P_, P_], 12)


# ================ Epic: layered armour and vestments with bold shapes ================
# 19 Lacquered lamellar: laced plate rows, broad box shoulder boards, wide obi, flaring row skirt.
def t19(sex):
    Lq, Lqd, K, G, Ob, Obd = 'a4282c', '7c1c21', '1d1d24', 'd4a34a', 'e2d3a6', 'b9a77a'
    R = fit(sex, [(90, 18, 13.6), (104, 16.2, 12.2), (126, 16.6, 12.2), (137, 19.8, 12.8), (146, 10, 8)])
    hull(R, [K])
    lamellae(R, 111.5, 141.5, 4, 16, .3, [Lq, Lqd], K)
    band(R, 98, 111.5, 1.6, Ob)
    band(R, 103.5, 105.5, 2.0, Obd)
    p = fp(R, 0, 104.5, 3)
    box(p[0], p[1], p[2], 5, 2.5, 4, Obd)
    for s in (-1, 1):
        patch(((p[0]+s, p[1]-1.2, p[2]-1), (p[0]+s*3.4, p[1]-1.2, p[2]-1), (p[0]+s*4.4, p[1]-1.6, 92),
               (p[0]+s*1.6, p[1]-1.6, 93)), Ob)
    sweep([(144.4, 146, 10.4, 8.4), (146, 147.8, 10.4, 8.4)], [G], 12)


def p19(x):
    Lq, Lqd, K = 'a4282c', '7c1c21', '1d1d24'
    lo = hem(64, 6, 2, 2, 0)
    cloth(x, 0, 1, 0, .3, K, lo, n=3)
    for j in range(4):
        v0, v1 = j*.25-.02, j*.25+.27
        for i, (u0, u1) in enumerate(((0, .32), (.34, .65), (.67, 1))):
            cloth(x, u0, u1, v0, v1, [Lq, Lqd][(i+j) % 2], lo, .3+.45*j)
            cloth(x, u0, u1, v0+.1, v0+.14, K, lo, .45+.45*j)


def s19():
    Lq, Lqd, K, G = 'a4282c', '7c1c21', '1d1d24', 'd4a34a'
    arm([(-31, 4.7, 5.3), (-20, 5.2, 5.8), (-6, 6, 6.6), (0, 6.6, 7.2), (4, 4.2, 5.6)], [K])
    for j in range(5):
        z1 = 5-j*5
        w = 10+j*.8
        apatch([(z1, w, w*1.05, 0, 2+j*.5), (z1-5.8, w+.3, w*1.05+.3, 0, 2.2+j*.5)], .02, .48, 6,
               [Lq if j % 2 == 0 else Lqd])
        apatch([(z1-2.6, w+.25, w*1.05+.25, 0, 2.1+j*.5), (z1-3.4, w+.27, w*1.05+.27, 0, 2.1+j*.5)], .02, .48, 6, [K])
    apatch([(5.1, 10, 10.5, 0, 2), (7, 5.5, 6.4, 0, 1.2)], .02, .48, 6, [G])


# 20 Bronze scale coat: overlapping scale shell, flared scale funnel collar, plaque girdle, long scale skirt.
def t20(sex):
    Bz, Bzd, Bzl, L, Ld, G = 'b5803c', '8f5f2a', 'd29a4c', '4a3226', '33231b', 'e8c25a'
    R = fit(sex, BASE)
    hull(R, [L])
    scales(R, 105, 140, 7, 16, .3, [Bz, Bzd, Bzl])
    scales(R, 90, 100, 2, 16, .3, [Bzd, Bz])
    sweep([(141, 142, 10.8, 8.6), (145.6, 151.6, 13, 10.6), (146.1, 152, 11.7, 9.4)], [[Bzd, Bz], Bzl], 16)
    band(R, 99.5, 105, 2.4, Ld)
    for k in range(10):
        p = surf(R, 102.2, k*.8+.4, 3.0)
        box(p[0], p[1], p[2], 2.6, 2.6, 3.4, G)


def p20(x):
    Bz, Bzd, Bzl, L = 'b5803c', '8f5f2a', 'd29a4c', '4a3226'
    lo = hem(42, 11, 3, 4, 3)
    cloth(x, 0, 1, 0, 1, L, lo, 0, n=3)
    pscales(x, 0, 1, 0, .96, 7, 6, lo, .3, [Bz, Bzd, Bzl])


def s20():
    Bz, Bzd, Bzl, L = 'b5803c', '8f5f2a', 'd29a4c', '4a3226'
    arm([(-31, 4.7, 5.3), (-26, 5.2, 5.8), (-8, 5.8, 6.3), (-1, 6.4, 7), (4, 4.3, 5.7)], [L])
    rows, per = 6, 9
    for j in range(rows):
        zt = 5-j*4.8
        zb = zt-7
        r = 6.6+j*.25+(rows-j)*.12
        sh = .5 if j % 2 else 0
        for i in range(per):
            a0, a1 = tau*(i+sh)/per, tau*(i+sh+1)/per
            am = (a0+a1)/2
            patch((A(zt, r*.9 if j == 0 else r, r*1.06, a0), A(zt, r*.9 if j == 0 else r, r*1.06, a1),
                   A(zt-5, r+.35, r*1.06+.35, a1), A(zb, r+.6, r*1.06+.6, am), A(zt-5, r+.35, r*1.06+.35, a0)),
                  [Bz, Bzd, Bzl][(i+j) % 3])


# 21 Fluted plate: domed fluted breastplate, layered gorget, stacked-lame pauldrons, hoop fauld, tassets.
def t21(sex):
    S, Sd, Sl, U, G = 'b8c6cf', '8d9ba6', 'dde7ec', '3b4250', 'e0b552'
    R = fit(sex, BASE)
    hull(R, [U])
    C = fit(sex, [(99, 15.4, 12), (112, 15.2, 12.8), (124, 16.2, 14.4), (134, 18.8, 13.6), (141.5, 14, 10)])
    shell(C, 0, 8, 99, 141.5, .2, S, Sd, 16)
    for xs in (-8, -4, 0, 4, 8):
        xplate(C, (xs*.6-.45, xs*.6+.45), (xs-.6, xs+.6), 103, 137, 1.0, Sl)
    sweep([(139.5, 141.5, 13.8, 10.6), (143, 145, 11.6, 9.3)], [Sd], 16)
    sweep([(142.5, 144.5, 11.9, 9.6), (145.4, 148, 10.4, 8.4)], [S], 16)
    sweep([(139.3, 141.3, 14, 10.8), (140.3, 142.3, 14, 10.8)], [G], 16)
    for j in range(3):
        zt = 100-j*3.6
        w0, d0 = size(R, zt)
        a, b = (zt, zt, w0+1.6+j*.9, d0+1.6+j*.9), (zt-4.4, zt-4.4, w0+3.2+j*.9, d0+3+j*.9)
        sweep([a, b], [S if j % 2 == 0 else Sd], 16)
        sweep([b, (zt-5, zt-5, w0+3.3+j*.9, d0+3.1+j*.9)], [G], 16)


def p21(x):
    S, Sd, Sl, U, G = 'b8c6cf', '8d9ba6', 'dde7ec', '3b4250', 'e0b552'
    lo = hem(62, -2, 2, 1, 0)
    for j in range(5):
        v0 = j*.19
        cloth(x, .02, .34, v0, v0+.25, [S, Sl][j % 2], lo, 1.4+.3*j)
    cloth(x, .02, .34, .96, 1.0, G, lo, 2.7)
    cl = hem(82, 0, 0, 2, 0)
    for j in range(2):
        cloth(x, .72, 1, j*.45, j*.45+.6, [S, Sd][j], cl, 1.4+.4*j)


def s21():
    S, Sd, Sl, U, G = 'b8c6cf', '8d9ba6', 'dde7ec', '3b4250', 'e0b552'
    arm([(-31, 4.7, 5.3), (-27, 5.1, 5.7), (-26, 6.1, 6.5), (-14, 6.3, 6.7), (-6, 6.6, 7)], [U, S, Sd, S])
    for j, z in enumerate((-17, -12.8, -8.6)):
        lame(z, 4.6, 8.6+j*1.0, [S, Sl, S][j], 2.4, .9)
    dome([(-5, 12.6, 12.4), (0, 12.9, 12.6), (4.6, 10.6, 10.4), (8, 5.8, 5.8), (9.4, .8, 1)], [Sl, S, Sl, S], 3.6)
    lame(-5.4, .9, 12.9, G, 3.6, 1, 12.7)
    rod((3.6, -10.5, 6.5), (3.6, 10.5, 6.5), 1.1, 1.1, Sl, 4)


# 22 Vestment: ankle robe with a round violet mantle, embroidered stole, long hanging tippet sleeves.
def t22(sex):
    W, Wd, V, Vd, G, Gl = 'ece6d6', 'cfc7b4', '4a2f6b', '35204f', 'e0b04a', 'ffe6a0'
    R = fit(sex, BASE)
    hull(R, [W, Wd, W, W])
    for s in (-1, 1):
        xplate(R, tuple(sorted((2.6*s, 7.4*s))), tuple(sorted((3.2*s, 8*s))), 90, 128, .8, Vd)
        deco(R, [(5*s-.5, 104), (5*s+.5, 104), (5*s+.5, 112), (5*s-.5, 112)], 1.2, G)
        deco(R, [(5*s-2, 107.5), (5*s+2, 107.5), (5*s+2, 108.6), (5*s-2, 108.6)], 1.2, G)
    rows = sweep([(144.6, 146.6, 10.3, 8.3), (139, 142, 19.8, 13.2), (125, 130, 25.4, 15.8)], [V, V], 20)
    sweep([(125, 130, 25.4, 15.8), (123.4, 128.4, 25.6, 16)], [G], 20)
    fringe([ell(123.4, 128.4, 25.6, 16)(tau*k/20) for k in range(21)], 1.6, .2, [G])
    gem((0, -14.6, 135.5), 1.9, G, Gl, 1.6)


def p22(x):
    W, Wd, Vd, G = 'ece6d6', 'cfc7b4', '35204f', 'e0b04a'
    lo = hem(22, 5, 1, 2, 3)
    cloth(x, 0, 1, 0, 1, W, lo, 0, n=3)
    cloth(x, 0, 1, .94, 1, G, lo, .3, n=3)
    cloth(x, .035, .145, 0, .78, Vd, lo, .6)
    teeth(x, .035, .145, .78, .05, 3, G, lo, .6)
    shape(x, [(.08, .4), (.1, .4), (.1, .5), (.08, .5)], G, lo, .8)


def s22():
    W, Wd, V, G = 'ece6d6', 'cfc7b4', '4a2f6b', 'e0b04a'
    fitted(W, Wd)
    ring_on(-13, 1.6, 6.2, G)
    top = [A(-12, 6.4, 6.9, tau*.3), A(-12, 6.4, 6.9, tau*.5), A(-12, 6.4, 6.9, tau*.6)]
    pts = top+[(-.5, 10.5, -64), (3.5, 11, -72), (8.5, 9, -62)]
    patch(pts, V)
    patch(((-.5, 10.5, -64), (3.5, 11, -72), (8.5, 9, -62), (8.6, 9.1, -59), (3.5, 11.1, -68.5), (-.6, 10.6, -61)), G)


# 23 Wolfmantle: huge shaggy pelt mantle over hide armour, bone-buckled belt, ragged strip skirt.
def t23(sex):
    F, Fd, Fl, L, Ld, Bn = 'a39d93', '7a746b', 'd2ccc0', '5a3a28', '3e271b', 'e3dac3'
    R = fit(sex, BASE)
    hull(R, [L, Ld, L, L])
    for z in (110, 120):
        band(R, z, z+.8, .4, Ld)
    neck, sh, low = ell(144, 147.4, 11, 9), ell(140.5, 144.5, 24, 15.4), ell(130.5, 135.5, 31, 18)
    rows = sweep([neck, sh, low], [Fl, F], 18)
    fringe(rows[-1], 8.5, 2.2, [F, Fd, Fl])
    fringe([mixr(sh, low, .55)(tau*k/18) for k in range(19)], 7, 3, [Fl, F])
    fringe([mixr(neck, sh, .6)(tau*(k+.5)/18) for k in range(19)], 5, 2.6, [Fl, Fd])
    for s in (-1, 1):
        rod((s*1.2, -15.6, 137), (s*6.5, -16.2, 140), 1.0, .3, Bn, 5)
    band(R, 99.5, 105, 1.6, Ld)
    p = fp(R, 0, 102.2, 2.2)
    box(p[0], p[1], p[2], 5.4, 2, 4.6, Bn)


def p23(x):
    F, Fd, L, Ld = 'a39d93', '7a746b', '5a3a28', '3e271b'
    lens = [.82, 1.0, .64, .95, .72, 1.0, .78, .9]
    cols = [L, Ld, F, L, Ld, Fd, L, Ld]
    lo = hem(40, 5, 1, 2, 2)
    for i in range(8):
        u0, u1 = i/8+.004, (i+1)/8-.004
        shape(x, [(u0, 0), (u1, 0), (u1, lens[i]-.05), ((u0+u1)/2, lens[i]), (u0, lens[i]-.09)], cols[i], lo,
              .35*(i % 2))


def s23():
    F, Fd, L, Ld, Bn = 'a39d93', '7a746b', '5a3a28', '3e271b', 'e3dac3'
    arm([(-31, 4.8, 5.4), (-20, 5.6, 6.2), (-6, 6.4, 7), (0, 6.8, 7.4), (4, 4.2, 5.6)], [Ld, L, L, L])
    for z in (-24, -19, -14):
        ring_on(z, 1.2, 6.1+(z+24)*.04, Ld)
    cx, cy = ax(-26)
    ruff(cx, cy, -25.4, 5.8, 6.2, 10, 4, 2, [F, Fd])
    for k in range(3):
        b = A(-7-k*3.5, 6.4, 7, tau*.25)
        chain([b, (b[0]+3.6, b[1], b[2]+1.2), (b[0]+5.6, b[1], b[2]+4)], .9, .1, Bn, 4)


# 24 Duelist's halfcape: one-shoulder short cape, diagonal double-breasted front, ribbed sleeves, one long tail.
def t24(sex):
    K, Kd, S, Wn = '2a2a33', '1b1b22', 'c9d0d6', '8c2234'
    R = fit(sex, BASE)
    hull(R, [K, Kd, K, K])
    xplate(R, (-13, 7.5), (-12, -6), 99, 144, .6, K, S)
    for f in (.12, .37, .62, .87):
        z = 99+45*f
        x = 7.5+(-6-7.5)*f
        stud(fp(R, x-1.8, z, 1.3), 1.1, S)
    sweep([(143, 144.5, 10.2, 8.2), (146, 151, 10.6, 8.6), (146.4, 151.4, 10.6, 8.6)], [Kd, S], 14)
    outer = [(146, 147.5, 10.9, 8.9), (140.4, 142.4, 22.4, 14.4), (117, 121, 30.5, 17.4)]
    sweep(outer, [K, K], 12, .55, .93)
    sweep([(z0-.3, z1-.3, w-.5, d-.5) for z0, z1, w, d in outer], [Wn, Wn], 12, .55, .93)
    sweep([outer[-1], (115.8, 119.8, 30.7, 17.6)], [S], 12, .55, .93)
    band(R, 99, 101, 1.3, Kd)
    band(R, 102.5, 104.5, 1.3, Kd)
    for z in (100, 103.5):
        p = fp(R, 3, z, 1.8)
        box(p[0], p[1], p[2], 2, 1, 2.2, S)


def p24(x):
    K, S, Wn = '2a2a33', 'c9d0d6', '8c2234'
    cloth(x, 0, 1, 0, 1, K, hem(92, 2, 1, 1, 2), n=3)
    if x < 0:
        lo = hem(46, 7, 2, 4, 6)

        def cut(u):
            return min(1, .25+u*1.1)
        cloth(x, .2, 1, 0, cut, K, lo, .5, n=5)
        cloth(x, .2, 1, lambda u: cut(u)-.03, cut, S, lo, .7, n=5)
        cloth(x, .2, .23, 0, cut, Wn, lo, .7)


def s24():
    K, Kd, S, Wn = '2a2a33', '1b1b22', 'c9d0d6', '8c2234'
    fitted(K, Kd)
    for z in (-16, -12.5, -9, -5.5, -2):
        ring_on(z, 1.1, 6.0+(z+16)*.05, S)
    arm([(-31, 5.4, 6), (-28, 5.4, 6)], [Wn])


# 25 Battlemage coat: open long coat, flared wing collar, layered shoulder flaps, glowing runes, chained talisman.
def t25(sex):
    T, Td, Cu, U, Gl = '1e4d4f', '143537', 'c97a3a', '2a2630', '7df3e1'
    R = fit(sex, BASE)
    hull(R, [U])
    Ck = fit(sex, [(92, 17.8, 13.8), (108, 14.4, 11.2), (126, 15.4, 11.2), (137, 19.4, 12.3), (145, 10.8, 8.6)])
    shell(Ck, (.3, -.2), (6.7, 7.2), 92, 145, 0, T, Td, 16)
    shell(Ck, (.3, -.2), (.45, -.05), 92, 145, .4, Cu)
    shell(Ck, (6.55, 7.05), (6.7, 7.2), 92, 145, .4, Cu)
    sweep([(144.5, 146, 10.9, 8.7), (146.5, 151, 12.4, 9.8), (146.6, 157, 16.8, 12.4)], [Td, T], 14, .07, .93)
    sweep([(146.6, 157, 16.8, 12.4), (147, 157.6, 17.2, 12.7)], [Cu], 14, .07, .93)
    for z in (108, 117, 126, 135):
        c = Vector(fp(R, 0, z, .4))
        patch((c+Vector((-1.4, 0, 0)), c+Vector((0, 0, -1.8)), c+Vector((1.4, 0, 0)), c+Vector((0, 0, 1.8))), Gl)
    band(Ck, 100, 103.5, .7, Td)
    p = Vector(fp(Ck, 9, 101.7, 1.4))
    box(p.x, p.y, p.z, 2.2, 1.4, 2.6, Cu)
    chain([p, p+Vector((.6, -.8, -4)), p+Vector((.3, -.9, -8))], .35, .35, Cu, 4)
    gem(p+Vector((.3, -1.2, -10)), 1.4, Cu, Gl, 1.3)


def p25(x):
    T, Cu, U, Gl = '1e4d4f', 'c97a3a', '2a2630', '7df3e1'
    cloth(x, 0, 1, 0, 1, U, hem(88, 1, 0, 0, 2), n=3)
    lo = hem(34, 7, 2, 3, 3)
    cloth(x, .12, 1, 0, 1, T, lo, .5, n=4)
    cloth(x, .12, .15, 0, 1, Cu, lo, .7)
    cloth(x, .12, 1, .95, 1, Cu, lo, .7, n=4)
    for u in (.3, .5, .7, .9):
        shape(x, [(u-.02, .86), (u, .82), (u+.02, .86), (u, .9)], Gl, lo, .8)


def s25():
    T, Td, Cu, Gl = '1e4d4f', '143537', 'c97a3a', '7df3e1'
    fitted(T, Cu)
    ring_on(-19, 1.0, 5.9, Gl)
    for j in range(2):
        z1 = 5.5-j*5.5
        apatch([(z1, 6.8+j*1.4, 7.4+j*1.2, 0, 1), (z1-8.5, 9.6+j*1.5, 10+j*1.2, 0, 1.6)], -.08, .58, 8,
               [Td if j else T])
        apatch([(z1-8.5, 9.6+j*1.5, 10+j*1.2, 0, 1.6), (z1-9.4, 9.8+j*1.5, 10.2+j*1.2, 0, 1.6)], -.08, .58, 8, [Cu])


# 26 Bonespur plate: ribcage over dark leather, tusk collar, horned bone pauldrons, vertebra belt, bone slats.
def t26(sex):
    U, Ud, Bn, Bnd, Rd = '2e2724', '1c1816', 'e3dac3', 'b8ad92', '8a2a22'
    R = fit(sex, BASE)
    hull(R, [U, Ud, U, U])
    rod(fp(R, 0, 138, 1.2), fp(R, 0, 106, 1.2), 1.5, 1.0, Bn, 6)
    for j in range(5):
        z = 134-j*5.4
        for s in (-1, 1):
            pts = [surf(R, z-3*f*f, -.5+s*f*2.3, 1.2) for f in (.05, .3, .55, .8, 1.0)]
            chain(pts, .9-j*.05, .45, Bn if j % 2 == 0 else Bnd, 5)
    for k in range(12):
        a = tau*(k+.5)/12
        if cos(a) > .45:
            continue
        b = (10*sin(a), -8.2*cos(a), 143.5)
        rod(b, (12.6*sin(a), -10.4*cos(a), 151), 1.1, .08, Bn, 4)
    band(R, 100, 104.5, 1.2, Ud)
    for k in range(14):
        p = surf(R, 102.2, k*8/14, 1.9)
        box(p[0], p[1], p[2], 1.8, 1.8, 3, Bn)


def p26(x):
    U, Bn, Bnd, Rd = '2e2724', 'e3dac3', 'b8ad92', '8a2a22'
    lo = hem(70, 3, 1, 1, 2)
    cloth(x, 0, .3, 0, 1, Rd, hem(64, -6, 1, 0, 0), .2)
    cloth(x, .28, 1, 0, .5, U, lo, n=3)
    for i, (u, ln) in enumerate(((.38, .9), (.5, 1.0), (.62, .85), (.74, .95), (.86, .8))):
        shape(x, [(u-.04, .05), (u+.04, .05), (u+.035, ln), (u, ln+.06), (u-.035, ln)], [Bn, Bnd][i % 2], lo, 1.0)


def s26():
    U, Ud, Bn, Bnd = '2e2724', '1c1816', 'e3dac3', 'b8ad92'
    fitted(U, Ud)
    for z in (-24, -18, -12):
        ring_on(z, 1.4, 6.0+(z+24)*.03, Bnd)
    dome([(-4, 8.2, 8.6), (0, 8.6, 9), (4, 6.8, 7.2), (7, 2.6, 3)], [Bn, Bnd, Bn], 1.8, 7)
    for y, L in ((-4, 1.0), (0, 1.25), (4, .9)):
        chain([(5, y, 4), (9*L+3, y*1.2, 9*L), (11*L+2, y*1.3, 15*L)], 1.5, .08, Bn, 5)


# ================ Legendary: signature silhouettes with luminous accents ================
# 27 Dawnbreak plate: three-tier upswept pauldrons, sunburst breastplate, gold fauld, long sun tabard.
def t27(sex):
    Wh, Whd, G, Gd, Gl, U = 'f0ece2', 'cfc8b9', 'f2b847', 'c48a2a', 'fff0b0', '3b3040'
    R = fit(sex, BASE)
    hull(R, [U])
    C = fit(sex, [(99, 15.4, 12), (112, 15.2, 12.8), (124, 16.2, 14.4), (134, 18.8, 13.6), (141.5, 14, 10)])
    shell(C, 0, 8, 99, 141.5, .2, Wh, G, 16)
    gem(fp(C, 0, 124, 1.2), 2.4, G, Gl, 2)
    for k in range(12):
        a0, a1 = tau*(k-.22)/12, tau*(k+.22)/12
        am = tau*k/12
        r = 8.5 if k % 2 else 6.2
        tri = [(3.6*cos(a0), 124+3.6*sin(a0)), (3.6*cos(a1), 124+3.6*sin(a1)), (r*cos(am), 124+r*sin(am))]
        patch([fp(C, xx, zz, 1.0) for xx, zz in tri], G if k % 2 else Gl)
    sweep([(139.5, 141.5, 13.8, 10.6), (143, 145, 11.6, 9.3)], [G], 16)
    sweep([(142.5, 144.5, 11.9, 9.6), (145.4, 148, 10.4, 8.4)], [Gd], 16)
    for j in range(3):
        zt = 100-j*3.6
        w0, d0 = size(R, zt)
        a, b = (zt, zt, w0+1.6+j*.9, d0+1.6+j*.9), (zt-4.4, zt-4.4, w0+3.2+j*.9, d0+3+j*.9)
        sweep([a, b], [Wh if j % 2 == 0 else Whd], 16)
        sweep([b, (zt-5, zt-5, w0+3.3+j*.9, d0+3.1+j*.9)], [G], 16)


def p27(x):
    Wh, Whd, G, Gl, U = 'f0ece2', 'cfc8b9', 'f2b847', 'fff0b0', '3b3040'
    cloth(x, 0, 1, 0, .45, U, hem(80, 2, 1, 1, 2), n=3)
    tl = hem(82, 5, 2, 1, 2)
    for j in range(2):
        cloth(x, .3, .75, j*.42+.1, j*.42+.6, [Wh, Whd][j], tl, 3.4+.5*j, n=2)
    cloth(x, .3, .75, .96, 1.0, G, tl, 4.0, n=2)
    fl = hem(38, -7, 2, 0, 0)
    cloth(x, 0, .3, 0, (1.0, .92), Wh, fl, 3.2)
    cloth(x, .26, .3, 0, .92, G, fl, 3.4)
    cloth(x, 0, .3, (1.0, .92), (1.08, 1.0), G, fl, 3.4)
    shape(x, [(.1, .5), (.15, .44), (.2, .5), (.15, .56)], Gl, fl, 3.5)


def s27():
    Wh, Whd, G, Gl, U = 'f0ece2', 'cfc8b9', 'f2b847', 'fff0b0', '3b3040'
    arm([(-31, 4.7, 5.3), (-27, 5.1, 5.7), (-26, 6.1, 6.5), (-14, 6.3, 6.7), (-4, 6.7, 7.1)], [U, Wh, Whd, Wh])
    for j, (zc, w, tilt, dx) in enumerate(((-11, 17.5, 15, 4.4), (-5, 14.2, 10.5, 3.4), (1, 11, 6.5, 2.4))):
        apatch([(zc+8, w*.42, w*.52, 0, dx, w*.4), (zc, w, w*.9, tilt, dx, 7.6)], 0, 1, 16,
               [Wh if j % 2 == 0 else Whd])
        apatch([(zc, w, w*.9, tilt, dx, 7.6), (zc-1.3, w+.5, w*.9+.5, tilt, dx, 7.9)], 0, 1, 16, [G if j else Gl])
        p0, p1 = Vector(A(zc, w, w*.9, tau*.16, dx)), Vector(A(zc, w, w*.9, tau*.34, dx))
        p0.z += tilt*sin(tau*.16)
        p1.z += tilt*sin(tau*.34)
        tip = Vector(A(zc, w, w*.9, tau*.25, dx))+Vector((3.5-j, 0, tilt+3.5-j))
        patch((p0, tip, p1), [Wh, Whd, Wh][j])
    dome([(7, 4.4, 5), (10.5, 1, 1.2)], [Wh], 2)


# 28 Skyplume: fanned feather wings on both shoulders, feathered breast and collar, three feather tiers.
def t28(sex):
    Wh, Wb, Bl, Bld, G, Gl = 'f4f1ea', 'dfe6ef', '9cbde6', '6f93c8', 'e9c46a', 'bff3ff'
    R = fit(sex, BASE)
    hull(R, [Bld])
    scales(R, 104, 141, 7, 14, .25, [Wh, Wb, Bl], length=1.8)
    for k in range(16):
        a = tau*(k+.5)/16
        c = cos(a)
        b = Vector((10*sin(a), -8.2*c, 143.4))
        along = Vector((2.6*sin(a), -2.2*c, 7-3.5*max(0, c)))
        side = Vector((cos(a), sin(a), 0))*1.4
        leaf(b, along, side, Wh if k % 2 else Wb, Bl)
    band(R, 100, 104, 1.2, G)
    gem(fp(R, 0, 102, 1.6), 1.8, G, Gl, 1.6)


def p28(x):
    Wh, Wb, Bl, Bld, G = 'f4f1ea', 'dfe6ef', '9cbde6', '6f93c8', 'e9c46a'
    lo = hem(80, 13, 4, 4, 1)
    cloth(x, 0, 1, 0, .6, Bld, lo, n=3)
    for v0, v1, off, col, sh in ((.42, 1.08, .4, Bl, 0), (.2, .84, 1.0, Wb, .5), (0, .58, 1.6, Wh, 0)):
        count = 7
        for i in range(-1, count):
            a = max(0, (i+sh)/count)
            b = min(1, (i+sh+1)/count)
            if b-a < .05:
                continue
            m = (a+b)/2
            shape(x, [(a, v0), (b, v0), (b, v1-.14), (m, v1), (a, v1-.14)], col, lo, off)
            shape(x, [(m-.006, v0+.05), (m+.006, v0+.05), (m+.006, v1-.04), (m-.006, v1-.04)], G, lo, off+.15)


def s28():
    Wh, Wb, Bl, G, Gl = 'f4f1ea', 'dfe6ef', '9cbde6', 'e9c46a', 'bff3ff'
    fitted(Wb, G)
    dome([(-4, 7.8, 8.2), (0, 8.2, 8.6), (4, 6.2, 6.6), (6.5, 2.6, 3)], [Wh, Wb, Wh], 1.6)
    for k in range(8):
        ang = radians(30+k*11.5)
        L = 24-abs(k-2.5)*1.5
        base = Vector((3.4, 2.4, 2.4))
        d = Vector((sin(ang), .28, cos(ang))).normalized()
        side = Vector((cos(ang), 0, -sin(ang)))*1.7
        leaf(base, d*L, side, [Wh, Wb][k % 2], Bl)
        leaf(base+d*L*.82, d*L*.22, side*.5, Gl)


# 29 Rimeglass: faceted crystal cuirass, glowing core, shard collar and shoulder crystal clusters, shard tabs.
def t29(sex):
    I, Il, Cy, Nv, Nvd, Wh = '9fd8f0', 'd6f4ff', '5fe6ff', '1d2a44', '131c30', 'f4fbff'
    R = fit(sex, BASE)
    hull(R, [Nv, Nvd, Nv, Nv])
    C = fit(sex, [(104, 15, 11.6), (124, 16, 13.6), (134, 18.6, 13), (141.5, 13.6, 9.8)])
    shell(C, 0, 8, 104, 141.5, .2, I, Il, 16)
    for pts, col in (([(-9, 138), (0, 140), (-4, 129)], Il), ([(9, 138), (0, 140), (4, 129)], Wh),
                     ([(-12, 126), (-4, 129), (-8, 113)], Il), ([(12, 126), (4, 129), (8, 113)], Il),
                     ([(-4, 129), (4, 129), (0, 115)], Wh), ([(-8, 113), (0, 115), (-3, 106)], Il)):
        deco(C, pts, 1.0, col)
    gem(fp(C, 0, 124, 1.6), 3.0, Cy, Wh, 3.0)
    for k in range(11):
        a = tau*(k+.5)/11
        if cos(a) > .45:
            continue
        b = (10.6*sin(a), -8.6*cos(a), 140.5)
        crystal(b, (.35*sin(a), -.28*cos(a), 1), 9+3*(k % 2), 1.6, [I, Il, Cy][k % 3], Wh)
    band(R, 99, 104, 1.2, Il)
    for k in range(-3, 4):
        p = fp(R, k*3.6, 99, 1.4)
        rod(p, (p[0], p[1]-.3, p[2]-3-1.5*(k % 2)), .8, .06, Cy, 4)


def p29(x):
    I, Il, Cy, Nv = '9fd8f0', 'd6f4ff', '5fe6ff', '1d2a44'
    lo = hem(54, 1, 1, 2, 2)
    cloth(x, 0, 1, 0, (.84, 1), Nv, lo, 0, n=3)
    cloth(x, 0, 1, (.8, .96), (.84, 1), Cy, lo, .2, n=3)
    for u0, u1, v0, ln, c in ((0, .2, .04, .72, I), (.17, .4, .02, .92, Il), (.38, .58, .05, .6, I)):
        shape(x, [(u0, v0), (u1, v0), (u1-.03, ln*.7), ((u0+u1)/2+.02, ln), (u0+.02, ln*.8)], c, lo, .9)


def s29():
    I, Il, Cy, Nv, Nvd, Wh = '9fd8f0', 'd6f4ff', '5fe6ff', '1d2a44', '131c30', 'f4fbff'
    fitted(Nv, Cy)
    dome([(-5, 8.2, 8.6), (0, 8.8, 9.2), (4, 7, 7.4), (6.5, 3, 3.4)], [I, Il, I], 1.6, 5)
    for b, d, L, r, c in (((3, 0, 4), (.3, 0, 1), 20, 2.3, Il), ((5, -3, 2), (.5, -.3, .9), 15, 1.9, I),
                          ((5, 3, 2), (.5, .35, .9), 14, 1.8, Cy), ((7.5, 0, 0), (.9, 0, .5), 12, 1.6, I),
                          ((1, -3.5, 4), (.05, -.4, 1), 11, 1.4, Il), ((1, 3.5, 4), (.05, .4, 1), 10, 1.3, I)):
        crystal(b, d, L, r, c, Wh)


# 30 Cinderforged plate: obsidian plate with ember seams, flame-tongue mantle, burning tasset skirt.
def t30(sex):
    O, Od, E, El, Ey, Gm = '2b2427', '1a1517', 'ff6a1f', 'ffa53a', 'ffe27a', '5a4a52'
    R = fit(sex, BASE)
    hull(R, [Od])
    C = fit(sex, [(99, 15.4, 12), (112, 15.2, 12.8), (124, 16.2, 14.2), (134, 18.8, 13.6), (141.5, 14, 10)])
    shell(C, 0, 8, 99, 141.5, .2, O, Gm, 16)
    for path in ([(-7, 138), (-3.5, 131), (-6, 124), (-2, 117), (-4.5, 108)],
                 [(7, 137), (4, 131), (8, 122), (3.5, 114), (6, 104)]):
        chain([fp(C, xx, zz, .9) for xx, zz in path], .45, .3, E, 4)
    gem(fp(C, 0, 126, 1.2), 2.6, E, Ey, 2.2)
    for k in range(16):
        a = tau*(k+.5)/16
        if cos(a) > .5:
            continue
        p0 = Vector(ell(139, 141, 17.5, 11.5)(a-.2))
        p1 = Vector(ell(139, 141, 17.5, 11.5)(a+.2))
        out = Vector((sin(a), -cos(a), 0))
        h = 17 if k % 2 else 12.5
        m0, m1 = p0+out*1.6+Vector((0, 0, h*.45)), p1+out*1.6+Vector((0, 0, h*.45))
        tip = (p0+p1)/2+out*4+Vector((0, 1.5, h))
        patch((p0, p1, m1, m0), E)
        patch((m0, m1, tip), Ey if k % 2 else El)
    band(R, 99, 103, 1.2, Od)
    band(R, 100.5, 101.5, 1.5, E)


def p30(x):
    O, Od, E, El, Ey, Gm = '2b2427', '1a1517', 'ff6a1f', 'ffa53a', 'ffe27a', '5a4a52'
    lo = hem(40, 7, 2, 3, 3)
    for j in range(3):
        cloth(x, 0, 1, j*.22, j*.22+.27, [O, Od][j % 2], lo, .4+.5*j, n=3)
    cloth(x, 0, 1, .66, .78, Od, lo, 1.4, n=3)
    count = 7
    for i in range(count):
        a, b = i/count, (i+1)/count
        m = (a+b)/2
        ln = 1.0 if i % 2 else .82
        shape(x, [(a, .76), (b, .76), (b-.02, ln-.12), (m, ln), (a+.02, ln-.16)], Od, lo, 1.4)
        shape(x, [(a+.015, .97), (b-.015, .97), (m, .56 if i % 2 else .64)], E, lo, 1.6)
        shape(x, [(a+.04, .94), (b-.04, .94), (m, .7 if i % 2 else .76)], Ey, lo, 1.7)


def s30():
    O, Od, E, El, Ey = '2b2427', '1a1517', 'ff6a1f', 'ffa53a', 'ffe27a'
    fitted(Od, E)
    dome([(-8, 11.6, 11.8), (-6, 12.6, 12.8), (0, 13.2, 13.4), (5, 11, 11.2), (8.6, 6.4, 6.6), (10, 1.2, 1.4)],
         [Od, O, Od, O, Od], 3.4, 10)
    lame(-8.6, .8, 11.8, E, 3.4, 1, 12, 10)
    for z, w, c in ((-2.5, 13.05, E), (3.2, 11.75, El)):
        loft([(z, w, w*1.015, 3.4, 0), (z+.8, w-.15, w*1.015-.15, 3.4, 0)], [c], 10)


# 31 Moonsilk drape: one-shoulder diagonal silk drape, open angel sleeves, asymmetric trailing skirt.
def t31(sex):
    Lc, Ld, Vt, Vtd, Sv, Gl = 'b9a6e0', '9a86c6', '3a2a5c', '291e44', 'dfe6f0', 'd4a8ff'
    R = fit(sex, BASE)
    hull(R, [Vt, Vtd, Vt, Vt])
    for back in (False, True):
        xplate(R, (-15, 5), (2, 15), 98, 143, 1.0, Lc, None, back)
        for x0 in (-10, -4, 1):
            xplate(R, (x0, x0+1.4), (x0+11, x0+12.2), 100, 141, 1.3, Ld, None, back)
        xplate(R, (-14.4, -13), (2, 3.4), 98, 143, 1.4, Gl, None, back)
    rows = sweep([(146, 147.2, 10.6, 8.6), (140.2, 142.2, 21.2, 14), (127, 130, 25.5, 15.8)], [Lc, Lc], 10, .06, .44)
    sweep([(127, 130, 25.5, 15.8), (125.8, 128.8, 25.7, 16)], [Gl], 10, .06, .44)
    p = Vector((10.5, -13.2, 138.5))
    patch((p+Vector((-2, 0, 1)), p+Vector((0, -.6, 2.6)), p+Vector((2, 0, 0)), p+Vector((0, -.6, -2.6)),
           p+Vector((.6, -.4, 0))), Sv)
    gem(p+Vector((-.6, -.4, 0)), 1.1, Gl, 'ffffff', 1.2)
    q = fp(R, -11.5, 100, 2.2)
    box(q[0], q[1], q[2], 4, 3, 3.6, Sv)


def p31(x):
    Lc, Ld, Vt, Sv, Gl = 'b9a6e0', '9a86c6', '3a2a5c', 'dfe6f0', 'd4a8ff'
    if x < 0:
        lo = hem(22, 8, 2, 4, 2)
        cloth(x, 0, 1, 0, 1, Lc, lo, .3, n=4)
        for u in (.18, .44, .72):
            cloth(x, u, u+.035, .05, .95, Ld, lo, .5)
        cloth(x, 0, 1, .96, 1, Gl, lo, .5, n=4)
        shape(x, [(.25, 0), (.29, 0), (.31, .4), (.3, .46), (.285, .41), (.27, .46), (.265, .4)], Gl, lo, 1.0)
    else:
        lo = hem(82, 3, 1, 1, 2)
        cloth(x, 0, 1, 0, 1, Vt, lo, 0, n=3)
        cloth(x, 0, 1, .9, 1, Gl, lo, .2, n=3)


def s31():
    Lc, Ld, Vt, Sv, Gl = 'b9a6e0', '9a86c6', '3a2a5c', 'dfe6f0', 'd4a8ff'
    fitted(Vt, Sv)
    rings = [(3, 6.8, 7.4, 0, .4), (-12, 8.8, 9.6, 0, 1.2), (-28, 11.6, 12.6, 0, 2.2), (-42, 13, 14, 0, 3.2)]
    apatch(rings, .18, .6, 8, [Lc, Lc, Ld])
    apatch([rings[-1], (-43.4, 13.1, 14.1, 0, 3.2)], .18, .6, 8, [Gl])


# 32 Tiered archmage robe: three stacked pagoda capes, square pagoda sleeves, gold belt medallion, tiered robe.
def t32(sex):
    Rd, Rdd, G, Gd, K, Cy = '7a1f2b', '5a1520', 'e8b64a', 'b4862a', '1d1a20', '6ee8ff'
    R = fit(sex, BASE)
    hull(R, [Rd, Rdd, Rd, Rd])
    for top, bot, c in (((140, 142.4, 19.2, 12.8), (121, 125, 30.5, 17.2), Rdd),
                        ((142, 144, 16.6, 11.8), (128, 132, 26.8, 15.6), Rd),
                        ((144.6, 146.6, 10.5, 8.5), (134.5, 138, 22.6, 14.2), Rdd)):
        sweep([top, bot], [c], 20)
        low = (bot[0]-1.4, bot[1]-1.4, bot[2]+.3, bot[3]+.3)
        sweep([bot, low], [G], 20)
        fringe([ell(*low)(tau*k/20) for k in range(21)], 1.4, .2, [Gd])
    band(R, 98, 106, 1.4, G)
    band(R, 101.4, 102.6, 1.7, K)
    gem(fp(R, 0, 102, 2.0), 3.2, Cy, 'e9ffff', 2.4)


def p32(x):
    Rd, Rdd, G = '7a1f2b', '5a1520', 'e8b64a'
    for z, fl, off, c in ((22, 10, .3, Rdd), (48, 8, 1.1, Rd), (76, 6, 1.9, Rdd)):
        lo = hem(z, fl, 2, 2, 3)
        cloth(x, 0, 1, 0, 1, c, lo, off, n=4)
        cloth(x, 0, 1, .95, 1, G, lo, off+.2, n=4)


def s32():
    Rd, Rdd, G, K = '7a1f2b', '5a1520', 'e8b64a', '1d1a20'
    arm([(-35.8, 12, 12, 0, 1), (-36, 13, 13, 0, 1), (-34, 13, 13, 0, 1), (-32, 12.6, 12.6, 0, 1), (-10, 8.6, 8.6),
         (0, 7.2, 7.6), (4, 4.5, 5.8)], [K, G, Rd, Rdd, Rd, Rd], n=4, phase=.5)


# 33 Heartwood bark: slab bark plates, glowing heartwood core, leaf collar, branching shoulder boughs, leaf skirt.
def t33(sex):
    Bk, Bkd, Bkl, Mo, Lf, Lfd, Gl = '5a3a26', '3f2819', '7a5236', '3c5a2c', '8fc24a', '5f9a34', 'b8ff6a'
    R = fit(sex, BASE)
    hull(R, [Mo])
    for xb, xt, z0, z1, off, col, back in (((-12.5, -1.6), (-13, -2.4), 119, 140, 1.0, Bk, False),
                                           ((1.6, 12.5), (2.4, 13), 117, 139, .9, Bkl, False),
                                           ((-11, -1.2), (-12.5, -1.4), 101, 120, .7, Bkl, False),
                                           ((1.2, 11), (1.4, 12.5), 101, 118, .6, Bk, False),
                                           ((-12, 12), (-13, 13), 101, 140, .6, Bk, True)):
        xplate(R, xb, xt, z0, z1, off, col, Bkd, back)
    chain([fp(R, 0, z, .6) for z in (102, 110, 118, 126, 134, 140)], .6, .4, Gl, 4)
    gem(fp(R, 0, 125, 1.2), 2.6, Gl, 'efffd0', 2.2)
    for k in range(14):
        a = tau*(k+.5)/14
        c = cos(a)
        b = Vector((10*sin(a), -8.2*c, 143.2))
        leaf(b, Vector((3*sin(a), -2.6*c, 6-3*max(0, c))), Vector((cos(a), sin(a), 0))*1.8, Lf if k % 2 else Lfd)
    for k in range(16):
        t0, t1 = k*.5, (k+1)*.5
        rod(surf(R, 101+2.4*(k % 2), t0, 1.6), surf(R, 101+2.4*((k+1) % 2), t1, 1.6), .55, .55, [Lfd, Bkd][k % 2], 4)


def p33(x):
    Bk, Bkd, Mo, Lf, Lfd = '5a3a26', '3f2819', '3c5a2c', '8fc24a', '5f9a34'
    cloth(x, 0, 1, 0, .8, Bkd, hem(66, 3, 1, 1, 2), n=3)
    lo = hem(58, 7, 2, 2, 3)
    for v0, v1, off, cols, sh in ((.36, 1.0, .5, [Lfd, Lf], 0), (0, .66, 1.2, [Lf, Mo], .5)):
        count = 5
        for i in range(-1, count):
            a = max(0, (i+sh)/count)
            b = min(1, (i+sh+1)/count)
            if b-a < .08:
                continue
            m = (a+b)/2
            shape(x, [(a, v0), (b, v0), (b+.012, v0+(v1-v0)*.55), (m, v1), (a-.012, v0+(v1-v0)*.55)],
                  cols[i % 2], lo, off)


def s33():
    Bk, Bkd, Bkl, Mo, Lf, Lfd, Gl = '5a3a26', '3f2819', '7a5236', '3c5a2c', '8fc24a', '5f9a34', 'b8ff6a'
    fitted(Mo, Bkd)
    dome([(-5, 8.2, 8.6), (0, 8.8, 9.2), (4, 6.8, 7.2), (6.5, 2.8, 3.2)], [Bk, Bkl, Bkd], 1.6, 7)

    def bough(p, d, L, r, depth):
        p, d = Vector(p), Vector(d).normalized()
        q = p+d*L
        rod(p, q, r, r*.62, Bk, 5)
        if depth:
            for turn in (-.55, .5):
                e = Vector((d.x*cos(turn)-d.z*sin(turn), d.y, d.x*sin(turn)+d.z*cos(turn)))
                bough(p+d*L*.6, e, L*.55, r*.6, depth-1)
        else:
            leaf(q, d*3.6, Vector((d.z, 0, -d.x))*1.4, Lf, Lfd)
            stud(q, .9, Gl)
    bough((3, -.5, 5), (.3, -.1, 1), 10, 1.3, 2)
    bough((6.5, 1.5, 3), (.85, .3, .55), 8, 1.1, 1)


# 34 Starward orbit: night robe with a floating halo ring round the shoulders, crescent horns, orb pauldrons.
def t34(sex):
    Nt, Ntd, Sv, Svd, G, Cy, Wh = '1a1f3a', '12162b', 'd8e2f0', 'a9b6c8', 'e8c25a', '7df3ff', 'f6fbff'
    R = fit(sex, BASE)
    hull(R, [Nt, Ntd, Nt, Nt])
    for xs, z, c, r in ((-6, 132, Wh, 1.0), (4, 128, Cy, 1.3), (-2, 118, Wh, .8), (8, 112, Wh, .9), (-9, 106, Cy, 1.0),
                        (2, 138, Wh, .7), (10, 124, Cy, .8)):
        q = Vector(fp(R, xs, z, .4))
        patch((q+Vector((-r, 0, 0)), q+Vector((0, 0, -r*1.4)), q+Vector((r, 0, 0)), q+Vector((0, 0, r*1.4))), c)
    for s in (-1, 1):
        chain([(7.5*s, -6.8, 143.5), (10.5*s, -5.6, 148.5), (12.5*s, -2.6, 153), (12*s, .8, 156.5)], 1.4, .1, Sv, 5)
    hoop((0, 0, 152.3), (0, -19.6, -3.6), (29, 0, 0), .89, 1.0, [Sv, Svd], 32)
    hoop((0, 0, 152.3), (0, -19.6, -3.6), (29, 0, 0), .8, .89, [Cy], 32)
    for a in (.12, .88, .38, .62):
        c = Vector((0, 0, 152.3))+Vector((0, -19.6, -3.6))*.9*cos(tau*a)+Vector((29, 0, 0))*.9*sin(tau*a)
        orb(c, 2.4, [Cy, Wh, Cy, Wh])
    band(R, 100, 102.6, 1.0, Sv)
    gem(fp(R, 0, 101.3, 1.5), 1.8, G, Cy, 1.6)


def p34(x):
    Nt, Ntd, Sv, Cy, Wh = '1a1f3a', '12162b', 'd8e2f0', '7df3ff', 'f6fbff'
    lo = hem(24, 13, 4, 5, 2)
    cloth(x, 0, 1, 0, 1, Nt, lo, .3, n=4)
    cloth(x, 0, .03, 0, 1, Sv, lo, .5)
    cloth(x, 0, 1, .95, 1, Sv, lo, .5, n=4)
    for u, v, c in ((.3, .4, Wh), (.5, .62, Cy), (.7, .3, Wh), (.42, .8, Wh), (.85, .7, Cy), (.25, .7, Cy)):
        shape(x, [(u-.012, v), (u, v-.025), (u+.012, v), (u, v+.025)], c, lo, .6)


def s34():
    Nt, Ntd, Sv, Svd, Cy, Wh = '1a1f3a', '12162b', 'd8e2f0', 'a9b6c8', '7df3ff', 'f6fbff'
    fitted(Nt, Sv)
    orb((2.4, 0, 1.6), 7.6, [Svd, Sv, Sv, Svd], 8)
    hoop((2.4, 0, 2.2), (9.6, 0, -3.2), (0, 9.8, 0), 1.0, 1.15, [Cy], 16)
    orb((2.4+11.6, 0, -1.6), 1.2, [Wh], 5)


# ================================================================== build all
def tris():
    return sum(len(f)-2 for f in faces)


for i in range(3, 35):
    g = globals()
    for sex in range(2):
        g['t%d' % i](sex)
        if tris() > 1500:
            print('torso: Tunic%d%d has %d triangles' % (i, sex, tris()))
        part('Tunic%d%d' % (i, sex), show=False)
    for index, x in enumerate((-1, 1)):
        g['p%d' % i](x)
        if tris() > 1500:
            print('torso: Panel%d%d has %d triangles' % (i, index, tris()))
        verts[:] = [(a, b+10, c-104) for a, b, c in verts]
        part('Panel%d%d' % (i, index), 104, show=False).location.y -= 10
    g['s%d' % i]()
    if tris() > 1500:
        print('torso: Sleeve%d has %d triangles' % (i, tris()))
    part('Sleeve%d' % i, 140, 18, show=False)
