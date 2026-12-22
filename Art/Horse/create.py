"""Model and animate the riding horse: blender -b --factory-startup --python-exit-code 1 -P Art/Horse/create.py

Writes Content/Voxels/Horse/{Bay,Grey,Black}: rigid parts, <Coat>.txt and <Coat>.poses in the creatures' format, with
the clips Idle, Walk, Gallop and Rear at 30 fps. The horse faces -Y here and stands on z = 0.
The saddle part turns about the rider's hips, so a rider attached to it needs no offset. rig.txt repeats that and
gives the ground each gait covers in one loop, so the game can play it at the rate that keeps the hooves still.
"""
import math
import random
import struct
import sys
from math import acos, atan2, cos, degrees, pi, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
from blocks import box, colors, faces, mesh, pick, rgba, verts
from export import save

folder = here.parents[1]/'Content/Voxels/Horse'
folder.mkdir(parents=True, exist_ok=True)
sides = (-1, 1)
clips = {'Idle': 121, 'Walk': 33, 'Gallop': 17, 'Rear': 61}
strides = {'Walk': 180, 'Gallop': 500}
uni = random.uniform

leather = ['6b3a24', '774229', '5f3320']
strap = ['3f2419', '4a2b1d']
brass = 'd99a4a'
gold = 'ffc573'

coats = {
    'Bay': dict(body=['8f4c27', '9a552c', '844423'], top=['6f381f', '783d21'], belly=['a9673a', 'b0703f'],
                points=['2a1c19', '33221d'], mane=['1f1615', '2a1d1a', '37251f'], muzzle=['3a2620', '46302a'],
                blaze='f4ead8', socks=('hindL', 'hindR'), cloth=['154453', '1b5262'], trim=gold, roll='9c3943'),
    'Grey': dict(body=['bcc2c8', 'c8cdd1', 'b0b7bf'], top=['a3abb5', 'adb5bd'], belly=['dcdedd', 'e6e6e2'],
                 points=['5c636f', '69717d'], mane=['eeece4', 'dcdcd8', 'c4c8cb'], muzzle=['6d6f79', '7b7d86'],
                 blaze=None, socks=(), cloth=['8c2f3a', '9c3943'], trim='f2d9a0', roll='3d6472'),
    'Black': dict(body=['2f303b', '363844', '2a2a34'], top=['24242d', '2a2b35'], belly=['3f414e', '474957'],
                  points=['1f1f27', '25252e'], mane=['17171e', '1f1f28', '2b2c38'], muzzle=['24242c', '2e2e37'],
                  blaze='f1ece0', socks=('foreL', 'hindR'), cloth=['d8c49a', 'cdb88c'], trim='9c3943', roll='154453'),
}

pivots = {
    'body': (0, 0, 128), 'neck': (0, -58, 150), 'mane': (0, -82, 194), 'head': (0, -103, 217),
    'earL': (-7, -101, 231), 'earR': (7, -101, 231),
    'tail': (0, 84, 152), 'tailMid': (0, 108, 122), 'tailTip': (0, 116, 84), 'saddle': (0, 0, 172),
}
parents = {'neck': 'body', 'mane': 'neck', 'head': 'neck', 'earL': 'head', 'earR': 'head',
           'tail': 'body', 'tailMid': 'tail', 'tailTip': 'tailMid', 'saddle': 'body'}
fore = [(17, -52, 112), (17, -51, 56), (17, -51, 18)]
hind = [(17, 54, 124), (19, 34, 92), (17, 68, 56), (17, 63, 18)]
limbs = {leg+side: [Vector((s*x, y, z)) for x, y, z in points]
         for leg, points in (('fore', fore), ('hind', hind)) for s, side in zip(sides, 'LR')}
names = {'fore': ('Upper', 'Lower', 'Hoof'), 'hind': ('Upper', 'Lower', 'Cannon', 'Hoof')}
bit = Vector((8.5, -136, 188))
grip = Vector((7, -32, 182))


# ---- Drawing --------------------------------------------------------------------------------------------------------

def poly(points, c, away=None):
    p = [Vector(v) for v in points]
    if away is not None and (p[1]-p[0]).cross(p[2]-p[0]).dot(sum(p, Vector())/len(p)-Vector(away)) < 0:
        p.reverse()
    n = len(verts)
    verts.extend(map(tuple, p))
    faces.append(tuple(range(n, n+len(p))))
    colors.extend(rgba(pick(c) if isinstance(c, (list, tuple)) else c)*len(p))


def smooth(rows, cuts):
    """Catmull-Rom between the hand-placed sections, so a few numbers give a rounded limb."""
    out = []
    for i in range(len(rows)-1):
        a, b, c, d = rows[max(0, i-1)], rows[i], rows[i+1], rows[min(len(rows)-1, i+2)]
        for k in range(cuts):
            t = k/cuts
            out.append([.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p, q, r, s in zip(a, b, c, d)])
    return out+[list(rows[-1])]


def section(row, n, turn=.5, square=.88):
    """One ring: x, y, z of the centre, half width, reach toward the back, reach toward the belly, tilt."""
    x, y, z, w, up, down, tilt = row
    t = radians(tilt)
    ring = []
    for i in range(n):
        a = tau*(i+turn)/n
        p, q = sin(a), cos(a)
        p, q = math.copysign(abs(p)**square, p), math.copysign(abs(q)**square, q)
        v = q*(up if q > 0 else down)
        ring.append(Vector((x+p*w, y+v*sin(t), z+v*cos(t))))
    return ring


def hull(rows, paint, n=12, cuts=2, turn=.5, square=.88, cap=True):
    """Skin through the sections. paint(i, u) gives the colour of sector i (0 along the back) at u along the run."""
    rows = smooth(rows, cuts) if cuts > 1 else rows
    rings = [section(r, n, turn, square) for r in rows]
    mid = [Vector(r[:3]) for r in rows]
    for j in range(len(rings)-1):
        u = (j+.5)/(len(rings)-1)
        for i in range(n):
            poly((rings[j][i-1], rings[j][i], rings[j+1][i], rings[j+1][i-1]), paint(min(i, n-i), u), (mid[j]+mid[j+1])/2)
    if cap:
        poly(rings[0], paint(1, 0), mid[1])
        poly(rings[-1], paint(1, 1), mid[-2])


def rod(a, b, r, tip=None, c=strap, n=5):
    a, b = Vector(a), Vector(b)
    tip = r if tip is None else tip
    axis = (b-a).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    unit = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    lo, hi = [a+e*r for e in unit], [b+e*tip for e in unit]
    for i in range(n):
        poly((lo[i-1], lo[i], hi[i], hi[i-1]), c, (a+b)/2)
    poly(lo, c, b)
    poly(hi, c, a)


def path(points, r, c=strap, n=4):
    for a, b in zip(points, points[1:]):
        rod(a, b, r, r, c, n)


def lock(points, widths, thick, c):
    """A flat blade of hair through the points, its broad side facing out."""
    p = [Vector(v) for v in points]
    rings = []
    for i, q in enumerate(p):
        axis = (p[min(i+1, len(p)-1)]-p[max(i-1, 0)]).normalized()
        out = Vector((1 if q.x >= 0 else -1, 0, .35))
        side = axis.cross(out).normalized()
        out = side.cross(axis).normalized()
        w, d = widths[i], thick*(widths[i]/max(widths))**.5
        rings.append([q+side*w, q+out*d, q-side*w, q-out*d])
    tone = pick(c)
    for j in range(len(rings)-1):
        for i in range(4):
            poly((rings[j][i-1], rings[j][i], rings[j+1][i], rings[j+1][i-1]), tone if i % 2 else c, (p[j]+p[j+1])/2)
    poly(rings[0], tone, p[1])
    poly(rings[-1], tone, p[-2])


def slab(points, depth, c, away):
    """A flat panel with a little thickness, standing off from the given point."""
    p = [Vector(v) for v in points]
    n = (p[1]-p[0]).cross(p[2]-p[0]).normalized()
    if n.dot(sum(p, Vector())/len(p)-Vector(away)) < 0:
        n = -n
    q = [v+n*depth for v in p]
    mid = sum(p+q, Vector())/(2*len(p))
    poly(q, c, mid)
    for i in range(len(p)):
        poly((p[i-1], p[i], q[i], q[i-1]), c, mid)


# ---- The horse ------------------------------------------------------------------------------------------------------

#        x   y    z    wide  up  down tilt
trunk = [(0, 90, 138, 7, 9, 13, 0), (0, 83, 137, 19, 17, 25, 0), (0, 68, 134, 27.5, 27, 32, 0), (0, 48, 132, 30, 30, 34, 0),
         (0, 26, 129, 30, 26, 37, 0), (0, 4, 127, 31, 24.5, 39, 0), (0, -20, 128, 30, 27, 40, 0), (0, -44, 131, 27, 34, 39, 0),
         (0, -62, 131, 23.5, 32, 36, 0), (0, -76, 130, 17, 23, 26, 0), (0, -83, 130, 9, 12, 14, 0)]


def girth(y, grow=0., n=16):
    """The trunk's own ring at y, let out a little: tack lies on this."""
    for a, b in zip(trunk, trunk[1:]):
        if b[1] <= y <= a[1]:
            t = (y-a[1])/(b[1]-a[1])
            row = [p+(q-p)*t for p, q in zip(a, b)]
            for k in (3, 4, 5):
                row[k] += grow
            return section(row, n, 0)


class Horse:
    def __init__(self, name):
        self.name, self.coat, self.parts = name, coats[name], {}
        random.seed(name)
        self.trunk()
        self.neck()
        self.head()
        self.tail()
        for key in limbs:
            self.leg(key)
        self.saddle()
        self.reins()

    def part(self, key, pivot=None):
        p = Vector(pivot or pivots[key])
        verts[:] = [tuple(Vector(v)-p) for v in verts]
        self.parts[key] = mesh(f'{self.name}.{key}')

    def hide(self, i, u):
        c = self.coat
        if self.name == 'Grey' and 1 < i < 6 and u < .55 and uni(0, 1) < .3:
            return ['98a1ac', 'a2abb5']
        return c['top'] if i <= 1 else c['belly'] if i >= 6 else c['body']

    def trunk(self):
        hull(trunk, self.hide, 16, 2)
        c = self.coat
        for s in sides:
            # Shoulder blade and haunch stand proud of the barrel.
            hull([(s*13, -40, 158, 5, 9, 8, -70), (s*18, -46, 142, 11, 16, 14, -78), (s*19, -52, 122, 12, 18, 16, -85),
                  (s*17, -55, 104, 8, 12, 11, -90)], lambda i, u: c['body'], 8, 1)
            hull([(s*13, 56, 156, 6, 15, 14, -90), (s*18, 56, 140, 13, 25, 24, -90), (s*19, 54, 120, 13, 23, 25, -90),
                  (s*17, 48, 100, 9, 15, 17, -90)], lambda i, u: self.hide(3, .2), 9, 1)
            # Breast muscles.
            hull([(s*8, -76, 140, 8, 6, 5, -90), (s*9, -78, 126, 9, 8, 6, -90), (s*8, -70, 110, 6, 6, 5, -90)],
                 lambda i, u: c['body'], 7, 1)
        self.part('body')

    def neck(self):
        c = self.coat
        rows = [(0, -44, 144, 20, 26, 34, 38), (0, -60, 160, 17, 23, 29, 48), (0, -76, 180, 13, 19, 22, 56),
                (0, -90, 200, 10.5, 15, 16, 58), (0, -101, 216, 9.5, 12, 13, 46), (0, -108, 223, 8, 8, 11, 20)]
        hull(rows, lambda i, u: c['top'] if i == 0 else c['belly'] if i >= 5 and self.name == 'Grey' else c['body'], 12, 2, 0)
        self.part('neck')
        # The mane falls to the off side, with a few locks blown across the crest.
        hull([(0, -36, 160, 3, 7, 8, 40), (0, -57, 192, 4.6, 6, 10, 52), (0, -74, 212, 4.6, 6, 9, 55), (0, -92, 226, 4, 5, 8, 35), (0, -101, 227, 2.4, 3, 5, 10)],
             lambda i, u: c['mane'], 7, 2, 0)
        crest = smooth([(0, -34, 164), (0, -44, 180), (0, -57, 197), (0, -72, 214), (0, -87, 226), (0, -99, 230)], 3)
        for k, p in enumerate(crest):
            u = k/(len(crest)-1)
            p = Vector(p)
            for s, long in ((1, 1.), (-1, .42)):
                drop = (30+12*sin(u*pi))*long*uni(.88, 1.1)
                w = 5.6 if s > 0 else 4.6
                lock([p+Vector((-s*1.5, 1, 1)), p+Vector((s*8, -1, 0)), p+Vector((s*(13+4*(1-u)), 2, -drop*.5)),
                      p+Vector((s*(13.5+6*(1-u)), 5+uni(-2, 3), -drop))], [w*1.1, w*1.15, w*.95, 1.1], 2.6, c['mane'])
        self.part('mane')

    def head(self):
        c = self.coat
        d = Vector((0, -.70, -.714))
        up = Vector((0, -.714, .70))
        root = Vector((0, -104, 222))
        at = lambda s, v=0, x=0: root+d*s+up*v+Vector((x, 0, 0))
        row = lambda s, w, a, b: (*at(s), w, a, b, -45)
        rows = [row(-8, 6, 5, 8), row(0, 9.5, 10, 13), row(12, 12, 11.5, 19), row(24, 11.6, 10.5, 17.5), row(37, 8.8, 9, 11.5),
                row(50, 7.4, 7.6, 8.6), row(60, 7.9, 7.6, 9.4), row(67, 7, 6, 8), row(70.5, 4, 3, 4.5)]

        def paint(i, u):
            if c['blaze'] and i == 0 and (.2 < u < .8 if self.name == 'Bay' else .24 < u < .42):
                return c['blaze']
            return c['muzzle'] if u > .76 else c['belly'] if i >= 5 and self.name != 'Bay' else c['top'] if i == 0 else c['body']
        hull(rows, paint, 12, 2)
        # The lower jaw and lip.
        hull([row(44, 5, -5, 11.5), row(54, 5.4, -5, 12.6), row(62, 5, -5, 12.2), row(65.5, 3, -6, 10)], lambda i, u: c['muzzle'], 8, 1)
        for s in sides:
            eye = at(16.5, 4.4, s*11.6)
            hull([(*(eye+d*-5.2), .8, 1, 1, -45), (*(eye+d*-2), 2.2, 3.4, 2.8, -45), (*(eye+d*2), 2.2, 3.2, 2.8, -45), (*(eye+d*5), .7, .8, 1, -45)],
                 lambda i, u: '17120f', 8, 1)
            glint = at(15.4, 6, s*13.7)
            box(*glint, 1, 1.5, 1.5, 'f7f2e6')
            hull([(*at(9, 8.6, s*9.4), 1.6, 1.4, 1.4, -45), (*at(16, 9.2, s*11), 2.6, 1.6, 2, -45), (*at(24, 7.6, s*10), 1.4, 1, 1.2, -45)],
                 lambda i, u: c['top'], 6, 1)
            hull([(*at(60, 2.8, s*6.4), .5, 1, 1, -45), (*at(63, 3.2, s*7.2), 1.5, 2.4, 2, -45), (*at(66, 2, s*6), .5, .8, .8, -45)],
                 lambda i, u: '120e0d', 6, 1)
            # Bridle: cheekpiece, bit ring and a brass boss at the brow.
            path([at(1, 9, s*9), at(5, 1, s*12.6), at(27, -5, s*12.4), at(42, -4, s*9.2), at(53, -4, s*8.6)], 1.25)
            for k in range(8):
                a, b = tau*k/8, tau*(k+1)/8
                rod(at(55+3.8*cos(a), -4+3.8*sin(a), s*9.2), at(55+3.8*cos(b), -4+3.8*sin(b), s*9.2), .9, .9, brass, 4)
            box(*at(6, 4.2, s*12.4), 2.4, 4.6, 4.6, gold)

        def band(s, w, a, b, tint, r=1.3):
            ring = section((*at(s), w, a, b, -45), 12)
            path(ring+ring[:1], r, tint)
        band(43, 8.8, 9, 11, c['trim'])
        band(6, 11.4, 11.6, 16.6, strap)
        # Forelock.
        for x, long in ((-3.6, 17), (0, 23), (3.8, 19), (1.4, 14)):
            lock([at(-7, 11, x*.4), at(0, 14, x*.8), at(long*.55, 13.6, x*1.2), at(long, 11.8, x*1.7)], [3.4, 4.2, 3.6, .7], 1.9, c['mane'])
        self.part('head')
        for s, side in zip(sides, 'LR'):
            x, y, z = pivots['ear'+side]
            ear = [(x, y+1, z-4, 4.2, 3, 3, -90), (x+s*.8, y, z+4, 4.8, 3.2, 3, -90), (x+s*1.6, y-.6, z+11, 3.7, 2.4, 2.4, -90),
                   (x+s*.7, y-2, z+19.5, .6, .6, .6, -90)]
            hull(ear, lambda i, u: c['points'] if u > .66 else c['body'], 8, 1)
            poly([(x-s*1.4, y-3.7, z-1), (x+s*3.4, y-3.8, z+2), (x+s*3.4, y-3.8, z+10), (x+s*.9, y-3.4, z+16), (x-s*.8, y-3.7, z+8)],
                 c['muzzle'], (x, y, z+4))
            self.part('ear'+side)

    def tail(self):
        c = self.coat
        t, m, e = (Vector(pivots[k]) for k in ('tail', 'tailMid', 'tailTip'))
        wrap = lambda i, u: c['mane']
        hull([(0, 78, 152, 5, 5, 6, 10), (0, 90, 152, 7, 7, 7, -20), (0, 102, 142, 9.5, 9, 9, -46), (0, 109, 124, 11, 10, 10, -72),
              (0, 111, 113, 10, 9, 9, -84)], wrap, 8, 1)
        for x in (-5, 0, 5):
            lock([(x*.6, 90, 157), (x, 104, 149), (x*1.5, 118, 128), (x*1.6, 121, 104)], [3, 4.6, 4.4, .8], 2.4, c['mane'])
        self.part('tail')
        hull([(0, 108, 130, 8, 7, 7, -76), (0, 111, 116, 11.5, 10.5, 10, -84), (0, 115, 98, 12.5, 11, 11, -84), (0, 117, 80, 11, 9.5, 9.5, -88)], wrap, 8, 1)
        for x, y in ((-9, 116), (9, 116), (-4, 125), (5, 124)):
            lock([(x*.8, y-6, 124), (x*1.15, y+1, 106), (x*1.3, y+3, 84), (x*1.2, y+3, 66)], [3, 5, 4.4, .8], 2.6, c['mane'])
        self.part('tailMid')
        hull([(0, 116, 92, 9, 8, 8, -86), (0, 117, 78, 11, 9.5, 9.5, -88), (0, 119, 60, 9.5, 8, 8, -84), (0, 122, 44, 5.4, 4.6, 5, -80), (0, 125, 32, 1, 1, 1, -80)], wrap, 8, 1)
        for x, y, z in ((-7, 118, 40), (7, 119, 36), (0, 128, 40), (-3, 112, 44)):
            lock([(x*.8, y-1, 82), (x*1.2, y+1, 64), (x, y+4, z)], [3.4, 4.8, .8], 2.6, c['mane'])
        self.part('tailTip')

    def leg(self, key):
        c, p = self.coat, limbs[key]
        s = -1 if key[-1] == 'L' else 1
        dark = c['points']
        sock = key in c['socks']
        low = [c['blaze'] or 'f1ece0'] if sock else dark
        hoof = ['a08a6c', '8f7a5e'] if sock else ['3b3230', '463b37'] if self.name != 'Grey' else ['56565c', '62626a']
        if key.startswith('fore'):
            x = s*17
            hull([(x, -52, 122, 8, 12, 12, -90), (x, -52, 106, 10, 14.5, 14, -90), (x, -51.5, 88, 8.4, 11, 11, -90), (x, -51, 70, 6.2, 7.6, 7.6, -90),
                  (x, -51, 58, 5.6, 6.6, 6, -90)], lambda i, u: dark if u > .74 else c['body'], 9, 1)
            self.part(key+'Upper', p[0])
            hull([(x, -51.5, 63, 5.4, 6.4, 5.4, -90), (x, -52, 56, 6.7, 7.8, 6.6, -90), (x, -51, 48, 5.2, 5.6, 5.8, -90), (x, -51, 36, 4.3, 4.6, 5, -90),
                  (x, -51, 22, 4.4, 4.8, 5.4, -90), (x, -51, 16, 4.9, 5.2, 6, -90)], lambda i, u: low if u > .55 else dark, 8, 1)
            self.part(key+'Lower', p[1])
        else:
            x = s*17
            hull([(x, 55, 136, 9, 19, 21, -90), (x+s, 51, 118, 12, 23, 23, -94), (x+s*1.5, 44, 101, 11, 19, 20, -100), (x+s*1.4, 38, 88, 8.6, 12, 14, -108)],
                 lambda i, u: c['body'], 10, 1)
            self.part(key+'Upper', p[0])
            hull([(x+s*1.4, 38, 104, 8.6, 12, 14, -118), (x+s*1.4, 40, 94, 9.4, 13.5, 15, -122), (x+s, 47, 82, 8.4, 11.5, 12.5, -126), (x, 57, 69, 6.4, 8.2, 8.6, -128),
                  (x, 65, 58.5, 5.4, 6.4, 7, -122), (x, 69, 52, 4.4, 5, 5, -104)], lambda i, u: dark if u > .7 else c['body'], 9, 1)
            self.part(key+'Lower', p[1])
            hull([(x, 71, 63, 4.6, 5, 4.4, -90), (x, 69, 55, 6, 6.6, 7.2, -88), (x, 67, 45, 4.8, 5.4, 5.8, -84), (x, 65, 32, 4.4, 4.8, 5, -84),
                  (x, 63.5, 21, 4.6, 5, 5.6, -86), (x, 63, 16, 5, 5.2, 6, -90)], lambda i, u: low if u > .5 else dark, 8, 1)
            self.part(key+'Cannon', p[2])
        x, y, z = p[-1]
        hull([(x, y, z+3, 4.7, 5, 5.6, -90), (x, y-1, z-2, 5.2, 5.6, 6.6, -80), (x, y-4, z-8, 5.6, 6, 6.4, -70)], lambda i, u: low, 8, 1)
        hull([(x, y-4, z-7, 6.2, 6.6, 7, -90), (x, y-5, z-11, 7, 8, 7.4, -90), (x, y-6, .6, 8.2, 10.2, 8.4, -90)], lambda i, u: hoof, 9, 1)
        # A tuft of feather behind the fetlock.
        lock([(x, y+3.4, z+5), (x, y+5.4, z-1), (x, y+4.6, z-8)], [2.4, 2.8, .6], 1.6, low)
        self.part(key+'Hoof', p[-1])

    def saddle(self):
        c = self.coat
        core = Vector((0, 0, 128))
        # Cloth: follows the ribs, bordered, longer behind.
        ys = [-32, -27, -10, 8, 26, 31]
        rings = [girth(y, 1.7) for y in ys]
        half = 4
        idx = list(range(-half, half+1))
        for j in range(len(ys)-1):
            for a, b in zip(idx, idx[1:]):
                edge = j in (0, len(ys)-2) or a == -half or b == half
                quad = [rings[j][a], rings[j][b], rings[j+1][b], rings[j+1][a]]
                poly(quad, c['trim'] if edge else c['cloth'], core)
        rim = [girth(y, .1) for y in ys]
        for j in (0, len(ys)-1):
            for a, b in zip(idx, idx[1:]):
                poly([rings[j][a], rings[j][b], rim[j][b], rim[j][a]], c['trim'], (0, 0, 140))
        # Seat between a raised pommel and cantle.
        seat = [(0, -29, 160, 8, 9, 6, 24), (0, -24, 158, 12, 9.5, 7, 12), (0, -14, 156, 14, 5.4, 6, 0), (0, 0, 155, 16, 4.6, 6, 0),
                (0, 12, 155, 17.5, 6.8, 6, -8), (0, 20, 156, 17, 12, 6, -18), (0, 24, 157, 14, 12, 7, -24)]
        hull(seat, lambda i, u: ['8a5030', '945836'] if i < 3 and .2 < u < .86 else leather, 12, 2, 0)
        rod((0, -28, 167), (0, -31, 175), 3, 2.4, leather, 6)
        hull([(0, -31, 174, 3.4, 3, 3, -60), (0, -32, 177, 4.6, 4, 4, -60), (0, -33, 180, 2.4, 2, 2, -60)], lambda i, u: brass, 7, 1)
        for s in sides:
            flap = [Vector(v) for v in ((s*25, -20, 151), (s*26, 13, 150), (s*33.8, 12, 134), (s*36, 6, 112), (s*35, -12, 108), (s*33, -21, 130))]
            slab([flap[0], flap[1], flap[2], flap[5]], 2.2, leather, core)
            slab([flap[5], flap[2], flap[3], flap[4]], 2.2, leather, core)
            path([v+Vector((s*2.4, 0, .6)) for v in flap[1:]], .8, c['trim'])
            # Stirrup leather and iron, where the riding pose puts the boots.
            path([(s*30, -3, 150), (s*38.6, -5, 128), (s*38, -7, 104)], 1.7, strap)
            iron = [(s*38, -7, 105), (s*32, -7, 99), (s*31, -7, 87), (s*45, -7, 87), (s*44, -7, 99), (s*38, -7, 105)]
            path(iron, 1.3, brass)
            box(s*38, -7, 86.4, 14, 8, 2, brass)
            # Saddlebag.
            y0 = 36
            slab([(s*29, y0-10, 148), (s*29, y0+13, 148), (s*32, y0+13, 122), (s*32, y0-10, 122)], 9, ['7f4a2c', '8a5030'], core)
            slab([(s*36.6, y0-11, 149.5), (s*36.6, y0+14, 149.5), (s*41.8, y0+13, 136), (s*41.8, y0-10, 136)], 1.8, leather, core)
            box(s*43.8, y0+1.5, 136, 2, 5, 6, brass)
        # Girth.
        for y in (-22, -18):
            ring = girth(y, 1.2)
            path([ring[i] for i in range(3, 14)], 1.7, strap)
        # Breastplate with a brass heart.
        path([(-30, -26, 142), (-31, -46, 132), (-24, -70, 125), (-10, -88, 121), (0, -91, 120), (10, -88, 121), (24, -70, 125), (31, -46, 132), (30, -26, 142)], 1.7, strap)
        hull([(0, -90, 126, .6, .6, .6, -90), (0, -91.4, 121, 5, 2.4, 2.4, -90), (0, -90.6, 114, .8, .8, .8, -90)], lambda i, u: gold, 6, 1)
        # Bedroll tied behind.
        rod((-27, 39, 167), (27, 39, 167), 8.4, 8.4, [c['roll']], 8)
        for s in sides:
            rod((s*27, 39, 167), (s*28.4, 39, 167), 6, 5, 'e2c899', 8)
            for k in range(8):
                a, b = tau*k/8, tau*(k+1)/8
                rod((s*14, 39+9*cos(a), 167+9*sin(a)), (s*14, 39+9*cos(b), 167+9*sin(b)), 1.3, 1.3, strap, 4)
        self.part('saddle')

    def reins(self):
        """Each rein runs along -Y from the bit for one centimetre; the clips stretch it to the rider's hand."""
        for side in 'LR':
            rod((0, 0, 0), (0, -1, 0), 1, 1, strap, 4)
            self.part('rein'+side, (0, 0, 0))


# ---- Motion ---------------------------------------------------------------------------------------------------------

def ease(t, a, b):
    t = min(1, max(0, (t-a)/(b-a)))
    return t*t*(3-2*t)


def turn(x=0, y=0, z=0):
    return Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(y), 4, 'Y') @ Matrix.Rotation(radians(x), 4, 'X')


def knee(a, b, u, v, side):
    """The middle joint of a two-bone chain from a to b in the YZ plane, bending toward side (-1 is forward)."""
    span = b-a
    d = min(span.length, (u+v)*.999)
    d = max(d, abs(u-v)*1.001)
    span.normalize()
    along = (u*u-v*v+d*d)/(2*d)
    # Turned with the limb rather than chosen by direction, so a lifted leg never folds the other way.
    across = Vector((0, -span.z, span.y))*side
    return a+span*along+across*math.sqrt(max(0, u*u-along*along))


def aim(rest_a, rest_b, a, b):
    """A bone's matrix: its pivot at a, turned about X so that its rest direction points at b."""
    r, d = Vector(rest_b)-Vector(rest_a), Vector(b)-Vector(a)
    return Matrix.Translation(a) @ Matrix.Rotation(atan2(d.z, d.y)-atan2(r.z, r.y), 4, 'X')


def swing(phase, duty, reach, lift, front, bias=0.):
    """A hoof's forward reach, height and pitch over one stride. Contact starts at phase 0, ahead of the body."""
    phase %= 1
    if phase < duty:
        q = phase/duty
        roll = ease(q, .72, 1)
        return reach*(.5-q)+bias, 5*roll, 34*roll
    q = (phase-duty)/(1-duty)
    # The hoof leaves fast, folds, reaches past its landing and comes down almost still.
    go = -.5+ease(q, 0, .9)*1.06-.06*ease(q, .86, 1)
    up = sin(pi*q**.82)**1.25
    pitch = 34*(1-ease(q, 0, .22))+(78 if front else 62)*sin(pi*min(1, q/.72))**1.2-12*sin(pi*ease(q, .6, 1))
    return reach*go+bias, 5*(1-ease(q, 0, .2))+lift*up, pitch


rest = {k: Vector(v) for k, v in pivots.items()}
gaits = {
    'Walk': dict(duty=.62, phase=dict(hindL=0, foreL=.25, hindR=.5, foreR=.75), lift=dict(fore=15, hind=11), bias=dict(fore=-2, hind=2)),
    'Gallop': dict(duty=.23, phase=dict(hindL=0, hindR=.11, foreL=.33, foreR=.46), lift=dict(fore=44, hind=36), bias=dict(fore=-12, hind=-14)),
}


def pose(clip, t):
    """World matrices of every part at t (0 to 1) through the clip."""
    a = tau*t
    shift, tip, roll, yaw = Vector(), 0, 0, 0
    turns = {k: (0, 0, 0) for k in pivots}
    feet = {}
    for key, p in limbs.items():
        feet[key] = [p[-1].y, p[-1].z, 0]
    if clip == 'Idle':
        flick = lambda at, w=.035: math.exp(-((t-at)/w)**2)
        look = ease(t, .30, .42)-ease(t, .62, .76)
        nod = ease(t, .74, .82)-ease(t, .86, .95)
        shift = Vector((1.2*sin(a), 0, .7*sin(2*a)-.7))
        roll = .8*sin(a)
        turns['neck'] = (2.2*sin(a)+4*nod, 0, 9*look)
        turns['head'] = (-1.5*sin(a+.6)+7*nod, -4*look, 11*look)
        turns['earL'] = (-26*flick(.18)-20*flick(.24)+8*look, -16*flick(.18), 24*flick(.2)-16*look)
        turns['earR'] = (-30*flick(.58)-10*look, 18*flick(.58)+10*flick(.88), -26*flick(.58))
        turns['mane'] = (0, 1.2*sin(2*a), 0)
        swish = flick(.10, .05)-flick(.19, .05)+.8*flick(.66, .05)-.8*flick(.75, .05)
        turns['tail'] = (3*sin(a), 0, 15*swish+3*sin(a))
        turns['tailMid'] = (0, 26*swish, 10*(flick(.13, .05)-flick(.22, .05)))
        turns['tailTip'] = (0, 32*(flick(.14, .05)-flick(.23, .05)+.8*flick(.70, .05)-.8*flick(.79, .05)), 0)
        # One hind foot rests on its toe for a while.
        ease_off = ease(t, .34, .42)-ease(t, .84, .93)
        feet['hindR'] = [feet['hindR'][0]-7*ease_off, 18+5*ease_off, 34*ease_off]
        roll += 1.6*ease_off
    elif clip in gaits:
        g = gaits[clip]
        for key, p in limbs.items():
            kind = key[:4]
            go, up, pitch = swing(t-g['phase'][key], g['duty'], strides[clip]*g['duty'], g['lift'][kind], kind == 'fore', g['bias'][kind])
            feet[key] = [p[-1].y-go, p[-1].z+up, pitch]
        if clip == 'Walk':
            shift = Vector((1.8*sin(a+.9), 0, -2.6+1.3*cos(2*a-1.2)))
            tip = 1.1*sin(2*a+.4)
            roll, yaw = 1.8*sin(a+.7), 1.6*sin(a+2.2)
            nod = sin(2*a+.9)
            turns['neck'] = (5+4.2*nod, 0, -1.6*sin(a+2.2))
            turns['head'] = (-4-3*sin(2*a+.3), 0, 0)
            turns['earL'] = (5*sin(2*a), 0, 4*sin(a))
            turns['earR'] = (5*sin(2*a+.5), 0, 4*sin(a+1))
            turns['mane'] = (0, 2.4*sin(2*a+.2), 0)
            turns['tail'] = (-5+2*sin(2*a), 0, 8*sin(a))
            turns['tailMid'] = (-3*sin(2*a-.6), 9*sin(a-.8), 0)
            turns['tailTip'] = (-4*sin(2*a-1.2), 13*sin(a-1.6), 0)
        else:
            # Rises off the hind feet, comes down over the leading fore, gathers in the air.
            shift = Vector((0, 0, -7-6.5*cos(a-tau*.80)))
            tip = -7*cos(a-tau*.13)
            roll = 1.2*sin(a+.5)
            reach = cos(a-tau*.40)
            turns['neck'] = (22+9*reach, 0, 0)
            turns['head'] = (-22-6*cos(a-tau*.32), 0, 0)
            turns['earL'] = turns['earR'] = (24+5*sin(2*a), 0, 0)
            turns['mane'] = (-5+4*cos(a-tau*.5), 7+6*sin(a+.6), 0)
            turns['tail'] = (52+10*cos(a-tau*.25), 0, 4*sin(a))
            turns['tailMid'] = (6+13*cos(a-tau*.42), 0, 5*sin(a-.7))
            turns['tailTip'] = (-10+17*cos(a-tau*.58), 0, 8*sin(a-1.4))
    else:
        crouch = ease(t, 0, .15)-ease(t, .15, .32)
        high = ease(t, .13, .42)-ease(t, .60, .85)
        land = ease(t, .78, .87)-ease(t, .88, 1)
        paw = high*sin(tau*(t-.36)*4.2)*ease(t, .3, .4)
        tip = 5*crouch-46*high+4*land
        turns['neck'] = (10*crouch+17*high+9*land, 0, 5*high*sin(a*2))
        turns['head'] = (8*crouch+16*high-6*high*sin(a*3)-6*land, 0, 6*high*sin(a*2+1))
        for s, side in zip(sides, 'LR'):
            turns['ear'+side] = (30*high+16*crouch, 0, 0)
        turns['mane'] = (0, 12*high*sin(a*2.5)+8*land, 0)
        turns['tail'] = (24*high-9*crouch+20*land, 0, 14*high*sin(a*2))
        turns['tailMid'] = (24*high, 14*high*sin(a*2-.7), 0)
        turns['tailTip'] = (22*high, 20*high*sin(a*2-1.4), 0)
        shift = Vector((0, 0, -7*crouch-6*land))

    world = {}
    base = Matrix.Translation(rest['body']+shift) @ turn(tip, roll, yaw)
    if clip == 'Rear':
        # Pivots over the hind feet, so the haunches sink and slide under as the forehand lifts.
        hip = Vector((0, 54, 124))
        base = Matrix.Translation(hip+shift+Vector((0, 4*high, -13*high))) @ turn(tip) @ Matrix.Translation(rest['body']-hip)
    world['body'] = base
    for key, parent in parents.items():
        world[key] = world[parent] @ Matrix.Translation(rest[key]-rest[parent]) @ turn(*turns[key])

    for key, p in limbs.items():
        top = base @ (p[0]-rest['body'])
        y, z, pitch = feet[key]
        if clip == 'Rear' and key.startswith('fore'):
            # Forelegs fold under the chest and strike at the air in turn.
            s = -1 if key[-1] == 'L' else 1
            fold = ease(t, .12, .30)-ease(t, .70, .87)
            free = base @ (Vector((p[-1].x, p[-1].y-22-15*s*paw, p[-1].z+44+13*s*paw))-rest['body'])
            y, z = y+(free.y-y)*fold, z+(free.z-z)*fold
            pitch = (62-20*s*paw)*fold
        foot = Vector((top.x, y, z))
        if key.startswith('fore'):
            mid = knee(top, foot, (p[1]-p[0]).length, (p[2]-p[1]).length, -1)
            chain = [top, mid, foot]
        else:
            # The cannon leans with the leg; stifle and hock share the rest of the bend.
            u, v, w = ((p[i+1]-p[i]).length for i in range(3))
            whole = (p[3]-p[0]).length
            lean = atan2(foot.y-top.y, top.z-foot.z)-atan2(p[3].y-p[0].y, p[0].z-p[3].z)
            short = max(0, 1-(foot-top).length/whole)
            tilt = atan2(p[2].y-p[3].y, p[2].z-p[3].z)-lean*.62+short*1.5+radians(pitch)*.42
            hock = foot+Vector((0, sin(tilt), cos(tilt)))*w
            far = (u+v)*.985
            if (hock-top).length > far:
                hock = top+(hock-top).normalized()*far
                foot = hock+(foot-hock).normalized()*w
            chain = [top, knee(top, hock, u, v, -1), hock, foot]
        for i, label in enumerate(names[key[:4]][:-1]):
            world[key+label] = aim(p[i], p[i+1], chain[i], chain[i+1])
        world[key+'Hoof'] = Matrix.Translation(chain[-1]) @ turn(pitch)

    for s, side in zip(sides, 'LR'):
        a_ = world['head'] @ (Vector((s*bit.x, bit.y, bit.z))-rest['head'])
        b_ = world['saddle'] @ (Vector((s*grip.x, grip.y, grip.z))-rest['saddle'])
        d = b_-a_
        world['rein'+side] = Matrix.Translation(a_) @ Vector((0, -1, 0)).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Diagonal((1, d.length, 1, 1))
    return world


def write(horse):
    order = sorted(horse.parts)
    frames = [pose(clip, k/(count-1)) for clip, count in clips.items() for k in range(count)]
    with (folder/f'{horse.name}.txt').open('w') as out:
        print(30, *clips.values(), file=out)
        for key in order:
            print(f'{horse.name}.{key}', file=out)
    with (folder/f'{horse.name}.poses').open('wb') as out:
        for world in frames:
            for key in order:
                p, q, s = world[key].decompose()
                out.write(struct.pack('<10f', p.y, p.x, p.z, -q.y, -q.x, -q.z, q.w, s.y, s.x, s.z))
    for obj in horse.parts.values():
        save(obj, folder)


if __name__ == '__main__':
    for name in coats:
        horse = Horse(name)
        write(horse)
        count = sum(len(o.data.polygons) and sum(len(f.vertices)-2 for f in o.data.polygons) for o in horse.parts.values())
        print(f'{name}: {len(horse.parts)} parts, {count} triangles, {count/12:.0f} boxes')
    with (folder/'rig.txt').open('w') as out:
        print('# Rider\'s hips from the saddle part (cm: north, east, up), then centimetres of ground per loop of each gait.', file=out)
        print('seat saddle 0 0 0', file=out)
        for clip, reach in strides.items():
            print('stride', clip, reach, file=out)
