import math
import struct
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

from blocks import scene, box, mesh, verts, faces, colors, rgba
from export import export

exec(Path(__file__).with_name('forms.py').read_text())

clips = {'idle': 60, 'walk': 30, 'attack': 36, 'hit': 18, 'death': 45}
scene.render.fps = 30
scene.frame_end = sum(clips.values()) + len(clips)
start = 1
for clip, frames in clips.items():
    scene.timeline_markers.new(clip.title(), frame=start)
    start += frames + 1


def build(here, folder, name, column):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    stage = bpy.data.objects.new(name, None)
    collection.objects.link(stage)
    parts, pivots, rest, points = {}, {}, {}, {}

    def part(label, pivot, parent=None):
        assert label not in parts
        pivot = Vector(pivot)
        pivots[label] = pivot
        rest[label] = pivot - pivots[parent] if parent else pivot
        if verts:
            verts[:] = [Vector(v) - pivot for v in verts]
            obj = mesh(f'{name}_{len(points):02}')
            scene.collection.objects.unlink(obj)
            points[obj] = np.array([v.co[:] for v in obj.data.vertices])
        else:
            obj = bpy.data.objects.new(f'{name}_{label}', None)
        collection.objects.link(obj)
        obj['joint'] = label
        obj.parent = parts[parent] if parent else stage
        parts[label] = obj
        return obj

    source = here / (name.lower() + '.py')
    env = dict(globals(), part=part)
    exec(compile(source.read_text(), str(source), 'exec'), env)
    assert not verts and 'Root' in parts
    output = folder / name
    export(collection, output)
    (output / "collision.txt").unlink()
    data = bytearray(struct.pack('<4s6I', b'GOB1', len(points), *clips.values()))
    motions = []
    frame = 1
    for clip, frames in clips.items():
        samples = bytearray()
        for i in range(frames + 1):
            pose = env['pose'](clip, i / frames)
            assert pose.keys() <= parts.keys(), pose.keys() - parts.keys()
            for label, obj in parts.items():
                values = pose.get(label, (0, 0, 0))
                obj.rotation_euler = tuple(map(math.radians, values[:3]))
                obj.location = rest[label] + Vector(values[3:] or (0, 0, 0))
            bpy.context.view_layer.update()
            # Ground the lowest contact through the stride and the fall.
            bottom = min((cloud @ np.array(obj.matrix_world[2][:3])).min() + obj.matrix_world[2][3]
                         for obj, cloud in points.items())
            parts['Root'].location.z -= bottom
            bpy.context.view_layer.update()
            for obj in parts.values():
                obj.keyframe_insert('location', frame=frame)
                obj.keyframe_insert('rotation_euler', frame=frame)
            for obj in points:
                x, y, z = obj.matrix_world.translation
                w, a, b, c = obj.matrix_world.to_quaternion()
                # Swapping X/Y reverses handedness, so negate the rotation axis.
                data.extend(struct.pack('<7f', y, x, z, -b, -a, -c, w))
                samples.extend(struct.pack('<12f', *(v for row in obj.matrix_world.row[:3] for v in row)))
            frame += 1
        motions.append(samples)
    (output / 'motion.bin').write_bytes(data)
    stage.location.x = column * 185
    stage.rotation_euler.z = math.radians(-14)
    print(name, len(points), 'meshes', len(data), 'animation bytes')
    return list(points), motions


def lineup(here, names, center, width=925, studio=False):
    folder = here.parents[1] / 'Content/Voxels' / here.name
    models = {name: build(here, folder, name, i-2) for i, name in enumerate(names)}
    if studio:
        studio = bpy.data.collections.new('Studio')
        box(0, 0, -6, 10000, 10000, 11.6, 'd5c9b3')
        ground = mesh('Studio')
        studio.objects.link(ground)
        export(studio, folder)
        (folder / 'collision.txt').unlink()
        bpy.data.objects.remove(ground, do_unlink=True)
        bpy.data.collections.remove(studio)
    scene.frame_set(1)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 6
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.color = (.48, .54, .67)
    scene.view_settings.look = 'AgX - High Contrast'
    bpy.ops.mesh.primitive_plane_add(size=20000, location=(0, 0, -.2))
    floor = bpy.context.object
    floor.name = 'Paper'
    paper = bpy.data.materials.new('Warm grey')
    paper.diffuse_color = (.69, .66, .58, 1)
    floor.data.materials.append(paper)
    for pos, energy, color in [((-320, -460, 580), 5, (1, .87, .7)),
                               ((380, -320, 220), 2, (.7, .86, 1)),
                               ((70, 260, 440), 4, (1, .95, .8))]:
        bpy.ops.object.light_add(type='SUN', location=pos)
        lamp = bpy.context.object
        lamp.data.energy = energy
        lamp.data.angle = .4
        lamp.data.color = color
        lamp.rotation_euler = (-Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(location=(0, -1100, 330))
    camera = scene.camera = bpy.context.object
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = width
    camera.data.clip_end = 20000
    camera.rotation_euler = (Vector((0, 0, center)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.resolution_x = 2000
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.filepath = '//frames/'
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.region_3d.view_perspective = 'CAMERA'
            view.overlay.show_overlays = False
            view.shading.color_type = 'VERTEX'
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(here / (here.name + '.blend')), compress=True)
    return models
