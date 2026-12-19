"""Writes the loot bag mesh to Content/Voxels/Bag.vxm in the same format as export.py.

Run with: python3 Art/bag.py
"""
from pathlib import Path
import struct

out = Path(__file__).resolve().parents[1] / 'Content/Voxels/Bag.vxm'
faces = []


def box(x, y, z, w, d, h, color):
    """Adds a box centred at x, y, z (Blender axes, centimetres) with one sRGB hex color."""
    rgb = tuple(round((v/255)**2.2*255) for v in bytes.fromhex(color))
    corners = [(x+i*w/2, y+j*d/2, z+k*h/2) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
    for a, b, c, e in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        for tri in ((a, b, c), (a, c, e)):
            faces.append(([corners[n] for n in tri], rgb))


leather, shade, patch, rope, gold = '8a5a32', '6b4325', 'a7744a', 'd9b56a', 'f2c14e'
box(0, 0, 13, 36, 32, 24, leather)
box(0, 0, 2, 30, 26, 4, shade)
box(0, 0, 29, 28, 24, 8, leather)
box(0, 0, 36, 16, 15, 6, rope)
box(0, 0, 42, 22, 19, 6, shade)
box(0, 0, 46.5, 12, 10, 3, leather)
box(9, -16.5, 15, 10, 1.5, 9, patch)
box(-12, -12, 15, 3, 3, 6, rope)
box(23, -6, 1, 7, 7, 2, gold)
box(20, 8, 1, 6, 6, 2, gold)
box(-20, -14, 1, 6, 6, 2, gold)

with out.open('wb') as stream:
    stream.write(b'VXM2')
    for points, rgb in faces:
        stream.write(struct.pack('<9f4B', *(c for x, y, z in points for c in (y, x, z)), *rgb, 255))
print(f'Wrote {len(faces)} triangles to {out}')
