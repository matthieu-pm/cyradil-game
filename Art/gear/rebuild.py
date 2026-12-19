"""Rebuild only the wearable VXM files, including the three starter sets."""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector

here = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here))
from blocks import (scene, mat, nodes, paint, bsdf, rgba, verts, faces, colors,
                    box, mesh, block, light, crest, pick, rand, oak, slate, stone,
                    dark, iron, gold, brass, teal, jade, wine, moss)
from export import save

GEAR_ONLY = ('head', 'cloak', 'torso', 'hands', 'feet')
exec(compile((here / 'hero.py').read_text(), str(here / 'hero.py'), 'exec'))
wearables = [obj for obj in scene.objects if obj.get('wearable') and not obj.get('preview')]
assert len(wearables) == 35 * 11 + 3, len(wearables)
for obj in wearables:
    save(obj, here.parent / 'Content/Voxels')
print(f'Exported {len(wearables)} wearable components')
