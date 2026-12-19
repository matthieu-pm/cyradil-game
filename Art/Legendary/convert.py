"""Converts the MagicaVoxel sword exports in this folder into game meshes.

Run from the repository root: python3 Art/Legendary/convert.py
Writes Content/Voxels/Weapon<id>.vxm for each sword, plus Weapon<id>Glow.vxm with the faces that
glow. The exports' emissive maps are empty, so glowing faces are the bright, saturated ones near the
sword's accent hue.
"""
import colorsys
import math
import struct
import sys
import zlib
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'Content/Voxels'
FIRST_ID = 5
# Centimetres per voxel: the longest sword (244 voxels) comes out at about 117 cm.
VOXEL = .48
# Matches the longsword, whose blade is centred 5 cm behind the grip pivot.
DEPTH = -5
# Every model points its blade along +long. The grip is the middle of the handle on that axis, in
# source voxels, read off the front view; the game holds the sword there. Keep the accents in step
# with Training::Weapon.
SWORDS = {
    'Voidblade': (-82, 0x38f29a),
    'FateOfTheWanderer': (-90, 0x4cc8ff),
    'TearOfTheDivineDragon': (-70, 0x3fe0ff),
    'RevengeOfThePhoenix': (-84, 0xff4a2a),
    'SwordOfForgottenDreams': (-80, 0x46f0d8),
    'TwilightBlade': (-58, 0xff2e3c),
    'AuroraRadiance': (-90, 0xa77bff),
}
# Largest hue difference from the accent, as a fraction of the colour wheel, for a glowing face.
HUE = .06


def load_png(path):
    """Returns (width, height, rows of RGBA tuples) for an 8-bit RGBA, non-interlaced PNG."""
    data = path.read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', path
    chunks, at = [], 8
    while at < len(data):
        size, kind = struct.unpack('>I4s', data[at:at+8])
        chunks.append((kind, data[at+8:at+8+size]))
        at += size+12
    width, height, depth, kind, _, _, interlace = struct.unpack('>IIBBBBB', chunks[0][1])
    assert depth == 8 and kind == 6 and not interlace, path
    raw = zlib.decompress(b''.join(body for name, body in chunks if name == b'IDAT'))
    stride, rows, previous = width*4, [], bytearray(width*4)
    for y in range(height):
        start = y*(stride+1)
        mode, line = raw[start], bytearray(raw[start+1:start+1+stride])
        for i in range(stride):
            left = line[i-4] if i >= 4 else 0
            up = previous[i]
            corner = previous[i-4] if i >= 4 else 0
            if mode == 1:
                line[i] = (line[i]+left) & 255
            elif mode == 2:
                line[i] = (line[i]+up) & 255
            elif mode == 3:
                line[i] = (line[i]+(left+up)//2) & 255
            elif mode == 4:
                p = left+up-corner
                pa, pb, pc = abs(p-left), abs(p-up), abs(p-corner)
                line[i] = (line[i]+(left if pa <= pb and pa <= pc else up if pb <= pc else corner)) & 255
        rows.append([tuple(line[x*4:x*4+4]) for x in range(width)])
        previous = line
    return width, height, rows


def load_quads(path):
    """Returns [(corners, uvs, normal)] for every quad of a MagicaVoxel COLLADA export."""
    ns = {'c': 'http://www.collada.org/2005/11/COLLADASchema'}
    mesh = ElementTree.parse(path).getroot().find('.//c:mesh', ns)
    arrays = {}
    for source in mesh.iterfind('c:source', ns):
        values = list(map(float, source.find('c:float_array', ns).text.split()))
        stride = int(source.find('.//c:accessor', ns).get('stride'))
        arrays['#'+source.get('id')] = [tuple(values[i:i+stride]) for i in range(0, len(values), stride)]
    vertices = mesh.find('c:vertices', ns)
    arrays['#'+vertices.get('id')] = arrays[vertices.find('c:input', ns).get('source')]
    polys = mesh.find('c:polylist', ns)
    inputs = {i.get('semantic'): (int(i.get('offset')), arrays[i.get('source')])
              for i in polys.iterfind('c:input', ns)}
    width = 1+max(offset for offset, _ in inputs.values())
    counts = list(map(int, polys.find('c:vcount', ns).text.split()))
    indices = list(map(int, polys.find('c:p', ns).text.split()))
    assert set(counts) == {4}, path
    quads = []
    for q in range(len(counts)):
        corner = [indices[(q*4+k)*width:(q*4+k+1)*width] for k in range(4)]
        pick = lambda name: [inputs[name][1][c[inputs[name][0]]] for c in corner]
        quads.append((pick('VERTEX'), pick('TEXCOORD'), pick('NORMAL')[0]))
    return quads


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def glows(rgb, accent):
    hue, saturation, value = colorsys.rgb_to_hsv(*(c/255 for c in rgb))
    target = colorsys.rgb_to_hsv(*(c/255 for c in accent.to_bytes(3, 'big')))[0]
    return min(abs(hue-target), 1-abs(hue-target)) < HUE and saturation > .45 and value > .6


def cells(quads, diffuse, accent):
    """Splits every quad into unit faces: [(quad index, i, j, rgb, glowing)]."""
    w, h, colors = diffuse
    result = []
    for index, (corners, uvs, _) in enumerate(quads):
        cols, rows = round(math.dist(corners[1], corners[0])), round(math.dist(corners[3], corners[0]))
        du, dv = sub(uvs[1], uvs[0]), sub(uvs[3], uvs[0])
        for i in range(cols):
            for j in range(rows):
                s, t = (i+.5)/cols, (j+.5)/rows
                u = uvs[0][0]+du[0]*s+dv[0]*t
                v = uvs[0][1]+du[1]*s+dv[1]*t
                x, y = min(int(u*w), w-1), min(int((1-v)*h), h-1)
                rgb = colors[y][x][:3]
                result.append((index, i, j, rgb, glows(rgb, accent)))
    return result


def frame(quads, grip):
    """Picks the thin, wide and long source axes, the handle's centre across the blade and the mirror sign."""
    points = [p for corners, _, _ in quads for p in corners]
    extent = [max(p[a] for p in points)-min(p[a] for p in points) for a in range(3)]
    thin, wide, long = sorted(range(3), key=lambda a: extent[a])
    near = [p[wide] for corners, _, _ in quads if min(p[long] for p in corners) <= grip <= max(p[long] for p in corners)
            for p in corners]
    lateral = (min(near)+max(near))/2
    thickness = (min(p[thin] for p in points)+max(p[thin] for p in points))/2
    # An odd axis permutation would mirror the art, so flip the wide axis to compensate.
    odd = (thin, wide, long) in ((1, 0, 2), (0, 2, 1), (2, 1, 0))
    return thin, wide, long, lateral, thickness, -1 if odd else 1


def convert(name):
    folder = HERE / name
    quads = load_quads(folder / 'model.dae')
    centre, accent = SWORDS[name]
    faces = cells(quads, load_png(folder / 'diffuse.png'), accent)
    thin, wide, long, lateral, thickness, mirror = frame(quads, centre)

    def place(p):
        return ((p[thin]-thickness)*VOXEL+DEPTH, (p[wide]-lateral)*VOXEL*mirror, (p[long]-centre)*VOXEL)

    linear = lambda c: round(255*((c/255)/12.92 if c <= 10 else ((c/255+.055)/1.055)**2.4))
    grids = defaultdict(dict)
    for index, i, j, rgb, glowing in faces:
        grids[index][i, j] = (tuple(map(linear, rgb)), glowing)
    meshes = {False: bytearray(b'VXM2'), True: bytearray(b'VXM2')}
    for index, (corners, _, normal) in enumerate(quads):
        cols, rows = round(math.dist(corners[1], corners[0])), round(math.dist(corners[3], corners[0]))
        across, down = sub(corners[1], corners[0]), sub(corners[3], corners[0])
        point = lambda s, t: place(tuple(c+a*s/cols+d*t/rows for c, a, d in zip(corners[0], across, down)))
        outward = sub(place(normal), place((0, 0, 0)))
        grid, done = grids[index], set()
        for j in range(rows):
            for i in range(cols):
                if (i, j) in done:
                    continue
                key = grid[i, j]
                right = i
                while right+1 < cols and (right+1, j) not in done and grid[right+1, j] == key:
                    right += 1
                bottom = j
                while bottom+1 < rows and all((k, bottom+1) not in done and grid[k, bottom+1] == key
                                             for k in range(i, right+1)):
                    bottom += 1
                done.update((k, l) for k in range(i, right+1) for l in range(j, bottom+1))
                a, b = point(i, j), point(right+1, j)
                c, d = point(right+1, bottom+1), point(i, bottom+1)
                for tri in ((a, b, c), (a, c, d)):
                    p, q, r = tri
                    # The game derives normals as (r-p) x (q-p).
                    e, f = sub(r, p), sub(q, p)
                    cross = (e[1]*f[2]-e[2]*f[1], e[2]*f[0]-e[0]*f[2], e[0]*f[1]-e[1]*f[0])
                    if sum(x*y for x, y in zip(cross, outward)) < 0:
                        tri = (p, r, q)
                    color, glowing = key
                    meshes[glowing] += struct.pack('<9f4B', *(x for v in tri for x in v), *color, 255)
    return meshes


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for offset, name in enumerate(SWORDS):
        meshes = convert(name)
        stem = f'Weapon{FIRST_ID+offset}'
        (OUT / f'{stem}.vxm').write_bytes(meshes[False])
        (OUT / f'{stem}Glow.vxm').write_bytes(meshes[True])
        print(f'{stem} {name}: {(len(meshes[False])-4)//40} faces, {(len(meshes[True])-4)//40} glowing')


if __name__ == '__main__':
    sys.exit(main())
