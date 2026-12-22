"""Contact sheets of a building kit from the game's camera angle: looking north, 49 degrees down."""

from math import cos, radians, sin

import bpy
from mathutils import Vector

PITCH = radians(49)
ROWS = [
    ("House0 House1 House2 House3 House4 Shop0 Shop1 Shop2", 1), ("Inn Hall Court", 1),
    ("Landmark Tower WallTower Gate Wall Well", 1), ("Bridge Dock Stall0 Stall1 Lamp Fence", 1.5),
    ("Prop0 Prop1 Prop2 Prop3 Prop4 Prop5", 2.4), ("RoomHouse RoomShop RoomInn RoomHall RoomCourt", 1),
]


def linear(code):
    return tuple((v / 255) ** 2.2 for v in bytes.fromhex(code)) + (1.0,)


def pigment(name, glow=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    paint = nodes.new("ShaderNodeVertexColor")
    paint.layer_name = "Pigment"
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.85
    links.new(paint.outputs[0], shader.inputs["Base Color"])
    if glow:
        links.new(paint.outputs[0], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = 1.1
    return mat


def solid(name, parts, mats):
    verts, faces, colors, slots = [], [], [], []
    for points, sides, color, lit in parts:
        n = len(verts)
        verts += points
        for face in sides:
            faces.append(tuple(n + i for i in face))
            colors.extend(linear(color) * len(face))
            slots.append(int(lit))
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="CORNER").data.foreach_set("color", colors)
    for mat in mats:
        data.materials.append(mat)
    data.polygons.foreach_set("material_index", slots)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def render(models, ground, path, close=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = pigment("Pigment"), pigment("Lit", True)
    ink = bpy.data.materials.new("Ink")
    ink.diffuse_color = (0.03, 0.025, 0.035, 1)
    ink.use_nodes = True
    ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.018, 0.025, 1)
    found = {m.name: m for m in models}
    rows = [([found[n] for n in names.split() if n in found], scale) for names, scale in ROWS]
    rows = [row for row in rows if row[0]]
    if close:
        rows = [([m], 1000 / max(m.bounds[0], m.bounds[1] * 0.75 + m.bounds[2] * 0.66)) for ms, _ in rows for m in ms]
        rows = [([m for ms, _ in rows[i:i + 3] for m in ms], [s for _, s in rows[i:i + 3]]) for i in range(0, len(rows), 3)]
    gap = 60 if close else 190
    size = lambda m, s: (m.bounds[0] * s + gap, (m.bounds[1] * sin(PITCH) + (m.bounds[2] - low(m)) * cos(PITCH)) * s)
    low = lambda m: min(0, min(p[2] for part in m.parts for p in part[0])) if m.name in ("Bridge", "Dock") else 0
    scales = lambda ms, s: s if isinstance(s, list) else [s] * len(ms)
    width = max(sum(size(m, k)[0] for m, k in zip(ms, scales(ms, s))) for ms, s in rows)
    screen = 0.0
    for ms, s in rows:
        ks = scales(ms, s)
        tall = max(size(m, k)[1] for m, k in zip(ms, ks))
        slack = (width - sum(size(m, k)[0] for m, k in zip(ms, ks))) / (len(ms) + 1)
        x = slack
        base = screen - tall - 60
        for m, k in zip(ms, ks):
            wide = size(m, k)[0]
            obj = solid(m.name, m.parts, mats)
            obj.scale = (k,) * 3
            # The front edge of the footprint sits on the row's base line of the picture.
            front = (m.bounds[1] / 2 * sin(PITCH) - low(m) * cos(PITCH)) * k
            obj.location = x + wide / 2, (base + front) / sin(PITCH), 0 if m.name not in ("Bridge", "Dock") else 0
            if m.name in ("Bridge", "Dock"):
                lift = -low(m) * k
                obj.location.z = lift
                obj.location.y = (base + m.bounds[1] / 2 * sin(PITCH) * k) / sin(PITCH)
            text = bpy.data.curves.new(m.name, "FONT")
            text.body, text.size, text.align_x = m.name, 34 if close else 95, "CENTER"
            text.materials.append(ink)
            label = bpy.data.objects.new(m.name + " label", text)
            scene.collection.objects.link(label)
            label.location = x + wide / 2, (base - (38 if close else 105)) / sin(PITCH), 1
            label.scale.y = 1 / sin(PITCH)
            x += wide + slack
        screen = base - (70 if close else 200)
    height = -screen
    bpy.ops.mesh.primitive_plane_add(size=1, location=(width / 2, screen / 2 / sin(PITCH), -1.5))
    floor = bpy.context.object
    floor.scale = width * 3, height * 4, 1
    stage = bpy.data.materials.new("Stage")
    stage.use_nodes = True
    stage.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = linear(ground)
    stage.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    floor.data.materials.append(stage)

    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.color, sun.data.angle = 3.6, (1, 0.9, 0.76), 0.05
    sun.rotation_euler = Vector((0.55, 0.55, -1)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun)
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.62, 0.85, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.62
    camera = bpy.data.objects.new("Lens", bpy.data.cameras.new("Lens"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    view = Vector((0, cos(PITCH), -sin(PITCH)))
    camera.rotation_euler = view.to_track_quat("-Z", "Y").to_euler()
    camera.location = Vector((width / 2, screen / 2 / sin(PITCH), 0)) - view * 30000
    camera.data.type = "ORTHO"
    camera.data.clip_end = 100000
    camera.data.ortho_scale = max(width, height)
    limit = 1900 if close else 3000
    scale = limit / width
    scene.render.resolution_x, scene.render.resolution_y = round(width * scale), round(height * scale)
    # EEVEE keeps a sheet to a few seconds on a machine several renders share.
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 24
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = True
    scene.eevee.fast_gi_method = "AMBIENT_OCCLUSION_ONLY"
    scene.eevee.fast_gi_distance = 350
    scene.view_settings.view_transform = "Standard"
    scene.render.dither_intensity = 0
    scene.render.image_settings.compression = 95
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
