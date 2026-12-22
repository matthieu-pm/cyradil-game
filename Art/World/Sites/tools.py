"""Shapes shared by every piece in the wild. Centimetres, X east, Y north, Z up, fronts facing south (-Y)."""
import math
import random
import sys
from contextlib import contextmanager
from pathlib import Path

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root/'Art'))
from mathutils import Euler, Matrix, Vector
from blocks import colors, faces, mesh, scene, verts

tau = math.tau
sin, cos, pi, sqrt = math.sin, math.cos, math.pi, math.sqrt
sides = (-1, 1)
rand, pick, uni = random.randint, random.choice, random.uniform

oak = ['754337', '864c38', '93583b', '6d4036', '814635']
timber = ['724635', '804c34', '925637', '6c4033', '9e603b']
grey = ['7d6a5a', '8c7866', '6e5d50', '998570']
bark = ['5b3928', '6b4231', '4e3024']
dark, coal = '462e2a', '28232b'
iron, steel = ['343345', '3f4152', '2d2c3a'], ['8791a3', '9aa5b5', '737d90']
brass, gold = 'b97743', 'ffc573'
teal, jade, wine = '154453', '368b87', '9c3943'
cream, rope = 'e4cc98', 'c99355'
canvas = ['d9c08f', 'e4cc98', 'cfb383']
stone = ['998f7d', 'b0a58c', 'a89a80', '8c857a', 'a29782']
granite = ['7c7f86', '8b8e93', '6f727b', '979a9c', '84868b']
sand = ['d2ab6e', 'c99d60', 'dcb97e', 'be9156', 'd6b274']
mossy = ['7a8072', '868a78', '6b7166', '939582']
basalt = ['3d3a44', '4a4650', '34313b', '56515a']
moss = ['54813b', '6b943d', '799647', '476f38']
snow = ['eef4f8', 'e2ecf4', 'f7fafc', 'd5e3ee']
ice = ['9fd3e6', 'b9e2ef', '84c0dc', 'd2eff6', '6fb0d2']
ember = ['f4a036', 'ee5d26', 'ffc754']
bone = ['efe4c8', 'e0d1ad', 'f6eeda', 'cfbf9b']
leaf = ['3c653b', '618032', '92a33e', '507336', '779440']
hay = ['d8b158', 'caa14a', 'e2bf6c', 'bd9340']

glowing = ([], [], [])
solids, lights, doors = [], [], []


def rgb(c, jitter=.045):
    """A pigment, picked from a list if given one, and never quite the same twice."""
    if isinstance(c, (list, tuple)):
        c = pick(c)
    k = uni(1-jitter, 1+jitter)
    return tuple(min(1, v/255*k)**2.2 for v in bytes.fromhex(c))+(1.,)


def shade(c, k):
    if isinstance(c, (list, tuple)):
        return [shade(v, k) for v in c]
    return ''.join(f'{min(255, max(0, round(v*k))):02x}' for v in bytes.fromhex(c))


def mix(a, b, t):
    return ''.join(f'{round(p+(q-p)*t):02x}' for p, q in zip(bytes.fromhex(a), bytes.fromhex(b)))


def ramp(v, a, b):
    t = min(1, max(0, (v-a)/(b-a)))
    return t*t*(3-2*t)


@contextmanager
def at(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1):
    """Build in a frame of its own, turned in degrees and then moved."""
    v, g, o, l, d = len(verts), len(glowing[0]), len(solids), len(lights), len(doors)
    yield
    m = Matrix.Translation((x, y, z)) @ Euler(tuple(map(math.radians, (rx, ry, rz)))).to_matrix().to_4x4()
    m = m @ (Matrix.Diagonal((*s, 1)) if isinstance(s, tuple) else Matrix.Scale(s, 4))
    verts[v:] = [tuple(m @ Vector(p)) for p in verts[v:]]
    glowing[0][g:] = [tuple(m @ Vector(p)) for p in glowing[0][g:]]
    solids[o:] = [[m @ p for p in box] for box in solids[o:]]
    lights[l:] = [(m @ p, c) for p, c in lights[l:]]
    doors[d:] = [m @ p for p in doors[d:]]


@contextmanager
def glow():
    """What is built here is drawn with the glowing material."""
    v, f, c = len(verts), len(faces), len(colors)
    yield
    n = len(glowing[0])-v
    glowing[0].extend(verts[v:])
    glowing[1].extend(tuple(i+n for i in face) for face in faces[f:])
    glowing[2].extend(colors[c:])
    del verts[v:], faces[f:], colors[c:]


def solid(x, y, w, d, h, z=0):
    solids.append([Vector((x+i*w/2, y+j*d/2, z+k*h)) for i in sides for j in sides for k in (0, 1)])


def light(x, y, z, c='ffb04a'):
    lights.append((Vector((x, y, z)), c))


def door(x, y):
    doors.append(Vector((x, y, 0)))


def poly(points, c):
    n = len(verts)
    verts.extend(tuple(p) for p in points)
    faces.append(tuple(range(n, n+len(points))))
    colors.extend(rgb(c)*len(points))


def sheet(points, c):
    """A flat face seen from both sides, with a little thickness so the two never fight."""
    p = [Vector(v) for v in points]
    front, back = rgb(c), rgb(shade(c, .82))
    # Bent quads must fold along the same diagonal on both sides, so they are cut here.
    for i in range(1, len(p)-1):
        q = [p[0], p[i], p[i+1]]
        n = (q[1]-q[0]).cross(q[2]-q[0])
        if n.length < 1e-6:
            continue
        n = n.normalized()*.7
        for t, tint in (([v+n for v in q], front), ([v-n for v in q[::-1]], back)):
            m = len(verts)
            verts.extend(map(tuple, t))
            faces.append((m, m+1, m+2))
            colors.extend(tint*3)


hexa = ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))


def solid8(points, c):
    n = len(verts)
    verts.extend(tuple(p) for p in points)
    faces.extend(tuple(n+i for i in f) for f in hexa)
    colors.extend(rgb(c)*24)


def box(x, y, z, w, d, h, c):
    """Centred, as everywhere else in Art."""
    solid8([(x+i*w/2, y+j*d/2, z+k*h/2) for k in sides for j in sides for i in sides], c)


def up(x, y, z, w, d, h, c):
    """A box standing on z."""
    box(x, y, z+h/2, w, d, h, c)


def chunk(x, y, z, w, d, h, c, rz=None, top=.82, lean=(0, 0)):
    """A hewn block standing on z, narrower at the top and turned a little."""
    a = math.radians(uni(-9, 9) if rz is None else rz)
    p = []
    for k, f in ((0, 1), (h, top)):
        for j in sides:
            for i in sides:
                u, v = i*w/2*f+(lean[0] if k else 0), j*d/2*f+(lean[1] if k else 0)
                p.append((x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a), z+k))
    solid8(p, c)


def frame(a, b):
    axis = Vector(b)-Vector(a)
    axis.normalize()
    u = Vector((1, 0, 0)) if abs(axis.z) > .97 else axis.cross(Vector((0, 0, 1))).normalized()
    return u, u.cross(axis).normalized(), axis


def beam(a, b, w, c, d=None, tip=1):
    """A squared timber between two points, w across and d deep."""
    u, v, _ = frame(a, b)
    d = d or w
    a, b = Vector(a), Vector(b)
    # u, v and the axis make a left-handed frame, so the across direction is mirrored to face outwards.
    solid8([p-u*i*w*f/2+v*j*d*f/2 for p, f in ((a, 1), (b, tip)) for j in sides for i in sides], c)


def rod(a, b, r, tip=None, c=oak, n=6, cap=True):
    u, v, _ = frame(a, b)
    a, b = Vector(a), Vector(b)
    tip = r if tip is None else tip
    unit = [-u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    lo, hi = [a+e*r for e in unit], [b+e*tip for e in unit]
    for i in range(n):
        poly((lo[i-1], lo[i], hi[i], hi[i-1]), c)
    if cap:
        poly(lo[::-1], c)
        poly(hi, c)


def limb(points, radii, c, n=6):
    """A bent bough or root through several points."""
    for i in range(len(points)-1):
        rod(points[i], points[i+1], radii[i], radii[i+1], c, n)


def crystal(a, b, r, c, n=6, tip=.24):
    """A prism with a sharp end, each facet catching the light differently."""
    a, b = Vector(a), Vector(b)
    u, v, _ = frame(a, b)
    neck = a+(b-a)*(1-tip)
    unit = [-u*cos((i+.5)*tau/n)+v*sin((i+.5)*tau/n) for i in range(n)]
    lo, hi = [a+e*r*.86 for e in unit], [neck+e*r for e in unit]
    for i in range(n):
        poly((lo[i-1], lo[i], hi[i], hi[i-1]), c)
        poly((hi[i-1], hi[i], b), c)


def lathe(x, y, z, profile, c, n=10, sx=1, sy=1, cap=True):
    """Rings of (height, radius) joined by flat facets. A list of lists colours ring by ring."""
    rows = [[(x+r*sx*cos((i+.5)*tau/n), y+r*sy*sin((i+.5)*tau/n), z+h) for i in range(n)] for h, r in profile]
    paint = lambda k: c[k % len(c)] if isinstance(c[0], (list, tuple)) else c
    for k in range(len(rows)-1):
        for i in range(n):
            poly((rows[k][i-1], rows[k][i], rows[k+1][i], rows[k+1][i-1]), paint(k))
    if cap:
        poly(rows[0][::-1], paint(0))
        poly(rows[-1], paint(len(rows)-2))


def hoop(x, y, z, r, w, h, c, n=12, arc=(0, 1), sy=1):
    """A ring, or part of one, lying flat: w thick and h high, standing on z."""
    for i in range(n):
        t = [tau*(arc[0]+(arc[1]-arc[0])*(i+k)/n) for k in (0, 1)]
        q = [(x+f*cos(a), y+f*sy*sin(a)) for f in (r-w/2, r+w/2) for a in t]
        a, b, e, f = q
        solid8([(*p, z+k*h) for k in (0, 1) for p in (a, e, b, f)], c)


def arch(x, y, z, r, w, d, c, n=9, rise=1, arc=(0, .5)):
    """Voussoirs standing in the east-west plane, sprung at z."""
    first = len(verts)
    hoop(0, 0, -d/2, r, w, d, c, n, arc)
    verts[first:] = [(x+a, y-t, z+b*rise) for a, b, t in verts[first:]]


def wheel(x, y, z, r, w, c, spokes=8, axle='x', thick=None, n=12):
    thick = thick or r*.16
    with at(x, y, z, ry=90 if axle == 'x' else 0, rx=90 if axle == 'y' else 0):
        hoop(0, 0, -w/2, r-thick/2, thick, w, c, n)
        for i in range(spokes//2):
            with at(rz=360*i/spokes):
                box(0, 0, 0, 2*r-thick*1.5, r*.12, w*.55, c)
        lathe(0, 0, -w*.75, [(0, r*.2), (w*1.5, r*.2)], shade(c, .8), 8)


def line(a, b, sag=0, w=5, c=rope, n=6):
    """A slack rope or cable."""
    a, b = Vector(a), Vector(b)
    p = [a.lerp(b, i/n)-Vector((0, 0, sag*4*(i/n)*(1-i/n))) for i in range(n+1)]
    for i in range(n):
        beam(p[i], p[i+1], w, c)


def chain(a, b, sag=0, s=30, c=iron):
    """Links of size s, every other one turned on edge."""
    a, b = Vector(a), Vector(b)
    n = max(2, round((b-a).length*(1+2.7*(sag/(b-a).length)**2)/(s*.72)))
    p = [a.lerp(b, i/n)-Vector((0, 0, sag*4*(i/n)*(1-i/n))) for i in range(n+1)]
    for i in range(n):
        m = (p[i+1]-p[i]).normalized()*s*.14
        beam(p[i]-m, p[i+1]+m, s*(.62 if i % 2 else .24), c, s*(.24 if i % 2 else .62))


def cloth(f, nu, nv, c):
    """A curved sheet. f gives a point for u and v from 0 to 1, c a colour for each cell."""
    for i in range(nu):
        for j in range(nv):
            q = [f((i+a)/nu, (j+b)/nv) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            sheet(q, c(i, j) if callable(c) else c)


def bricks(a, b, z, h, th, c, run=62, course=42, top=None, hole=None, rough=5):
    """Coursed stones from a to b on the plan. top(t, m) gives the broken height at t metres... in cm along the wall."""
    ax, ay = a
    dx, dy = b[0]-ax, b[1]-ay
    size = math.hypot(dx, dy)
    with at(ax, ay, z, rz=math.degrees(math.atan2(dy, dx))):
        for k in range(max(1, round(h/course))):
            n = max(1, round(size/run))
            cuts = [size*(i+(.5 if k % 2 else 0))/n for i in range(n+1)]
            cuts = [0]+[t for t in cuts if 12 < t < size-12]+[size]
            for s, e in zip(cuts, cuts[1:]):
                m, zz = (s+e)/2, (k+.5)*course
                if top and zz > top(m) or hole and hole(m, zz):
                    continue
                box(m, uni(-rough, rough)*.5, zz, e-s-uni(0, 3), th+uni(-rough, rough), course-uni(0, 2.5), c)


def crag(w, d, h, c, cap, mouth=None, cell=130, rise=None):
    """A rock face, highest at the back, with an opening (half width, height, depth) in its south side."""
    ny = max(2, round(d/cell/.86))
    cy = d/ny
    hue = pick(cap) if isinstance(cap, (list, tuple)) else cap
    for j in range(ny):
        # Rows are broken into uneven, staggered blocks so no grid shows from above.
        cuts, x = [-w/2], -w/2
        while x < w/2-cell*.7:
            x = min(w/2, x+cell*uni(.62, 1.34)*(1.12 if j else 1))
            cuts.append(x)
        for lo, hi in zip(cuts, cuts[1:]):
            x, cx, y = (lo+hi)/2, hi-lo, (j+.5)*cy-d/2+uni(-.2, .2)*cy
            u, v = 2*x/w, (j+.5)/ny
            top = h*(rise(u, v) if rise else (1-.62*abs(u)**2.4)*(.62+.38*ramp(v, 0, .6)))*uni(.74, 1.14)
            base = -25
            if mouth and y-cy*.6 < -d/2+mouth[2]:
                if abs(x) < mouth[0]+4:
                    base = mouth[1]+uni(0, 12)
                    top = max(top, base+70)
                elif abs(x)-cx*.56 < mouth[0]:
                    edge = mouth[0]+4
                    cx = max(60, abs(x)+cx*.6-edge)
                    x = math.copysign(edge+cx*.56, x)
            if top < 40:
                continue
            n = max(1, round((top-base)/(cell*uni(.95, 1.5))))
            for k in range(n):
                z = base+(top-base)*k/n
                q = 1.16-.2*k/n
                chunk(x+uni(-8, 8), y+uni(-8, 8), z, cx*q, cy*q*1.1, (top-base)/n+6, c, top=.9 if k < n-1 else uni(.62, .86))
            if cap and uni(0, 1) < .9:
                for i in range(3):
                    chunk(x+uni(-.24, .24)*cx, y+uni(-.24, .24)*cy, top-rand(8, 26), cx*uni(.5, .84), cy*uni(.5, .9), uni(26, 38),
                          mix(hue, pick(cap) if isinstance(cap, (list, tuple)) else cap, .45), uni(-30, 30), .74)


def scree(x, y, r, n, c, small=14, big=46, sy=1):
    for _ in range(n):
        t, q, s = uni(0, tau), r*sqrt(uni(0, 1)), uni(small, big)
        chunk(x+q*cos(t), y+q*sin(t)*sy, -4, s, s*uni(.7, 1), s*uni(.45, .8), c, rz=uni(0, 90), top=.7)


def boulder(x, y, s, c, cap=None, h=.8):
    a = uni(0, 90)
    chunk(x, y, -10, s, s*.88, s*h*.62+10, c, a, .94)
    chunk(x+uni(-.06, .06)*s, y, s*h*.6, s*.9, s*.8, s*h*.4, c, a+uni(6, 20), .66)
    if cap:
        chunk(x, y, s*h*.97, s*.56, s*.5, s*.1, cap, a, .8)


def tuft(x, y, z=0, s=30, c=leaf, n=4):
    for i in range(n):
        t = i*tau/n+uni(0, 1)
        beam((x, y, z-3), (x+cos(t)*s*.55, y+sin(t)*s*.55, z+s*uni(.7, 1.1)), s*.2, c, s*.13, .3)


def ivy(x, y, z, drop, c=leaf, w=34, n=None):
    """Leaves hanging down a south face from z."""
    for i in range(n or max(2, round(drop/24))):
        q = i/(n or max(2, round(drop/24)))
        box(x+uni(-w, w)*(1-.5*q), y-uni(0, 8), z-drop*q, uni(18, 36), 14, uni(16, 30), c)


def flame(x, y, z, s, c=('ee5d26', 'f4a036', 'ffe08a')):
    with glow():
        chunk(x, y, z, s*.8, s*.8, s*1.1, c[0], 45, .3, (s*.1, 0))
        chunk(x-s*.24, y-s*.18, z, s*.5, s*.5, s*1.35, c[1], 12, .16, (s*.08, 0))
        chunk(x+s*.2, y-s*.22, z, s*.42, s*.42, s*.95, c[1], 60, .16)
        chunk(x, y-s*.34, z, s*.36, s*.3, s*.75, c[2], 20, .15)


def lantern(x, y, z, s=1, c='ffbd4e'):
    """Hangs or stands with its middle at z."""
    with glow():
        box(x, y, z, 20*s, 20*s, 32*s, c)
    for i in sides:
        box(x, y, z+i*19*s, 30*s, 30*s, 6*s, iron)
        for j in sides:
            box(x+i*13*s, y+j*13*s, z, 4*s, 4*s, 36*s, iron)
    chunk(x, y, z+21*s, 26*s, 26*s, 12*s, brass, 0, .4)
    light(x, y, z, c)


def barrel(x, y, z=0, s=1, c=timber, lying=None):
    with at(x, y, z, s=s, ry=0 if lying is None else 90, rz=lying or 0):
        lathe(0, 0, 0, [(0, 29), (22, 36), (62, 36), (84, 29)], c, 9)
        for h, r in ((9, 34), (66, 37)):
            hoop(0, 0, h, r-1, 6, 8, iron, 9)
        lathe(0, 0, 83, [(0, 24), (3, 24)], shade(oak[2], 1.1), 7)


def crate(x, y, z=0, s=64, rz=None, c=timber):
    with at(x, y, z, rz=uni(-14, 14) if rz is None else rz):
        up(0, 0, 0, s-7, s-7, s-4, c)
        for i in sides:
            for j in sides:
                up(i*s*.46, j*s*.46, 0, s*.13, s*.13, s, dark)
            up(i*s*.46, 0, s*.88, s*.12, s*.8, s*.12, oak)
            up(0, i*s*.46, s*.88, s*.8, s*.12, s*.12, oak)
        beam((-s*.4, -s*.47, s*.1), (s*.4, -s*.47, s*.88), s*.11, oak[2], s*.08)


def sack(x, y, z=0, s=44, c=('c9ab76', 'b99a66', 'd6bb88')):
    lathe(x, y, z, [(0, s*.42), (s*.3, s*.52), (s*.68, s*.4), (s*.84, s*.14), (s*1.02, s*.24)], list(c), 7)


def shield(x, y, z, r, c, trim=brass, rx=78):
    with at(x, y, z, rx=rx):
        lathe(0, 0, 0, [(0, r), (r*.12, r*.94), (r*.2, r*.3)], [[trim], c if isinstance(c, list) else [c]], 10)
        lathe(0, 0, r*.18, [(0, r*.24), (r*.14, r*.14)], trim, 6)


def skull(x, y, z, s, rz=0, c=bone):
    """Faces south."""
    with at(x, y, z, rz=rz, s=s):
        chunk(0, 2, 5, 17, 18, 13, c, 0, .78)
        box(0, -4, 4, 11, 9, 8, c)
        for i in sides:
            box(i*4, -7.6, 10, 5, 3, 5, '2a211f')
        box(0, -8.4, 5.5, 2.4, 2, 3, '2a211f')
        for i in (-3, 0, 3):
            box(i, -8.6, 1.4, 2, 1.6, 2.6, 'fbf5e4')


def pennant(x, y, z, size, c, trim=gold, n=5, wave=.16):
    """A long tongue of cloth flying east from its pole."""
    f = lambda u, v: (x+u*size, y+sin(u*5)*size*wave*u, z-v*size*.42*(1-u*.75)-u*size*.1)
    cloth(f, n, 2, lambda i, j: trim if i == n-1 else c)


def gable(x, y, z, w, d, rise, c, rows=7, cols=8, over=30, thick=16, gap=None, ridge=None):
    """Tiles over a ridge that runs north to south. gap(row, column, side) leaves holes."""
    half = w/2+over
    for s in sides:
        a = math.atan2(rise, w/2)
        for i in range(rows):
            for j in range(cols):
                if gap and gap(i, j, s):
                    continue
                u = half*(i+.5)/rows
                q = half/rows/cos(a)
                with at(x+s*u, y-d/2-over+(j+.5)*(d+2*over)/cols, z+rise-u*rise/(w/2), ry=s*math.degrees(a)):
                    box(0, 0, uni(0, 4), q+7, (d+2*over)/cols-1.5, thick, c)
    for j in range(cols):
        if not (gap and gap(0, j, 1)):
            box(x, y-d/2-over+(j+.5)*(d+2*over)/cols, z+rise+thick*.7, w*.09+14, (d+2*over)/cols-1, thick*1.1, ridge or shade(c, .85))


def studs(x, y, z, w, h, wall, frame_c, posts=3, brace=True, d=16):
    """A half-timbered panel on a south face."""
    up(x, y, z, w, d, h, wall)
    for i in range(posts):
        up(x-w/2+w*i/(posts-1), y-4, z, 18, d+8, h, frame_c)
    for t in (8, h-8):
        box(x, y-4, z+t, w+14, d+8, 17, frame_c)
    if brace:
        for s in sides:
            beam((x+s*w*.46, y-6, z+h*.36), (x+s*w*.22, y-6, z+h-8), 13, frame_c, d)
