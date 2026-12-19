"""Reduce the source triangles once before fitting and animating."""

from math import radians
import sys
import zipfile
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fit

stage = Path(__file__).resolve().parents[2] / '.artifacts/showcase'
stage.mkdir(parents=True, exist_ok=True)
source = Path(sys.argv[sys.argv.index('--') + 1]).expanduser().resolve()
models = {
    'Adventurer': ('Voxel_Adventurer', 360000),
    'AdventurerFemale': ('Voxel_Female_Adventurer', 360000),
    'Hydra': ('volcanic_hydra', 110000),
    'Rimeclaw': ('rimeclaw_bear', 80000),
}

for name in sys.argv[sys.argv.index('--') + 2 :] or models:
    prefix, budget = models[name]
    (archive,) = source.glob(f'Meshy_AI_{prefix}_*fbx.zip')
    with zipfile.ZipFile(archive) as z:
        (fbx,) = [f for f in z.namelist() if f.endswith('.fbx')]
        path = Path(z.extract(fbx, stage))
        (stage / f'T_{name}.png').write_bytes(z.read(fbx[:-4] + '.png'))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(path))
    (body,) = bpy.context.scene.objects
    mesh = body.data
    mesh.transform(Matrix.Scale(100 / body.dimensions.z, 4) @ body.matrix_world)
    body.matrix_world = Matrix.Identity(4)
    mesh.materials.clear()
    fit.simplify(body, budget, name)
    if name.startswith('Adventurer'):
        # Source split normals no longer follow the voxel planes after edge collapse.
        if body.data.has_custom_normals:
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
        body.data.set_sharp_from_angle(angle=radians(38))
        normals = body.modifiers.new('Voxel planes', 'WEIGHTED_NORMAL')
        normals.keep_sharp = True
        normals.weight = 65
        bpy.ops.object.modifier_apply(modifier=normals.name)
    print(name, len(body.data.polygons), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(stage / f'{name}.blend'))
