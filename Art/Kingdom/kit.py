from math import sin, cos, tau, radians
from functools import cache
from random import choice, uniform
from pathlib import Path
from contextlib import contextmanager
import struct
import runpy
from mathutils import Vector, Euler
from blocks import (
    verts,
    faces,
    colors,
    box as block,
    iron,
    rgba,
    crest,
    oak,
    slate,
    stone,
    gold,
    brass,
    teal,
    jade,
)

here = Path(__file__).resolve().parent
folder = here.parents[1] / 'Content/Voxels/Kingdom'
forms = runpy.run_path(
    str(here.parent / 'forms.py'), dict(verts=verts, faces=faces, colors=colors, rgba=rgba, Vector=Vector)
)


@cache
def shade(c, gain):
    return bytes(min(255, round(v * gain)) for v in bytes.fromhex(c)).hex()


def facets(a, b, c):
    glint = (1.18, 1.03, 0.86, 1.08) if c in metals else (1.03, 0.96, 1.0, 0.92)
    for i in range(len(a)):
        forms['poly']((a[i - 1], a[i], b[i], b[i - 1]), shade(c, glint[i % 4]))


forms['loft'].__globals__['bridge'] = facets
rod, loft = forms['rod'], forms['loft']
sides = (-1, 1)
bone, cream, white = 'e4cc98', 'ffe4b2', 'fff5cf'
wood, bark, honey = '925637', '462e2a', 'cb8447'
coal, steel, silver = '222131', '52617b', 'a8bec7'
lake, blue, ice = '31416b', '516894', '73deea'
red, rose, glow = 'ce5241', 'fc9382', 'ffbd4e'
pine, leaf, lime = '20473b', '507336', '92a33e'
purple, lilac = '724877', 'efa2fa'
ashlar = ['b4ae98', 'a89d89', '968d7b', 'c3b295']
tiles = ['3f535f', '485c6a', '445664', '516576', '4a6171']
grasses = ['618032', '92a33e', '507336', '779440']
thatch = ['dda852', 'c8873c', 'ecb857', 'b97743']


metals = {brass, gold, steel, iron, silver}
rocks = set(stone + slate + ashlar + tiles)
timber = set(oak + [honey, bark, wood])


def box(x, y, z, w, d, h, c):
    # Cut a narrow arris into load-bearing blocks. Keep the footprint at full width.
    if min(w, d, h) < 5 or max(w, d, h) < 14 or c not in rocks | metals | timber:
        block(x, y, z, w, d, h, c)
        return
    cut = min(1.65 if c in rocks else 1.05, min(w, d, h) * 0.15)
    start = len(verts)

    def ring(inset, height):
        return [
            (x + sx * (w / 2 - inset), y + sy * (d / 2 - inset), z + height)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]

    def quad(face, tint):
        faces.append(tuple(start + index for index in face))
        colors.extend(rgba(tint) * 4)

    verts.extend(ring(cut, -h / 2) + ring(0, -h / 2 + cut) + ring(0, h / 2 - cut) + ring(cut, h / 2))
    quad((3, 2, 1, 0), shade(c, 0.77))
    quad((12, 13, 14, 15), shade(c, 1.05))
    for j, gain in enumerate((0.76, 1, 1.32 if c in metals else 1.17)):
        for i in range(4):
            a, b = j * 4 + i, j * 4 + (i + 1) % 4
            quad((a, b, b + 4, a + 4), shade(c, gain))
    if c in timber and max(w, h) > 50 and d < 38:
        for i in (-1, 1):
            u, v = (0.22, 0.12) if w > h else (0.18, 0.21)
            block(
                x + w * u * i,
                y - d / 2,
                z - h * v * i,
                w * 0.29 if w > h else 1.5,
                0.8,
                1.5 if w > h else h * 0.24,
                shade(c, 1.17 if i > 0 else 0.8),
            )


def catalog():
    groups = {}
    for line in (folder / 'catalog.txt').read_text().splitlines():
        if line.startswith('['):
            items = groups[line[1:-1]] = []
        elif line:
            items.append(line)
    return groups


@contextmanager
def place(x=0, y=0, z=0, rx=0, ry=0, rz=0, scale=1):
    start = len(verts)
    mat = Euler(tuple(map(radians, (rx, ry, rz)))).to_matrix()
    offset = Vector((x, y, z))
    yield
    verts[start:] = [mat @ (Vector(p) * scale) + offset for p in verts[start:]]


def beam(a, b, w, c, d=None):
    a, b = Vector(a), Vector(b)
    center = (a + b) / 2
    rotation = (b - a).to_track_quat('Z', 'Y')
    block(0, 0, 0, w, d or w, (a - b).length, c)
    verts[-8:] = [rotation @ Vector(p) + center for p in verts[-8:]]


def disc(x, y, z, r, h, c, n=12):
    rod((x, y, z - h / 2), (x, y, z + h / 2), r, r, c, n)


def ball(x, y, z, w, d, h, c, n=8):
    loft(
        [(z + h * sin(t), w * cos(t), d * cos(t), x, y) for t in (-1.36, -0.65, 0.12, 0.87, 1.37)],
        [shade(c, 0.74), shade(c, 0.92), c, shade(c, 1.12)],
        n,
    )


def circle(n, r):
    for i in range(n):
        a = i * tau / n
        yield r * sin(a), -r * cos(a), i * 360 / n


def hoop(x, y, z, r, w, h, c, n=16):
    def rim(radius, height):
        return [(x + u, y + v, z + height) for u, v, _ in circle(n, radius)]

    outer, inner = r + w / 2, max(0.1, r - w / 2)
    a, b, d, e = rim(outer, -h / 2), rim(outer, h / 2), rim(inner, h / 2), rim(inner, -h / 2)
    facets(a, b, c)
    facets(b, d, shade(c, 1.16))
    facets(d, e, shade(c, 0.8))
    facets(e, a, shade(c, 0.7))


def gem(x, y, z, r, c=ice):
    loft(
        [(z - r * 1.35, 0.2, 0.2, x, y), (z, r, r * 0.75, x, y), (z + r * 1.35, 0.2, 0.2, x, y)],
        [jade if c == ice else brass, c],
        4,
    )


def boards(x, y, z, w, d, h, n, palette=oak):
    box(x, y, z, w - 1, d - 1, h * 0.7, bark)
    for i in range(n):
        u = x - w / 2 + w * (i + 0.5) / n
        c = choice(palette)
        box(u, y, z, w / n - 0.7, d, h, c)
        if palette == oak and d > 35:
            block(
                u + w / n * 0.19, y + d * (i % 3 - 1) * 0.17, z + h / 2, 1.45, d * 0.31, 0.75, shade(c, 0.81)
            )
            for s in sides:
                block(u, y + s * d * 0.38, z + h / 2, 2.4, 2.4, 1, iron)


def trim(x, y, z, w, d, h, c):
    for s in sides:
        box(x + s * (w - h) / 2, y, z, h, d, h, c)
        box(x, y + s * (d - h) / 2, z, w - 2 * h, h, h, c)


def base(r, h=20):
    for z, w, f, c in [(0.15, 1, 0.3, slate[1]), (0.55, 0.88, 0.5, stone[1]), (0.9, 0.95, 0.2, ashlar[0])]:
        box(0, 0, z * h, 2 * r * w, 2 * r * w, f * h, c)


def fire(x=0, y=0, z=0, r=20):
    for i in range(7):
        a = i * tau / 7
        u, v = x + r * 0.55 * cos(a), y + r * 0.55 * sin(a)
        h = r * uniform(1, 2.1)
        loft(
            [
                (z, r * 0.28, r * 0.28, u, v),
                (z + h * 0.42, r * 0.45, r * 0.45, u, v),
                (z + h, 0.45, 0.45, u + r * 0.28, v),
            ],
            ['f26a26', glow if i % 2 else gold],
            5,
        )
    for s in sides:
        loft(
            [
                (z + 0.1 * r, 0.23 * r, 0.24 * r, x + s * 0.32 * r, y - 0.58 * r),
                (z + 0.47 * r, 0.39 * r, 0.3 * r, x + s * 0.32 * r, y - 0.8 * r),
                (z + r * (0.99 + 0.25 * s), 0.2, 0.2, x + s * 0.5 * r, y - 0.85 * r),
            ],
            [glow, cream],
            5,
        )
    gem(x, y - r * 0.88, z + r * 0.63, r * 0.47, white)
    for i in range(4):
        box(x + uniform(-r, r), y, z + r * uniform(2, 2.5), 2, 2, 4, glow)


def banner(c=teal, kind=''):
    box(0, 0, 119, 89, 7, 7, bark)
    for s in sides:
        box(s * 46, 0, 119, 7, 10, 10, gold)
        box(s * 23, 0, 114, 10, 9, 16, brass)
    for i in range(-4, 5):
        bottom = abs(i) * 5 if kind != 'lion' else (4 - abs(i)) * 5
        box(
            i * 7,
            0,
            55 + bottom / 2,
            7,
            4,
            110 - bottom,
            shade(c, (0.89, 1, 1.11)[i % 3]) if abs(i) < 4 else brass,
        )
        box(i * 7, -2, bottom + 11, 7, 2, 2, brass)
        box(i * 7, -2, 104, 7, 2, 3, gold)
        if abs(i) == 3:
            for j in range(4):
                gem(i * 7, -3, 36 + j * 19, 2.4, gold)
        box(i * 7, -2, bottom + 4, 7, 2, 5, gold)
    if kind:
        pattern = {
            'lion': [
                '  ####  ',
                ' ###### ',
                '## ### #',
                '##  ##  ',
                ' ###### ',
                '  ####  ',
                '   ##   ',
                '  #  #  ',
            ],
            'crown': ['   ##   ', '#  ##  #', '## ## ##', ' ###### ', ' ###### ', '        ', ' ###### '],
        }[kind]
        for j, row in enumerate(pattern):
            for i, ch in enumerate(row):
                if ch == '#':
                    box((i - 3.5) * 5, -3, 83 - j * 5, 5, 3, 5, gold)
    else:
        crest(0, -3, 65, 5)
    gem(0, -1, 125, 5)


def borrow(name, tint='ffffff', mirror=False):
    data = (folder.parent / (name + '.vxm')).read_bytes()
    dye = rgba(tint)
    for tri in struct.iter_unpack('<9f4B', data[4:]):
        start = len(verts)
        for i in (0, 3, 6):
            verts.append((tri[i + 1] * (-1 if mirror else 1), tri[i], tri[i + 2]))
        face = (start, start + 1, start + 2)
        faces.append(face[::-1] if mirror else face)
        colors.extend([v * k / 255 for v, k in zip(tri[9:], dye)] * 3)
