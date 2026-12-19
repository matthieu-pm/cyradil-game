from pathlib import Path
from mathutils import Vector, Matrix
import bpy


def render(scene):
    # Work in memory after saving so the catalog layout never changes the source scene.
    entries = []
    for group in scene.collection.children:
        entries.extend([[obj] for obj in group.objects])
        entries.extend([list(actor.objects) for actor in group.children])
    path = Path(__file__).parents[2] / 'Content/Voxels/Kingdom/catalog.txt'
    order = [name for name in path.read_text().splitlines() if name and not name.startswith('[')]
    entries.sort(key=lambda parts: order.index(parts[0].name.split('.')[0]))
    assert len(entries) == len(order)
    camera = bpy.data.objects.new('Atlas', bpy.data.cameras.new('Atlas'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.location = (0, 0, 5000)
    camera.data.type = 'ORTHO'
    camera.data.clip_end = 10000
    cols = 15
    rows = (len(entries) + cols - 1) // cols
    camera.data.ortho_scale = rows * 300
    for i, parts in enumerate(entries):
        name = parts[0].name
        angle = Vector((0.56, -1, 0.58))
        if name.startswith(('Char', 'Npc', 'Armor', 'Helm', 'Banner')):
            angle = Vector((-0.62, -1, 0.23))
        rotation = angle.to_track_quat('Z', 'Y').inverted().to_matrix().to_4x4()
        transforms = [rotation @ obj.matrix_world for obj in parts]
        bounds = list(zip(*(m @ v.co for m, obj in zip(transforms, parts) for v in obj.data.vertices)))
        center = Vector([(max(axis) + min(axis)) / 2 for axis in bounds])
        scale = 260 / max(max(axis) - min(axis) for axis in bounds[:2])
        pos = Vector(((i % cols - (cols - 1) / 2) * 300, ((rows - 1) / 2 - i // cols) * 300, 0))
        for obj, m in zip(parts, transforms):
            obj.animation_data_clear()
            obj.matrix_world = (
                Matrix.Translation(pos) @ Matrix.Scale(scale, 4) @ Matrix.Translation(-center) @ m
            )
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 10
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'Standard'
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.color = (0.52, 0.62, 0.83)
    for pos, power, tint in [
        ((-3, 5, 6), 3.2, (1, 0.86, 0.7)),
        ((4, 2, 3), 1.18, (0.74, 0.92, 1)),
        ((1, 5, -2), 3.25, (1, 0.92, 0.78)),
    ]:
        lamp = bpy.data.lights.new('Sun', 'SUN')
        lamp.energy = power
        lamp.angle = 0.38
        lamp.color = tint
        obj = bpy.data.objects.new('Sun', lamp)
        scene.collection.objects.link(obj)
        obj.rotation_euler = Vector(pos).to_track_quat('Z', 'Y').to_euler()
    size = 240
    scene.render.resolution_x = cols * size
    scene.render.resolution_y = rows * size
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(Path(__file__).parents[2] / '.artifacts/Kingdom.png')
    bpy.ops.render.render(write_still=True)
