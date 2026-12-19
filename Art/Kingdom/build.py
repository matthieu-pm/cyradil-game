import sys
from pathlib import Path
import bpy
import struct
from mathutils import Vector, Matrix, Euler
from random import seed

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
from export import save

folder = here.parents[1] / 'Content/Voxels/Kingdom'
clips = [('Idle', 97), ('Run', 21), ('Attack', 37), ('Hit', 25), ('Death', 53)]


def export(scene):
    assert scene.frame_end == sum(n for _, n in clips)
    tracks = []
    for group in scene.collection.children:
        for obj in group.all_objects:
            save(obj, folder)
        for actor in group.children:
            parts = sorted(actor.objects, key=lambda obj: obj.name)
            counts = [n for _, n in clips]
            with (folder / (actor.name + '.txt')).open('w') as stream:
                print(scene.render.fps, *counts, file=stream)
                for obj in parts:
                    print(obj.name, file=stream)
            tracks.append((actor, parts, sum(counts), bytearray()))
    for frame in range(1, scene.frame_end + 1):
        scene.frame_set(frame)
        for actor, parts, total, data in tracks:
            if frame <= total:
                for obj in parts:
                    p, q, s = obj.matrix_world.decompose()
                    p -= Vector(actor['origin'])
                    data.extend(struct.pack('<10f', p.y, p.x, p.z, -q.y, -q.x, -q.z, q.w, s.y, s.x, s.z))
    for actor, _, _, data in tracks:
        (folder / (actor.name + '.poses')).write_bytes(data)
    scene.frame_set(1)


def build():
    import kit, keep, village_props as village, armory

    from blocks import mesh, scene

    scene.name = 'Kingdom'
    scene.render.fps = 30
    frame = 1
    for clip, count in clips:
        scene.timeline_markers.new(clip, frame=frame)
        frame += count
    scene.frame_end = frame - 1
    makers = [
        keep.architecture,
        keep.structures,
        keep.gate,
        village.light,
        village.furniture,
        village.storage,
        village.market,
        village.plants,
        village.food,
        village.terrain,
        armory.weapons,
        armory.armor,
        armory.traps,
        armory.decor,
        None,
    ]
    row = 0
    for (title, items), make in zip(kit.catalog().items(), makers, strict=True):
        group = bpy.data.collections.new(title)
        scene.collection.children.link(group)
        for i, name in enumerate(items):
            seed(name)
            origin = Vector(((i % 12 - 5.5) * 375, (row + i // 12) * 425, 0))
            if make:
                make(name)
                obj = mesh(name, origin)
                obj.data.transform(Matrix.Translation((0, 0, -min(v.co.z for v in obj.data.vertices))))
                group.objects.link(obj)
                scene.collection.objects.unlink(obj)
            else:
                import cast

                cast.build(group, name, origin, clips)
        row += (len(items) + 11) // 12
        print(title, len(items), flush=True)
    scene.frame_set(1)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.clip_end = 40000
            space.region_3d.view_distance = 1150
            space.region_3d.view_location = (0, (row - 1) * 425, 96)
            space.region_3d.view_rotation = Euler((1.22, 0, 0.24)).to_quaternion()
            space.shading.color_type = 'VERTEX'
            space.overlay.show_overlays = False
    return scene


scene = bpy.context.scene
if scene.name != 'Kingdom':
    scene = build()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(here / 'Kingdom.blend'), compress=True)
export(scene)
if '--preview' in sys.argv:
    import studio

    studio.render(scene)
