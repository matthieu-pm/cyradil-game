"""Fit the approved Meshy elf GLBs to Cyradil's gear and gameplay rig."""

import sys
from pathlib import Path
from runpy import run_path

import bmesh
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
helpers = run_path(str(here.parent / 'Heir/fit_outfit.py'))
smooth, blend = helpers['smooth'], helpers['blend']
source = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
female = '--female' in sys.argv
name = 'ElfFemale' if female else 'ElfMale'
elbow = 36
knee = 56 if female else 52


def prepare(bm):
    uv = bm.loops.layers.uv.active
    if female:
        # The high collar is fused to the tunic. Extend the neck under alternate armor.
        chin = min(bm.faces, key=lambda f: (f.calc_center_median() - Vector((0, -16, 156))).length_squared)
        tone = sum((loop[uv].uv for loop in chin.loops), Vector((0, 0))) / len(chin.loops)
        neck = bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=True,
            segments=12,
            radius1=4.2,
            radius2=4.3,
            depth=19,
            matrix=Matrix.Translation((0, -7, 150)),
        )['verts']
        for v in neck:
            for f in v.link_faces:
                for loop in f.loops:
                    loop[uv].uv = tone
    else:
        # Meshy joined an ear to a hand and the two shins to each other.
        bridges = [e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) > 21]
        ends = {v for e in bridges for v in e.verts}
        bmesh.ops.delete(bm, geom=bridges, context='EDGES')
        rim = [e for e in bm.edges if e.is_boundary and all(v in ends for v in e.verts)]
        swatches = {v: next(iter(v.link_loops))[uv].uv.copy() for v in ends if v.is_valid and v.link_faces}
        for face in bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces']:
            for loop in face.loops:
                loop[uv].uv = swatches[loop.vert]


def label(part):
    lo = min(v.co.z for v in part)
    hi = max(v.co.z for v in part)
    width = max(abs(v.co.x) for v in part)
    if hi > 158 or lo > 151:
        return 'Neck' if width < 5 and lo < 150 else 'Head'
    if width > 31:
        return 'Arm'
    if lo < knee:
        return 'Leg'
    return 'Coat'


def fit(v, group):
    x, _, z = v.co
    s = str(int(x > 0))
    sign = 1 if x > 0 else -1
    reach = abs(x)
    depth = 8 if female else 3
    if group == 'Leg':
        inset = (1 if female else 2.6) * (1 - smooth(43, 82, z))
        v.co.x -= sign * inset * smooth(0, 6, reach)
        v.co.y += (7 if female else 0) + 2 * smooth(40, 75, z)
        if z < 28:
            return blend('Foot' + s, 'Shin' + s, smooth(5, 16, z))
        return blend('Shin' + s, 'Thigh' + s, smooth(44, 62, z))
    v.co.y += depth * (1 - 0.55 * smooth(145, 165, z))
    if group == 'Neck':
        if not female:
            v.co.z -= 8 * (1 - smooth(147, 155, z))
        return {'Head': 1}
    if group == 'Head':
        return blend('Torso', 'Head', smooth(116, 153, z))
    if group == 'Arm' or (z > 123 and reach > 10):
        sleeve = smooth(10, 20, reach) * smooth(123, 130, z)
        length = 17 + (reach - 16) * 25 / (elbow - 16) if reach < elbow else 42 + (reach - elbow) * 23 / 26
        v.co.x += sign * sleeve * (length - reach)
        v.co.y -= sleeve * (1 - smooth(43, 57, reach))
        v.co.z += sleeve * (2 if female else 3)
        if sleeve < 1:
            return blend('Torso', 'Arm' + s, sleeve)
        return blend('Arm' + s, 'Forearm' + s, smooth(elbow - 4, elbow + 4, reach))
    if z < 102:
        return blend('Panel' + s, 'Hips', smooth(76, 102, z))
    return {'Torso': 1}


helpers['build'](name, here, source, elbow, label, fit, '--neutral' in sys.argv, knee, prepare)
