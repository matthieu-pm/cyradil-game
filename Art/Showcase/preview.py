"""Render the four lineups, --portraits or a 30 fps --animation."""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
root = here.parents[1]
output = root / '.artifacts/travelers'
output.mkdir(exist_ok=True, parents=True)
sample = '--sample' in sys.argv
portraits = '--portraits' in sys.argv
folder = root / '.artifacts/showcase/samples' if sample else here / 'Travelers'
rows = [r.split() for r in (root / 'Content/Voxels/Showcase/Travelers.txt').read_text().splitlines()]


def render(page):
    base = 'AdventurerFemale' if page >= 2 else 'Adventurer'
    bpy.ops.wm.open_mainfile(filepath=str(folder / f'{base}{1 + page % 2}.blend'))
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 2 if sample else 4
    scene.cycles.max_bounces = 1
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x = 2000 if portraits else 1500
    scene.render.resolution_y = 500 if portraits else 680
    scene.world = bpy.data.worlds.new('Paper')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value = (0.85, 0.82, 0.79, 1)
    scene.world.node_tree.nodes.get('Background').inputs[1].default_value = 0.88
    bpy.ops.object.light_add(type='SUN')
    sun = bpy.context.object
    sun.data.energy = 1.65
    sun.rotation_euler = (math.radians(38), math.radians(-24), 0)
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 336 if portraits else 467
    camera.data.clip_end = 7000
    height = 149 if portraits else 94
    camera.location = (0, -1400, height + 75)
    camera.rotation_euler = (Vector((0, 0, height)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = camera
    source = bpy.data.objects['Armature']
    for mesh in source.children:
        mesh.hide_render = True
    rigs = []
    start = page % 2 * 5
    for i, row in enumerate(rows[start : start + 5]):
        rig = source.copy()
        scene.collection.objects.link(rig)
        rig.hide_render = True
        rig.location.x = (i - 2) * (67 if portraits else 92)
        rigs.append(rig)
        body = bpy.data.objects[row[1 + page // 2]]
        body.parent = rig
        body.modifiers['Skin'].object = rig
        body.hide_render = False
        body.hide_set(False)
    for frame in range(100) if '--animation' in sys.argv else [30]:
        scene.frame_set(1 + frame if frame < 60 else 77 + frame - 60)
        for rig in rigs:
            rig.rotation_euler.z = math.radians(
                (14 if page >= 2 else 1) if portraits else -18 * math.cos(math.pi * frame / 99)
            )
        scene.render.filepath = str(
            output / (f'Portrait{page}.png' if portraits else f'{page}_{frame:03}.png')
        )
        bpy.ops.render.render(write_still=True)


for page in range(4):
    render(page)
