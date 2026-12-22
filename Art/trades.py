"""Writes the item, tool and bench models of the trades to Content/Voxels/Props/*.vxm, in the format of export.py.

Run with: python3 Art/trades.py [contact sheet .ppm]
Everything stands on z = 0 and faces -Y, except the tools: their grip sits at the origin and their head points up.
"""
from contextlib import contextmanager
from math import cos, hypot, pi, sin, sqrt
from pathlib import Path
import random
import struct
import sys

out = Path(__file__).resolve().parents[1]/'Content/Voxels/Props'
models = {}
faces = []
stack = []


def turn(p, rx, ry, rz):
    x, y, z = p
    for a, kind in ((rx, 0), (ry, 1), (rz, 2)):
        c, s = cos(a*pi/180), sin(a*pi/180)
        if kind == 0: y, z = c*y-s*z, s*y+c*z
        elif kind == 1: x, z = c*x+s*z, c*z-s*x
        else: x, y = c*x-s*y, s*x+c*y
    return x, y, z


@contextmanager
def at(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    stack.append((x, y, z, rx, ry, rz, s))
    yield
    stack.pop()


def place(p):
    for x, y, z, rx, ry, rz, s in reversed(stack):
        a, b, c = turn(tuple(v*s for v in p), rx, ry, rz)
        p = a+x, b+y, c+z
    return p


def tone(color, k):
    return tuple(max(0, min(255, round(v*k))) for v in (bytes.fromhex(color) if isinstance(color, str) else color))


def solid(points, polygons, colors, grain=.07):
    """Adds a convex solid. Polygons are turned to face away from its middle."""
    points = [place(p) for p in points]
    mid = [sum(p[k] for p in points)/len(points) for k in range(3)]
    for n, poly in enumerate(polygons):
        a, b, c = (points[i] for i in poly[:3])
        u, v = [b[k]-a[k] for k in range(3)], [c[k]-a[k] for k in range(3)]
        normal = u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]
        if sum(normal[k]*(a[k]-mid[k]) for k in range(3)) < 0: poly = poly[::-1]
        color = colors[n] if isinstance(colors, list) else colors
        color = tone(color, 1+random.uniform(-grain, grain))
        for i in range(1, len(poly)-1):
            faces.append(([points[poly[0]], points[poly[i]], points[poly[i+1]]], color))


def box(x, y, z, w, d, h, color, grain=.05):
    pts = [(x+i*w/2, y+j*d/2, z+k*h/2) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
    solid(pts, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], color, grain)


def lathe(rings, color, n=8, caps=None, flat=1, grain=.06):
    """Stacks rings of (z, radius) into a round body, one convex slice at a time."""
    for i, ((z0, r0), (z1, r1)) in enumerate(zip(rings, rings[1:])):
        pts = [(r*cos(2*pi*(k+.5)/n), flat*r*sin(2*pi*(k+.5)/n), z) for z, r in ((z0, max(r0, .05)), (z1, max(r1, .05))) for k in range(n)]
        c = color[i] if isinstance(color, list) else color
        sides = [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]
        solid(pts, sides+[tuple(range(n)), tuple(range(n, 2*n))], [c]*n+[caps or c]*2, grain)


def ball(x, y, z, r, color, n=7, squash=1, grain=.07):
    with at(x, y, z):
        lathe([(-r*squash, 0), (-r*.7*squash, r*.72), (0, r), (r*.7*squash, r*.72), (r*squash, 0)], color, n, grain=grain)


def rod(a, b, r, color, n=6, r1=None, caps=None):
    """A round bar from a to b."""
    d = [b[k]-a[k] for k in range(3)]
    length = sqrt(sum(v*v for v in d))
    d = [v/length for v in d]
    side = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)
    u = d[1]*side[2]-d[2]*side[1], d[2]*side[0]-d[0]*side[2], d[0]*side[1]-d[1]*side[0]
    m = sqrt(sum(v*v for v in u))
    u = [v/m for v in u]
    v = d[1]*u[2]-d[2]*u[1], d[2]*u[0]-d[0]*u[2], d[0]*u[1]-d[1]*u[0]
    pts = [tuple(p[k]+q*(u[k]*cos(2*pi*(i+.5)/n)+v[k]*sin(2*pi*(i+.5)/n)) for k in range(3)) for p, q in ((a, r), (b, r if r1 is None else max(r1, .05))) for i in range(n)]
    solid(pts, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n)), tuple(range(n, 2*n))], [color]*n+[caps or color]*2)


def slab(outline, y, d, color, edge=None, grain=.04):
    """A flat convex plate drawn in x and z."""
    n = len(outline)
    pts = [(x, y+k*d/2, z) for k in (-1, 1) for x, z in outline]
    solid(pts, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n)), tuple(range(n, 2*n))], [edge or color]*n+[color]*2, grain)


def gem(x, y, z, r, color, n=8, tall=1.):
    light, dark = tone(color, 1.35), tone(color, .72)
    with at(x, y, z):
        lathe([(-r*1.05*tall, 0), (0, r)], dark, n, grain=.22)
        lathe([(0, r), (r*.42*tall, r*.66)], color, n, caps=light, grain=.2)


def shard(x, y, z, r, h, color, lean=0, spin=0, n=6):
    with at(x, y, z, ry=lean, rz=spin):
        lathe([(0, r*.8), (h*.68, r), (h, 0)], color, n, grain=.16)


def model(name):
    def wrap(make):
        global faces
        random.seed(name)
        faces = []
        make()
        models[name] = faces
        return make
    return wrap


# Metals and dyes: base, light, dark.
wood, bark, leaf, gold, rope = '8a5a34', '5d3d28', '5f9a45', 'f2c14e', 'd9b56a'

# --- Raw materials -----------------------------------------------------------

def ore(rock, vein, crystal=False):
    def make():
        for x, y, z, r, q in ((0, 4, 13, 21, .8), (-17, -5, 9, 13, .85), (16, -7, 10, 14, .8), (3, -14, 7, 11, .75)):
            ball(x, y, z, r, rock, 7, q, .13)
        for x, y, z, r in ((-6, -11, 21, 6), (11, -17, 14, 6), (-19, -15, 10, 5), (4, -23, 8, 5), (6, -4, 29, 6), (22, -13, 15, 4)):
            if crystal: shard(x, y, z-4, r*.85, r*3.4, vein, random.uniform(-25, 25), random.uniform(0, 360))
            else: ball(x, y, z, r, vein, 6, .8, .2)
    return make


for name, rock, vein, crystal in [
        ('OreCopper', '6c6460', 'd9763a', 0), ('OreTin', '6a6d74', 'cfd6dc', 0), ('OreIron', '5d5a5c', 'a8513a', 0), ('OreSilver', '565b69', 'e6eef7', 0),
        ('OreGold', '6b5a4c', 'ffc93c', 0), ('OreCobalt', '4a4f5e', '3d6df0', 0), ('OreCrystal', '6a6078', 'c78bff', 1), ('OreSalt', 'b9a79c', 'fbeee6', 1),
        ('OreObsidian', '2a2533', '5b4b78', 1), ('OreStarmetal', '39405c', '8ff3ff', 1)]:
    model(name)(ore(rock, vein, crystal))


def log(skin, heart, ring):
    def make():
        for x, y, z, r in ((-13, 0, 12, 12), (13, 2, 12, 12), (0, 1, 32, 12)):
            rod((x, -30, z), (x, 30, z), r, skin, 8)
            for y0, k, c in ((-30.4, .82, heart), (-30.8, .5, ring), (-31.2, .22, heart)):
                rod((x, y0, z), (x, y0+1, z), r*k, c, 8)
    return make


def logs(name, skin, heart, ring):
    def make():
        with at(rz=28): log(skin, heart, ring)()
    model(name)(make)


for row in [('LogOak', '7a5636', 'd9ab6c', 'b98548'), ('LogFir', '6b4a3e', 'ecc98d', 'cf9d5c'), ('LogCedar', '8c4b36', 'e59a6a', 'c26d43'),
            ('LogPalm', 'a58a62', 'f0dcae', 'd3b67c'), ('LogIronwood', '3e3a44', '8f7f8c', '5f5462')]:
    logs(*row)


def stems(color, count, height, spread, r=1.5):
    tips = []
    for i in range(count):
        a = 2*pi*i/count+.4
        tip = spread*cos(a), spread*sin(a)*.7, height*random.uniform(.85, 1.05)
        rod((tip[0]*.2, tip[1]*.2, 0), tip, r, color, 5)
        tips.append(tip)
    return tips


def leafy(color, count=6, reach=15, z=8):
    for i in range(count):
        a = 360*i/count
        with at(0, 0, z, rx=0, ry=-32, rz=a):
            slab([(2, -3), (reach*.6, -5), (reach, 0), (reach*.6, 5), (2, 3)], 0, 1.6, color)


def leaves(color, count=6, reach=17, z=5, up=28):
    """Broad leaves lying outward from the stem."""
    for i in range(count):
        with at(0, 0, z, rz=360*i/count+15):
            with at(ry=-up):
                pts = [(2, -1.5, 0), (reach*.55, -reach*.24, 0), (reach, 0, 0), (reach*.55, reach*.24, 0), (2, 1.5, 0), (reach*.5, 0, 2.4)]
                solid(pts, [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5), (0, 1, 2, 3, 4)], color, .12)


@model('HerbFrostcap')
def _():
    for x, y, h, r in ((0, 0, 26, 15), (-15, -7, 15, 10), (14, -9, 18, 11)):
        rod((x, y, 0), (x, y, h), r*.28, 'eaf4fb', 7)
        with at(x, y, h): lathe([(-2, r*.9), (3, r), (r*.55, r*.7), (r*.85, 0)], ['bfe3f5', '8cc8ee', 'dff3ff'], 8)


@model('HerbSunpetal')
def _():
    leaves(leaf)
    rod((0, 0, 0), (0, 0, 30), 2, '4f8038')
    with at(0, -3, 34, rx=62):
        for i in range(9):
            with at(rz=40*i): solid([(4, -4, 0), (15, -5, 1), (20, 0, 0), (15, 5, 1), (4, 4, 0), (12, 0, 3)], [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (0, 1, 2, 3, 4)], 'ffc62e', .1)
        with at(z=1): lathe([(0, 8), (4, 6.5), (5.5, 0)], 'a8581c', 8)


@model('HerbGlowmoss')
def _():
    ball(0, 3, 6, 21, '3d6b4c', 8, .55)
    ball(-13, -7, 5, 12, '4c8257', 7, .6)
    ball(14, -6, 5, 12, '447650', 7, .6)
    for x, y, z in ((-6, -6, 15), (7, -8, 14), (0, 5, 19), (-17, -9, 11), (18, -10, 11), (12, 6, 15), (-1, -17, 9)):
        ball(x, y, z, 4.6, '8dffc0', 6)


@model('HerbEmberbloom')
def _():
    leaves('6b4a3a', 5, 16)
    for x, y, z in stems('70402e', 3, 30, 11):
        with at(x, y, z-3):
            lathe([(0, 3), (6, 8), (13, 6.5), (20, 0)], ['c92f1e', 'f2641f', 'ffc34a'], 7)


@model('HerbDreamroot')
def _():
    for a, b, r in (((0, 0, 24), (0, -2, 0), 9), ((-2, 0, 14), (-18, -5, 2), 5), ((3, 0, 13), (17, -8, 1), 5), ((0, 0, 8), (3, -15, 0), 4)):
        rod(a, b, r, '8f5fc4', 7, r*.25)
    ball(0, 0, 24, 11, 'a879dd', 8, .8)
    with at(z=30): leaves('56c7b8', 6, 17, 0, 50)
    ball(0, 0, 38, 4, 'ffb7f2', 6)


@model('FibreFlax')
def _():
    for i in range(13):
        a = 2*pi*i/13
        rod((3.4*cos(a), 3.4*sin(a), 0), (12*cos(a), 9*sin(a), random.uniform(38, 50)), 1.3, random.choice(('c9b265', 'b59d50', 'd8c582')), 4)
    with at(z=17): lathe([(0, 8), (5, 8)], 'a8734a', 8)
    for i in range(7):
        a = 2*pi*i/7
        ball(12*cos(a), 9*sin(a), 49, 3.6, '6f9bf0', 6)


@model('FibreCotton')
def _():
    leaves('7f6a3e', 5, 17)
    for x, y, z in stems('6b5236', 4, 24, 14):
        for dx, dy, dz in ((-4, 0, 0), (4, 0, 0), (0, -4, 1), (0, 1, 5)): ball(x+dx, y+dy, z+dz, 6.4, 'fbf7ee', 7)


@model('FibreSilkpod')
def _():
    rod((0, 6, 0), (0, 2, 44), 2, '5f7a45')
    for x, z, k in ((-12, 14, 1), (12, 20, 1), (0, 32, .85)):
        with at(x, -3, z, ry=x*2, s=k):
            lathe([(-14, 0), (-7, 8), (5, 9), (15, 0)], ['b9a7e6', 'd9cdfb', 'efe8ff'], 7)
            rod((0, -8, -8), (0, -8, 10), 1.6, '8fdcc6', 4)
    with at(z=6): leaves(leaf, 4, 14)


def fish(body, belly, fin, s=1.):
    with at(s=s):
        with at(rz=0, ry=90): lathe([(-26, 2), (-18, 7), (-4, 10), (12, 8), (23, 2.5)], body, 8, flat=.6)
        with at(z=-3.2, rz=0, ry=90): lathe([(-20, 3), (-6, 7.4), (10, 6), (20, 2)], belly, 8, flat=.55)
        slab([(21, 0), (35, 11), (30, 0), (35, -11)][:3], 0, 2.4, fin)
        slab([(21, 0), (30, 0), (35, -11)], 0, 2.4, fin)
        slab([(-8, 8), (4, 16), (9, 7)], 0, 2, fin)
        for y in (-5.4, 5.4): ball(-17, y, 2.4, 1.8, '16141f', 6)


@model('Shoal')
def _():
    with at(0, 0, 13, rz=12): fish('4f86a8', 'dfe9ee', 'e08a4a')


@model('RoughGem')
def _():
    ball(0, 2, 12, 19, '7a6f78', 7, .75, .14)
    for x, y, z, r, c in ((-7, -11, 14, 8, 'e8455f'), (8, -12, 12, 7, 'ff7d92'), (1, -4, 22, 8, 'd43350')): gem(x, y, z, r, c, 6)


@model('Amber')
def _():
    with at(0, 0, 18): lathe([(-18, 6), (-8, 16), (6, 17), (15, 9), (19, 0)], ['c86a12', 'ee9320', 'ffb640', 'ffd680'], 7, flat=.75, grain=.14)
    ball(-3, -11, 20, 2.6, '4a2a12', 5)


@model('Pearl')
def _():
    with at(0, 4, 4, rx=12): lathe([(-4, 12), (0, 23), (4, 24)], '7d6a8c', 9)
    with at(0, 13, 6, rx=-62): lathe([(-3, 14), (1, 24), (4, 22)], 'a48fb5', 9)
    ball(0, -1, 16, 11, 'fdf3f6', 9, 1, .03)
    ball(-4, -8, 21, 2.4, 'ffffff', 6)


@model('Moonseed')
def _():
    for x, y, z, a in ((0, 0, 14, 0), (-15, -7, 8, 38), (15, -8, 8, -38)):
        with at(x, y, z, ry=a): lathe([(-13, 0), (-6, 7), (4, 7.5), (14, 0)], ['6d7fd6', 'a7b8ff', 'e8eeff'], 7, flat=.7)


@model('GreatSinew')
def _():
    for i, c in enumerate(('e9cdb0', 'd8ae8c', 'f2dfc6')):
        for k in range(9):
            a, b = 2*pi*k/9, 2*pi*(k+1)/9
            r = 17-i*2.5
            rod((r*cos(a), r*sin(a), 7+i*6), (r*cos(b), r*sin(b), 7+i*6), 3.6, c, 5)
    rod((14, -12, 6), (28, -18, 2), 3, 'd8ae8c', 5, 1)
    with at(-17, 0, 14, ry=0): box(0, 0, 0, 7, 9, 23, '8a4f3c')


# --- Refined materials -------------------------------------------------------

def bar(x, y, z, color, length=42, w=17, h=11, rz=0):
    with at(x, y, z, rz=rz):
        a, b, l, m = w/2, w*.34, length/2, length/2-4
        pts = [(-l, -a, 0), (l, -a, 0), (l, a, 0), (-l, a, 0), (-m, -b, h), (m, -b, h), (m, b, h), (-m, b, h)]
        solid(pts, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
              [color, tone(color, 1.25), color, tone(color, .8), color, tone(color, .85)], .04)


def ingots(color, mark=None):
    def make():
        for y in (-11, 11): bar(0, y, 0, color)
        bar(0, 0, 11.5, tone(color, 1.08), rz=8)
        if mark:
            for x in (-9, 0, 9): gem(x, -1, 23, 3.6, mark, 6, .6)
    return make


for name, color, mark in [('IronBar', '85868f', None), ('BronzeBar', 'b9783c', None), ('SteelBar', 'aab6c8', None), ('SilverBar', 'e3eaf5', None),
                          ('GoldBar', 'f5bd35', None), ('CobaltBar', '4a72d8', None), ('StarAlloy', '7a8fd0', 'b9fbff')]:
    model(name)(ingots(color, mark))


@model('ObsidianPlate')
def _():
    for i, (x, a) in enumerate(((-7, -8), (3, 3), (12, 12))):
        with at(x, i*-8+8, 0, ry=a): slab([(-15, 0), (13, 0), (18, 26), (4, 45), (-13, 36)], 0, 5, ('2b2338', '3b3050', '4d3f6b')[i], '8f7bc0')


@model('Charcoal')
def _():
    for x, y, z, r, a in ((-12, 0, 8, 9, 20), (11, 3, 8, 9, -35), (0, -12, 7, 8, 70), (1, 2, 21, 9, 10)):
        with at(x, y, z, rz=a):
            rod((-13, 0, 0), (13, 0, 0), r, '35323a', 6, r*.8, '57525e')
    for x, y, z in ((-14, -9, 11), (8, -7, 14), (2, -6, 26)): ball(x, y, z, 2.2, 'ff7a2c', 5)


def planks(face, side, count=3):
    def make():
        with at(rz=24):
            for i in range(count):
                for x in (-9.5, 9.5):
                    box(x+(i % 2)*2, (-1)**i*2, 4+i*8.4, 17, 62, 7, tone(face, 1-.05*i+.07*(x > 0)))
                    box(x+(i % 2)*2, (-1)**i*2-31.4, 4+i*8.4, 12, 1, 3, side)
    return make


for name, face, side, count in [('Board', 'b88d5c', '8a6238', 2), ('OakPlank', 'c98f4e', '8f5e2c', 3), ('CedarPlank', 'd8774c', '9c4a2a', 3), ('IronwoodPlank', '6a5d6e', 'b7a3b4', 3)]:
    model(name)(planks(face, side, count))


@model('Pitch')
def _():
    lathe([(0, 15), (4, 18), (26, 20), (31, 18)], [bark, wood, bark], 9, '1d1720')
    for z in (7, 23):
        with at(z=z): lathe([(0, 20.4), (3, 20.8)], '8f939c', 9)
    with at(z=31): lathe([(-1, 16), (1.4, 14)], '2a2130', 9)
    rod((5, -2, 26), (18, -4, 48), 2, 'b78a55')
    ball(-9, -19, 24, 4, '2a2130', 6, 1.7)


@model('Thread')
def _():
    for z, r in ((0, 14), (32, 14)):
        with at(z=z): lathe([(0, r), (4, r)], 'c08a50', 9)
    lathe([(4, 9), (11, 12), (25, 12), (32, 9)], ['ead9b8', 'f7ecd2', 'dcc79e'], 9, grain=.1)
    for z in (9, 14, 19, 24, 29):
        with at(z=z): lathe([(0, 12.3), (1, 12.3)], 'c9b184', 9)
    rod((10, -7, 12), (25, -14, 1), .9, 'f7ecd2', 4)


def bolt(color, trim, sheen=None):
    def make():
        with at(rz=18):
            rod((-27, 5, 12), (27, 5, 12), 12, color, 9, caps=tone(color, .7))
            rod((-27.4, 5, 12), (27.4, 5, 12), 4, 'c08a50', 7)
            box(0, -9, 1.6, 53, 26, 3, tone(color, 1.12))
            for x in (-22, 22): box(x, -9, 3.4, 4, 26, 1, trim)
            if sheen:
                for x in (-11, 0, 11): gem(x, -10, 4, 3.4, sheen, 4, .5)
    return make


for name, color, trim, sheen in [('Linen', 'dccba2', 'a88f5c', None), ('CottonCloth', 'f4f1ea', '6fa0d8', None), ('SilkCloth', 'b98be8', 'f2d36b', None),
                                 ('Dreamweave', '4b57b8', 'aef3ff', 'fbe9ff'), ('Homespun', 'a98a68', '6e5339', None)]:
    model(name)(bolt(color, trim, sheen))


def pelt(color, inner, seam, sigil=None):
    def make():
        with at(0, 0, 25, rx=-14):
            for sx in (-1, 1):
                slab([(0, 25), (sx*13, 27), (sx*17, 12), (sx*13, 0), (0, -2)], 0, 5, color, inner)
                slab([(0, 0), (sx*14, 1), (sx*19, -18), (sx*9, -24), (0, -16)], 0, 5, tone(color, .92), inner)
            for z in (-12, -4, 4, 12, 20): rod((0, -3.2, z), (0, -3.2, z+4), .9, seam, 4)
            if sigil:
                for x, z in ((-9, 13), (9, 13), (-8, -9), (8, -9)): gem(x, -3, z, 3.6, sigil, 6, .7)
    return make


for name, color, inner, seam, sigil in [('Leather', 'a9703f', '7c4c28', 'e7c48c', None), ('CuredLeather', '7d3f2b', '542619', 'f0c070', None),
                                        ('WardedLeather', '3f5568', '263646', '9af7d0', '8dffd0'), ('Hides', 'b89068', 'e2c9a4', '7a5a3a', None)]:
    model(name)(pelt(color, inner, seam, sigil))


@model('CutGem')
def _(): gem(0, 0, 20, 19, 'f0476a')


@model('CrystalLens')
def _():
    with at(0, 0, 27, rx=78):
        for i in range(14):
            a, b = 2*pi*i/14, 2*pi*(i+1)/14
            rod((20*cos(a), 20*sin(a), 0), (20*cos(b), 20*sin(b), 0), 3.2, 'd8a544', 5)
        lathe([(-2.5, 14), (0, 19), (2.5, 14)], ['9fd8ff', 'd9c4ff'], 10, caps='c5eeff', grain=.12)
    rod((0, 2, 6), (0, 4, -0), 4, 'd8a544')


def rune(stone, mark, strokes):
    def make():
        with at(0, 0, 25, rx=-10):
            slab([(-15, -23), (15, -23), (19, -6), (16, 18), (5, 26), (-10, 24), (-18, 8), (-18, -10)], 0, 11, stone, tone(stone, .75), .05)
            for (x0, z0), (x1, z1) in strokes: rod((x0, -5.8, z0), (x1, -5.8, z1), 2, mark, 4)
    return make


model('BlankRune')(rune('a4a1ab', '7a7682', []))
for name, stone, mark, strokes in [
        ('RuneEdge', '7b4a4a', 'ffb14a', [((0, -16), (0, 17)), ((-9, 6), (0, 17)), ((9, 6), (0, 17)), ((-7, -9), (7, -9))]),
        ('RuneHaste', '54708a', 'a9f3ff', [((-8, -15), (5, -2)), ((5, -2), (-5, 4)), ((-5, 4), (8, 17))]),
        ('RuneRoad', '5d7a55', 'd6ff8f', [((-9, -15), (-3, 16)), ((9, -15), (3, 16)), ((-7, -4), (7, -4)), ((-5, 7), (5, 7))]),
        ('RuneDeepen', '4d4a7d', 'b6b0ff', [((-10, 12), (0, 2)), ((10, 12), (0, 2)), ((-10, 0), (0, -10)), ((10, 0), (0, -10))]),
        ('RuneWaken', '6d4a80', 'ffd2ff', [((0, -16), (0, 16)), ((-11, 0), (11, 0)), ((-7, -9), (7, 9)), ((-7, 9), (7, -9))])]:
    model(name)(rune(stone, mark, strokes))


def vial(liquid, shape='round', stopper='b98a55', charm=None):
    def make():
        glass = tone(liquid, 1.3)
        body = {'round': [(0, 9), (4, 16), (16, 18), (25, 12), (29, 6)], 'tall': [(0, 11), (3, 13), (27, 13), (32, 6)], 'flat': [(0, 15), (5, 20), (15, 20), (23, 9), (28, 6)],
                'drop': [(0, 6), (5, 14), (13, 17), (22, 11), (31, 5)], 'square': [(0, 14), (3, 16), (24, 16), (29, 7)]}[shape]
        n = 4 if shape == 'square' else 9
        lathe(body, [tone(liquid, .75), liquid, liquid, glass, glass][:len(body)-1], n, grain=.05)
        top = body[-1][0]
        with at(z=top): lathe([(0, 5.4), (7, 5), (7.1, 7), (10, 7)], ['cfe6ee', 'cfe6ee', 'e9f6fa'], 9)
        with at(z=top+9): lathe([(0, 4.6), (7, 5.4)], stopper, 8)
        ball(-7, -13, 17, 2.6, 'ffffff', 5)
        if charm: gem(0, -17.5 if shape != 'square' else -12, 11, 4.6, charm, 6, .7)
    return make


for name, liquid, shape, charm in [
        ('HerbExtract', '69a83f', 'tall', None), ('SunOil', 'f0a920', 'flat', None), ('FrostEssence', '72bdf2', 'tall', 'eafaff'), ('GlowEssence', '3fd08a', 'tall', 'c9ffe0'),
        ('EmberEssence', 'e4522a', 'tall', 'ffd05a'), ('DreamEssence', '9a5be0', 'tall', 'ffc9f8'), ('PotionGreater', 'd12fb8', 'round', None), ('PotionSuperior', 'e02540', 'round', 'ffe27a'),
        ('PotionStamina', '58b843', 'drop', None), ('PotionMana', '2f72ea', 'drop', None), ('PotionMight', 'e06018', 'square', 'ffd35a'), ('PotionStoneskin', '8d8a86', 'square', 'd8c29a'),
        ('PotionSwiftness', '35c9c0', 'drop', 'f2ffff'), ('PotionAntidote', 'a9d62f', 'flat', None), ('PotionFortune', 'e8b524', 'round', '69e06a')]:
    model(name)(vial(liquid, shape, charm=charm))


@model('Dye')
def _():
    for x, y, c in ((-15, 2, 'd13b72'), (13, 5, '3d6fd0'), (0, -13, 'e9b62d')):
        with at(x, y):
            lathe([(0, 9), (4, 12), (16, 11), (18, 12.5)], 'd6b893', 8, c)
            with at(z=17): lathe([(0, 10), (3.4, 6), (5, 0)], c, 8)


def sack(cloth, fill, tie):
    def make():
        lathe([(0, 15), (5, 20), (19, 19), (28, 11), (31, 9)], [tone(cloth, .85), cloth, cloth, tone(cloth, 1.08)], 9, flat=.85)
        with at(z=30): lathe([(0, 9.6), (3, 9.6)], tie, 8)
        with at(z=33): lathe([(0, 8), (7, 14)], cloth, 8, fill)
        with at(z=39): lathe([(0, 12), (5, 0)], fill, 8)
    return make


model('Flour')(sack('d9c39a', 'fbf6ea', '9a6a3c'))
model('SpiceMix')(sack('b5653c', 'f09a28', 'f3d27a'))


@model('Grain')
def _():
    for i in range(15):
        a = 2*pi*i/15
        q = 11*random.uniform(.5, 1)
        rod((3*cos(a), 3*sin(a), 0), (q*cos(a)*1.25, q*sin(a), 34), 1.2, 'd8a63d', 4)
        with at(q*cos(a)*1.25, q*sin(a), 32): lathe([(0, 1.5), (5, 3.8), (17, 0)], random.choice(('f2c04c', 'e0a52f', 'f7d374')), 5)
    with at(z=15): lathe([(0, 7), (5, 7)], 'a5512f', 8)


# --- Meals -------------------------------------------------------------------

def dish(rim='d8d3cf', r=25):
    lathe([(0, r*.6), (3, r*.95), (5, r)], rim, 10, tone(rim, 1.1))


def bowl(outer, soup, bits):
    def make():
        lathe([(0, 11), (3, 12), (12, 22), (19, 25)], outer, 10, tone(outer, .8))
        with at(z=17.5): lathe([(0, 23), (1.6, 23)], soup, 10)
        random.seed(repr(bits))
        for i in range(11):
            a, q = i*2.4, 5+1.4*i
            ball(q*cos(a), q*sin(a), 20, random.uniform(3, 4.6), bits[i % len(bits)], 6, .7)
        for x in (-5, 4): rod((x, 3, 28), (x+3, 4, 37), 1.2, 'f3f1f5', 4, .4)
    return make


@model('TravelBread')
def _():
    with at(rz=18):
        with at(0, 0, 3, ry=90): lathe([(-26, 4), (-19, 12), (0, 16), (19, 12), (26, 4)], ['b06a2a', 'cf8b3e', 'cf8b3e', 'b06a2a'], 9, flat=.95)
        for x in (-13, 0, 13): rod((x-4, -7, 16.5), (x+4, 5, 17.5), 1.7, 'f4d79c', 4)


@model('BerryTart')
def _():
    lathe([(0, 18), (9, 24), (12, 25)], ['bd7c39', 'dd9d50'], 12, 'e9b56c')
    with at(z=11): lathe([(0, 20), (2, 20)], '7a1f4f', 12)
    for i in range(12):
        a, q = i*2.4, 5.2*sqrt(i)
        ball(q*cos(a), q*sin(a), 15, 4.2, ('5a2a86', '8a2f6d', 'c93a5c')[i % 3], 6)


model('FishStew')(bowl('8a5a3a', 'd98a4a', ['f3e3cf', '6fa54a', 'e07a3a']))
model('SunBroth')(bowl('4f7fae', 'ffcf4a', ['fff0a8', 'ff9c2a', '7cb04c']))
model('SpicedCurry')(bowl('b5452f', 'c9661c', ['f6e8c4', 'e23f2a', '5fa23f']))
model('EmberHotpot')(bowl('3a3440', 'b32616', ['ff8a2c', 'ffd05a', '7a2a20']))


@model('SaltedTrout')
def _():
    dish('e6dccb', 30)
    with at(0, 2, 12, rz=10, s=.86): fish('b5713a', 'e8bd84', 'c4853f')
    for x, y in ((-16, -14), (15, -15)): ball(x, y, 8, 4.5, 'f4dc4a', 6, .6)
    ball(2, -18, 7, 4, '6fa54a', 6, .6)


@model('GlowPie')
def _():
    lathe([(0, 19), (9, 25), (13, 26)], ['b87a3c', 'd99a50'], 12, 'e0a95f')
    with at(z=12): lathe([(0, 23), (7, 15), (9, 0)], 'e7b36a', 12)
    for i in range(6):
        a = pi*i/3+.3
        ball(14*cos(a), 14*sin(a), 18, 3.4, '7dffb4', 6)
    ball(0, 0, 21, 4, '7dffb4', 6)


@model('DreamCake')
def _():
    for z, r, c in ((0, 22, 'b99aea'), (11, 16, 'd9c2f7'), (21, 10, 'f3e7ff')):
        with at(z=z):
            lathe([(0, r), (9, r)], c, 12)
            with at(z=8): lathe([(0, r+1.4), (3, r+.6)], 'fffaff', 12)
    for i in range(6):
        a = pi*i/3
        ball(18.5*cos(a), 18.5*sin(a), 13, 2.6, '56c7b8', 6)
    ball(0, 0, 35, 4.6, 'ff8fd6', 7)


# --- Gems --------------------------------------------------------------------

for name, color, n, tall in [('Emerald', '23b561', 6, 1.15), ('Sapphire', '2f62ea', 10, .9), ('Topaz', 'ffa51f', 8, 1.), ('Ruby', 'e3203f', 8, .95), ('Opal', 'd9e6e2', 9, .8), ('RoseQuartz', 'ff9cc4', 6, 1.25)]:
    def make(color=color, n=n, tall=tall, name=name):
        gem(0, 0, 21, 20, color, n, tall)
        if name == 'Opal':
            for x, y, z, c in ((-8, -13, 21, '7be0ff'), (8, -13, 22, 'ff9ce0'), (0, -10, 27, 'ffe07a')): ball(x, y, z, 3, c, 5)
    model(name)(make)


# --- Tools, in four grades. The grip is at the origin and the head up. --------

grades = [('8a5a34', '8b8d96', '5f6068', None), ('7a4a2a', 'c3cfdf', '7e8aa0', None), ('5a3a3a', '4f7df0', '2c469a', 'f2c14e'), ('2f2a48', '9fd6ff', '6a6fd0', 'fbf0a0')]
for g, (haft, metal, dark, trim) in enumerate(grades):
    def handle(top, r=2.4, low=-20):
        rod((0, 0, low), (0, 0, top), r, haft, 7)
        rod((0, 0, -6), (0, 0, 7), r+.7, tone(haft, .62), 7)
        if trim:
            for z in (low+1, 9): rod((0, 0, z), (0, 0, z+2.4), r+1.1, trim, 7)

    @model(f'Pick{g}')
    def _():
        handle(46)
        box(0, 0, 45, 9, 8, 10, dark)
        for s in (-1, 1):
            rod((s*3, 0, 46), (s*17, 0, 43), 4, metal, 5, 3)
            rod((s*17, 0, 43), (s*29, 0, 34), 3, tone(metal, 1.1), 5, .4)

    @model(f'Axe{g}')
    def _():
        handle(47)
        box(0, 0, 39, 8, 7, 13, dark)
        slab([(3, 34), (14, 27), (17, 39), (14, 52), (3, 45)], 0, 5, metal, dark)
        slab([(13.5, 26), (19, 30), (20.5, 39), (19, 49), (13.5, 53)], 0, 2.4, tone(metal, 1.25))
        box(-6, 0, 39, 7, 6, 9, dark)

    @model(f'Sickle{g}')
    def _():
        handle(14, 2.6, -13)
        ring = [(17-19*cos(a), 26+19*sin(a)) for a in [(-52+i*26)*pi/180 for i in range(9)]]
        rod((0, 0, 12), (ring[0][0], 0, ring[0][1]), 2.4, dark, 5)
        for i, (p, q) in enumerate(zip(ring, ring[1:])):
            k0, k1 = 5.4*(1-i/8.6), 5.4*(1-(i+1)/8.6)
            def inner(p, k): return p[0]+(17-p[0])*k/19, p[1]+(26-p[1])*k/19
            slab([p, q, inner(q, k1), inner(p, k0)], 0, 2.6, tone(metal, 1+.05*(i % 2)), dark)

    @model(f'Rod{g}')
    def _():
        handle(12, 2.6)
        rod((0, 0, 10), (0, 0, 60), 2, haft, 6, 1.3)
        rod((0, 0, 60), (4, 0, 96), 1.3, tone(haft, 1.2), 5, .6)
        for z in (30, 52, 74): rod((-1, -1.5, z), (1.5, -1.5, z+2), 1.9, metal, 5)
        with at(0, -5, 13, rx=90): lathe([(-3, 5.6), (3, 5.6)], metal, 8, dark)
        rod((4, 0, 96), (17, 0, 52), .5, 'f3efe4', 4)
        ball(17, 0, 49, 3.2, 'e2503a', 6)

    @model(f'Knife{g}')
    def _():
        handle(7, 2.8, -10)
        box(0, 0, 8.5, 11, 5, 3, dark if not trim else trim)
        slab([(-3.6, 10), (3.6, 10), (5.4, 24), (2, 37), (-3.6, 27)], 0, 2.2, metal, tone(metal, 1.3))


# --- Wares -------------------------------------------------------------------

def arrows(shaft, head, fletch, wide):
    def make():
        with at(0, 0, 2, ry=17):
            for i, (x, y) in enumerate(((-9, 2), (-3, -4), (3, 3), (9, -3), (0, 8))):
                rod((x*.5, y*.5, 0), (x, y, 50), 1.2, shaft, 5)
                with at(x, y, 49): lathe([(0, wide), (4, wide*.85), (13, 0)], head, 4, grain=.12)
                for a in (0, 90):
                    with at(x*.5, y*.5, 0, rz=a+20*i): slab([(-4, 0), (4, 0), (4, 9), (0, 13), (-4, 9)], 0, .9, fletch)
            with at(z=24): lathe([(0, 8), (5, 8.6)], '8a4f3c', 8)
    return make


model('Broadheads')(arrows('b98a55', 'a7adb8', 'e6e0d2', 5.4))
model('Bodkins')(arrows('d8774c', 'd6e2f2', '4f86c8', 3.4))
model('StarArrows')(arrows('4d465e', '9ff0ff', 'c78bff', 4.6))


@model('Saddle')
def _():
    with at(rz=-22):
        # Flaps hang either side of the seat, with a stirrup on the near one.
        for y, k in ((-13, 1), (13, .8)):
            with at(0, y, 0, rx=(-1 if y < 0 else 1)*12):
                slab([(-13, 28), (15, 28), (11, 6), (4, 1), (-6, 3), (-13, 12)], 0, 4, tone('8a4a2a', k), '5a2f1c')
        for i, (x, z) in enumerate(((-21, 40), (-15, 33), (-6, 29), (5, 29), (14, 33))):
            box(x+3, 0, z, 11, 30-abs(i-2)*3, 9, tone('b9683a', 1+.05*(i % 2)))
        box(-22, 0, 44, 6, 24, 10, 'd8a05a')
        rod((18, 0, 33), (23, 0, 46), 4, 'b9683a', 7)
        ball(24, 0, 48, 6, 'd8a05a', 7)
        rod((2, -18, 26), (2, -20, 6), 1.7, '3d2417', 4)
        for a, b in (((-5, -20, -8), (2, -20, 6)), ((9, -20, -8), (2, -20, 6)), ((-6, -20, -8), (10, -20, -8))): rod(a, b, 1.7, 'c3cfdf', 5)


@model('Harness')
def _():
    for k in range(10):
        a, b = 2*pi*k/10, 2*pi*(k+1)/10
        rod((19*cos(a), 0, 29+23*sin(a)), (19*cos(b), 0, 29+23*sin(b)), 5, '3f5568', 6)
        if k % 2: gem(19*cos(a), -6, 29+23*sin(a), 3.6, 'e8f0fa', 6, .6)
    rod((-19, 0, 29), (19, 0, 29), 3, 'd9e2ee', 6)
    gem(0, -4, 29, 6, '8dffd0', 6, .7)
    with at(0, 0, 53): lathe([(0, 5), (7, 3), (16, 0)], ['e8f0fa', 'c78bff'], 6)


@model('Ladder')
def _():
    with at(0, 0, 0, rx=-13, ry=8):
        for x in (-12, 12): rod((x, 0, 0), (x*.85, 0, 74), 3, wood)
        for z in range(9, 72, 12): rod((-12, 0, z), (12, 0, z), 2, 'b98a55')
        for x in (-10.4, 10.4): rod((x, 0, 72), (x, -9, 77), 2.4, '9aa0ac', 5, 1)


@model('FirePots')
def _():
    for x, y in ((-15, 4), (14, 5), (0, -13)):
        with at(x, y):
            lathe([(0, 8), (6, 13), (17, 12), (22, 7), (25, 8)], ['8f4a2c', 'b5623a', 'b5623a', '8f4a2c'], 8)
            with at(z=24): lathe([(0, 5), (4, 4), (13, 0)], ['ff7a22', 'ffcf4a'], 6)


@model('RamHead')
def _():
    with at(rz=24):
        rod((-32, 0, 18), (6, 0, 18), 13, bark, 9, caps='c99a62')
        for x in (-22, -6): rod((x, 0, 18), (x+5, 0, 18), 14.2, '6d7078', 9)
        with at(6, 0, 18, ry=90): lathe([(0, 15), (12, 14), (22, 8), (26, 5)], ['7d8088', '9aa0ac', '7d8088'], 9)
        for s in (-1, 1):
            rod((12, s*12, 27), (22, s*20, 29), 5, 'c9b58c', 6, 4)
            rod((22, s*20, 29), (30, s*14, 19), 4, 'c9b58c', 6, 1)


@model('Stool')
def _():
    for x, y in ((-12, -10), (12, -10), (0, 13)): rod((x*1.35, y*1.35, 0), (x*.7, y*.7, 30), 3, wood, 7)
    with at(z=29): lathe([(0, 20), (5, 22), (8, 21)], ['a86c38', 'c98f4e'], 10, 'd9a25e')
    with at(z=37): lathe([(0, 11), (.8, 11)], 'a86c38', 10)


@model('GlazedJar')
def _():
    lathe([(0, 11), (8, 19), (22, 21), (34, 12), (38, 10), (42, 13)], ['20507e', '2f79b8', '3f97cf', '2f79b8', '20507e'], 11, '173450')
    with at(z=19): lathe([(0, 21.4), (4, 21.8)], 'f2c14e', 11)
    for s in (-1, 1):
        rod((s*12, 0, 36), (s*22, 0, 32), 2.6, '20507e')
        rod((s*22, 0, 32), (s*20, 0, 22), 2.6, '20507e')


@model('Rug')
def _():
    with at(rz=20):
        box(0, -5, 1.6, 54, 40, 3, 'a5343f')
        for w, d, c in ((46, 32, 'e8bd62'), (40, 26, '31466e'), (22, 12, 'e8bd62')): box(0, -5, 3+.01*(60-w), w, d, 1.2, c)
        for x in (-27, 27):
            for y in range(-22, 14, 5): box(x*1.06, y, 1.2, 4, 2, 1.6, 'f1e2c0')
        rod((-27, 17, 8), (27, 17, 8), 8, 'a5343f', 9, caps='e8bd62')


@model('Mirror')
def _():
    with at(0, 0, 34, rx=80):
        for i in range(14):
            a, b = 2*pi*i/14, 2*pi*(i+1)/14
            rod((17*cos(a), 23*sin(a), 0), (17*cos(b), 23*sin(b), 0), 3.6, 'e3eaf5', 5)
        lathe([(-1.5, 17), (1.5, 17)], 'a9d3ea', 14, flat=1.34, grain=.02)
        rod((-7, -9, 2), (7, 9, 2), 1.4, 'ffffff', 4)
    lathe([(0, 13), (4, 10), (9, 4)], 'c4ccda', 9)
    gem(0, -5, 59, 4.6, '4f7df0', 6, .8)


@model('Cabinet')
def _():
    with at(rz=20):
        box(0, 0, 31, 44, 26, 54, 'a8542f')
        box(0, 0, 60, 50, 31, 5, 'c66a3c')
        box(0, 0, 3, 48, 29, 5, '7c3a20')
        for x in (-10.6, 10.6):
            box(x, -13.6, 32, 18, 1.6, 44, 'c66a3c')
            box(x, -14.8, 32, 11, 1, 33, 'f5bd35')
            box(x, -15.4, 32, 7, 1, 27, '7c3a20')
            ball(x*.22, -16, 32, 2.4, 'fdf3f6', 6)


@model('Screen')
def _():
    for i, x in enumerate((-19, 0, 19)):
        with at(x, 0, 0, rz=(-24, 24, -24)[i]):
            box(0, 0, 32, 20, 3.4, 62, '4d4054')
            box(0, -2, 33, 15, 1, 54, 'f4ecd8')
            rod((-5+3*i, -2.8, 10), (3-2*i, -2.8, 50), 1.1, '5a4a3e', 4)
            for z in (22, 34, 46): ball(-3+3*((z//12+i) % 3), -3, z, 3.6, ('e8567a', 'ff93ad', 'd13b5e')[(z//12+i) % 3], 6)


# --- Gifts -------------------------------------------------------------------

@model('HoneyCask')
def _():
    with at(rz=15):
        with at(0, 0, 19, ry=90):
            lathe([(-22, 14), (-8, 19), (8, 19), (22, 14)], ['b9793a', 'd0924c', 'b9793a'], 10, 'e3b06c')
            for z in (-15, 12):
                with at(z=z): lathe([(0, 18), (4, 18.4)], 'f2c14e', 10)
        for x in (-14, 14): box(x, 0, 3, 7, 30, 7, bark)
        box(0, 0, 39, 13, 9, 3, 'c9342f')
        box(0, -17, 30, 9, 9, 4, 'ffc53a')
        ball(0, -20, 24, 3.4, 'ffb01e', 6, 1.6)


@model('StitchedBanner')
def _():
    rod((-22, 0, 62), (22, 0, 62), 2.4, 'c08a50')
    for x in (-23, 23): ball(x, 0, 62, 4, gold, 7)
    slab([(-17, 60), (17, 60), (17, 18), (0, 7), (-17, 18)], 0, 3, '2f5fae', 'f2c14e')
    slab([(-11, 54), (11, 54), (11, 22), (0, 15), (-11, 22)], -1.6, 1.4, 'f4ecd8')
    gem(0, -3, 38, 9, 'd13b3f', 6, .5)


@model('SilverGoblet')
def _():
    lathe([(0, 14), (3, 13), (6, 4), (20, 3.6), (25, 8), (34, 16), (48, 17)], ['b6c0d0', 'd8e1ee', 'c4cedd', 'c4cedd', 'e3eaf5', 'eef3fb'], 11, '5a2036')
    for a in range(5): gem(16.4*cos(2*pi*a/5-pi/2), 16.4*sin(2*pi*a/5-pi/2), 38, 3.8, 'e3203f', 6, .7)


@model('LacquerBox')
def _():
    with at(rz=20):
        box(0, 0, 11, 48, 32, 20, '9c1f26')
        box(0, 0, 25, 51, 35, 8, 'bb2a30')
        box(0, 0, 19.6, 49.4, 33.4, 2.4, 'f2c14e')
        for x, z in ((-13, 30), (0, 30), (13, 30)): ball(x, 0, z, 4.2, 'fdf3f6', 7, .5)
        box(0, -17.4, 19, 9, 3, 10, 'f2c14e')
        for x in (-20, 20): box(x, -16.4, 9, 5, 2, 14, 'f2c14e')


@model('JewelledClasp')
def _():
    with at(0, 0, 26, rx=82):
        lathe([(-3, 21), (0, 24), (3, 21)], 'f5bd35', 12, grain=.1)
        lathe([(3, 14), (5, 13)], 'ffd978', 12)
    gem(0, -5, 26, 11, '2f62ea', 8, .8)
    for i in range(8):
        a = pi*i/4
        gem(18*cos(a), -4, 26+18*sin(a), 3.6, 'e3203f' if i % 2 else 'fdf3f6', 6, .7)


@model('StarChart')
def _():
    with at(rz=14):
        box(0, 0, 25, 46, 2.4, 40, '1f2a5e')
        for z in (5, 46): rod((-27, 0, z), (27, 0, z), 4.4, 'f2c14e', 8)
        points = [(-16, 34), (-6, 40), (3, 30), (13, 35), (17, 22), (4, 14), (-12, 17)]
        for p, q in zip(points, points[1:]): rod((p[0], -2, p[1]), (q[0], -2, q[1]), .7, '8fa8ff', 4)
        for i, (x, z) in enumerate(points): ball(x, -2.4, z, 2.8 if i % 2 else 2, 'fff3b8', 6)


# --- Trade signs and the odds and ends of the work ----------------------------

@model('TradeSmithing')
def _():
    box(0, 2, 5, 28, 18, 9, '4c4e58')
    box(0, 2, 15, 15, 13, 12, '5b5e69')
    box(0, 2, 25, 38, 19, 10, '7d818d')
    with at(19, 2, 25, ry=90): lathe([(0, 7), (15, 0)], '7d818d', 6)
    with at(-4, -4, 34, ry=62):
        rod((0, 0, 0), (0, 0, 32), 2.4, wood)
        box(0, 0, 3, 20, 11, 11, 'a9b2c0')


@model('TradeTailoring')
def _():
    with at(-7, 0, 0): lathe([(0, 12), (3, 12), (3.1, 8.4), (27, 8.4), (27.1, 12), (30, 12)], ['c08a50', 'c08a50', 'd1486a', 'c08a50', 'c08a50'], 9)
    with at(14, -6, 1, ry=16):
        rod((0, 0, 0), (0, 0, 48), 1.7, 'e3eaf5', 6, 2.4)
        ball(0, 0, 47, 3.8, 'e3eaf5', 6)
    rod((0, -8, 20), (12, -8, 12), 1, 'd1486a', 4)
    rod((12, -8, 12), (25, -6, 44), 1, 'd1486a', 4)


@model('TradeAlchemy')
def _(): vial('3fd08a', 'round', charm='f2c14e')()


@model('TradeCooking')
def _():
    lathe([(3, 14), (8, 21), (24, 23), (29, 20)], ['35323a', '45414c', '35323a'], 10, '24212a')
    with at(z=28): lathe([(0, 18.4), (1.6, 18.4)], 'e08a3a', 10)
    for x, y in ((-7, -5), (6, -7), (1, 6)): ball(x, y, 30, 4, '7cb04c', 6, .6)
    rod((8, 2, 27), (24, 6, 54), 2, 'b98a55')
    for s in (-1, 1): ball(s*23, 0, 23, 4, '6d7078', 6)


@model('TradeJewelling')
def _():
    with at(0, 0, 17, rx=82):
        for i in range(12):
            a, b = 2*pi*i/12, 2*pi*(i+1)/12
            rod((14*cos(a), 14*sin(a), 0), (14*cos(b), 14*sin(b), 0), 3.4, 'f5bd35', 6)
    gem(0, 0, 40, 12, '4fd0ff', 8)


model('TradeEnchanting')(rune('4d4a7d', '9af7ff', [((0, -16), (0, 16)), ((-10, 7), (0, 16)), ((10, 7), (0, 16)), ((-10, -7), (0, 2)), ((10, -7), (0, 2))]))


@model('TradeCarpentry')
def _():
    with at(0, 0, 10, rz=20): box(0, 6, -5, 48, 16, 8, 'c98f4e')
    with at(-4, -4, 26, ry=-24):
        slab([(-24, -5), (22, -9), (22, 9), (-24, 4)], 0, 2.4, 'c3cfdf')
        for x in range(-21, 20, 6): slab([(x, -6), (x+5, -6), (x+2.5, -11)], 0, 2, '9aa6b8')
        box(27, 0, 0, 15, 6, 20, wood)
        box(27, -.4, 0, 6, 6.6, 9, bark)


@model('Glint')
def _():
    for a in (0, 90):
        with at(rz=a):
            slab([(-3, 0), (0, -14), (3, 0), (0, 14)], 0, 2.6, 'fff1b0', 'ffc94a')
            slab([(-9, 0), (0, -3), (9, 0), (0, 3)], 0, 2.6, 'fff1b0', 'ffc94a')


@model('Ripple')
def _():
    random.seed(11)
    for r, c in ((26, 'd8f2ff'), (45, 'a9dcf5'), (66, '86c6ea')):
        for i in range(18):
            if (i+r) % 5 == 0: continue
            a, b = 2*pi*i/18, 2*pi*(i+.82)/18
            solid([(r*cos(a), r*sin(a), 1), (r*cos(b), r*sin(b), 1), ((r+4)*cos(b), (r+4)*sin(b), 1), ((r+4)*cos(a), (r+4)*sin(a), 1), (r*cos((a+b)/2), r*sin((a+b)/2), 3)],
                  [(0, 1, 2, 3), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], c)
    with at(4, -4, 9, rz=30, ry=-28, s=.9): fish('4f86a8', 'dfe9ee', 'e08a4a')
    with at(-30, 22, 0, rz=130, ry=12, s=.7): fish('5d93b0', 'dfe9ee', 'e08a4a')


@model('Ladle')
def _():
    rod((0, 0, -46), (0, 0, 18), 2.2, 'b98a55')
    with at(0, 0, -56): lathe([(0, 4), (3, 8), (11, 9)], '9aa0ac', 8, '5a5e68')


def write():
    for name, tris in models.items():
        with (out/(name+'.vxm')).open('wb') as stream:
            stream.write(b'VXM2')
            for points, color in tris:
                rgb = (round((v/255)**2.2*255) for v in color)
                stream.write(struct.pack('<9f4B', *(c for x, y, z in points for c in (y, x, z)), *rgb, 255))
    print(f'Wrote {len(models)} models, {sum(map(len, models.values()))} triangles')


def sheet(path, size=96, across=16):
    """The icons as GuildArt::Portrait draws them, for looking at."""
    rows = -(-len(models)//across)
    w, h = across*size, rows*size
    image = bytearray(bytes((41, 38, 60))*(w*h))
    c, s, tilt = cos(.6), sin(.6), .34
    up = sqrt(1-tilt*tilt)
    sun = tuple(v/sqrt(.48**2+.65**2+.58**2) for v in (.48, .65, .58))
    for n, tris in enumerate(models.values()):
        def project(p):
            x, y = p[1], p[0]
            d = c*x+s*y
            return c*y-s*x, -up*p[2]-tilt*d, up*d-tilt*p[2]
        flat = [([project(p) for p in tri], color) for tri, color in tris]
        low = [min(p[k] for t, _ in flat for p in t) for k in range(2)]
        high = [max(p[k] for t, _ in flat for p in t) for k in range(2)]
        scale = (size-6)/max(high[0]-low[0], high[1]-low[1])
        ox, oy = (n % across)*size+size/2, (n//across)*size+size/2
        depth = {}
        for t, color in flat:
            v = [((p[0]-(low[0]+high[0])/2)*scale+ox, (p[1]-(low[1]+high[1])/2)*scale+oy, p[2]*scale) for p in t]
            a, b, q = v
            d, e = [b[k]-a[k] for k in range(3)], [q[k]-a[k] for k in range(3)]
            m = d[1]*e[2]-d[2]*e[1], d[2]*e[0]-d[0]*e[2], d[0]*e[1]-d[1]*e[0]
            if abs(m[2]) < 1e-5: continue
            size3 = sqrt(sum(k*k for k in m))
            light = .68+.62*max(0, sum(m[k]*sun[k] for k in range(3))/size3*(1 if m[2] > 0 else -1))
            for y in range(max(0, int(min(p[1] for p in v))), min(h-1, int(max(p[1] for p in v))+1)+1):
                for x in range(max(0, int(min(p[0] for p in v))), min(w-1, int(max(p[0] for p in v))+1)+1):
                    u = ((x-a[0])*e[1]-(y-a[1])*e[0])/m[2]
                    r = ((y-a[1])*d[0]-(x-a[0])*d[1])/m[2]
                    if u < 0 or r < 0 or u+r > 1: continue
                    z = a[2]+u*d[2]+r*e[2]
                    if z >= depth.get((x, y), 1e9): continue
                    depth[x, y] = z
                    image[3*(y*w+x):3*(y*w+x)+3] = bytes(min(255, round(k*light)) for k in color)
    Path(path).write_bytes(b'P6 %d %d 255\n' % (w, h)+image)
    print('; '.join(' '.join(list(models)[i:i+across]) for i in range(0, len(models), across)))


write()
if len(sys.argv) > 1: sheet(sys.argv[1])
