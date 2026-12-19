import re
from math import ceil
from pathlib import Path

import bpy
from blocks import box, mesh, scene, verts
from mathutils import Euler, Vector

here = Path(__file__).resolve().parent
scene.name = "Japanese"
glow = bpy.data.materials.new("Lantern light")
glow.use_nodes = True
shader = glow.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.62, 0.22, 1)
shader.inputs["Emission Strength"].default_value = 5


def build(model, night=False):
    for center, dimensions, angles, color, lit in model.parts:
        if night and not lit:
            continue
        size = tuple(i + 0.6 for i in dimensions) if night else dimensions
        if any(angles):
            rotation = Euler(angles).to_matrix()
            box(0, 0, 0, *size, color)
            verts[-8:] = [tuple(rotation @ Vector(p) + Vector(center)) for p in verts[-8:]]
        else:
            box(*center, *size, color)
    obj = mesh(model.name + ("Glow" if night else ""))
    if night:
        obj.data.materials[0] = glow
    else:
        obj.asset_mark()
    scene.collection.objects.unlink(obj)
    return obj


def group(name):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection


scene.world = bpy.data.worlds.new("Sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get("Background").inputs[0]
sun = bpy.data.lights.new("Sun", "SUN")
sun.angle = 0.22
source = bpy.data.objects.new("Sun", sun)
scene.collection.objects.link(source)
source.rotation_euler = Vector((-0.5, 0.62, -1)).to_track_quat("-Z", "Y").to_euler()
camera = bpy.data.objects.new("Lens", bpy.data.cameras.new("Lens"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.clip_end = 100000
camera.data.type = "ORTHO"
scene.render.engine = "CYCLES"
scene.cycles.samples = 6
scene.cycles.denoising_use_gpu = False
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"


def view(direction, target, width, resolution):
    camera.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    camera.location = Vector(target) - Vector(direction).normalized() * 15000
    camera.data.ortho_scale = width
    scene.render.resolution_x, scene.render.resolution_y = resolution


def render(name):
    scene.render.filepath = str(here / (name + ".png"))
    bpy.ops.render.render(write_still=True)


def sheet(objects, title, cols):
    rows = ceil(len(objects) / cols)
    scene.world.node_tree.animation_data_clear()
    sun.animation_data_clear()
    board = group(title)
    sky.default_value = (0.78, 0.82, 0.92, 1)
    sun.energy = 3.2
    sun.color = (1, 0.92, 0.78)
    view((0.57, 1, -0.51), (0, 0, 0), max(cols, rows) * 1000, (cols * 400, rows * 400))
    rot = camera.rotation_euler.to_matrix()
    ink = bpy.data.materials.new("Indigo")
    ink.use_nodes = True
    ink.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.025, 0.035, 0.063, 1)
    for i, model in enumerate(objects):
        x, y = (i % cols - (cols - 1) / 2) * 1000, ((rows - 1) / 2 - i // cols) * 1000
        points = [rot.transposed() @ Vector(v) for v in model.bound_box]
        lo, hi = [Vector([f(p[k] for p in points) for k in range(3)]) for f in (min, max)]
        scale = min(800 / (hi.y - lo.y), 912 / (hi.x - lo.x))
        copy = bpy.data.objects.new(model.name, model.data)
        board.objects.link(copy)
        copy.scale = (scale,) * 3
        copy.location = rot @ (Vector((x, y + 55, 0)) - (lo + hi) * scale / 2)
        font = bpy.data.curves.new("Caption", "FONT")
        font.body = re.sub("([a-z])([A-Z])", r"\1 \2", model.name)
        font.align_x = "CENTER"
        font.size = 58
        font.materials.append(ink)
        label = bpy.data.objects.new("Label", font)
        board.objects.link(label)
        label.rotation_euler = camera.rotation_euler
        label.location = rot @ Vector((x, y - 409, 500))
    render(title)
    board.hide_render = True


def lighting(dark, lights):
    sky.default_value = (0.102, 0.149, 0.27, 1) if dark else (0.55, 0.68, 0.85, 1)
    sun.energy = 0.64 if dark else 3.8
    sun.color = (0.53, 0.68, 1) if dark else (1, 0.87, 0.7)
    frame = 2 if dark else 1
    scene.timeline_markers.new("Night" if dark else "Day", frame=frame)
    sky.keyframe_insert(data_path="default_value", frame=frame)
    for prop in ("energy", "color"):
        sun.keyframe_insert(data_path=prop, frame=frame)
    for obj in lights.objects:
        obj.hide_render = obj.hide_viewport = not dark
        for prop in ("hide_render", "hide_viewport"):
            obj.keyframe_insert(data_path=prop, frame=frame)


def backdrop():
    nodes = scene.world.node_tree.nodes
    link = scene.world.node_tree.links.new
    mix = nodes.new("ShaderNodeMixShader")
    path = nodes.new("ShaderNodeLightPath")
    paper = nodes.new("ShaderNodeBackground")
    paper.inputs[0].default_value = (0.61, 0.44, 0.374, 1)
    link(path.outputs["Is Camera Ray"], mix.inputs[0])
    link(nodes["Background"].outputs[0], mix.inputs[1])
    link(paper.outputs[0], mix.inputs[2])
    link(mix.outputs[0], nodes["World Output"].inputs[0])


def streetlight(collection, x, y):
    light = bpy.data.lights.new("Lantern", "POINT")
    light.energy = 2350000
    light.color = (1, 0.52, 0.18)
    light.shadow_soft_size = 63
    obj = bpy.data.objects.new("Light", light)
    collection.objects.link(obj)
    obj.location = x, y, 190


def viewport():
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.clip_end = 100000
            space.region_3d.view_perspective = "CAMERA"
            space.shading.color_type = "VERTEX"
            space.overlay.show_overlays = False


def street_row(objects):
    view((0.42, 1, -0.32), (0, 0, 283), 3680, (2000, 1024))
    box(0, 0, -6, 18000, 18000, 12, "b49876")
    mesh("Studio floor")
    row = group("Street row")
    for name, x, y in (
        ("RiceMerchant", -1240, -44),
        ("Machiya", -626, 0),
        ("Townhouse", -47, 0),
        ("Shrine", 600, 0),
        ("RiversideInn", 1386, 22),
        ("Handcart", -1610, -88),
        ("RiceBasket", -1570, -298),
        ("SmallBasket", -1640, -306),
        ("Cask", -1079, -438),
        ("Cask", -1004, -426),
        ("RedCase", -1421, -442),
        ("GreenCase", -892, -384),
        ("YellowBanner", -1511, -408),
        ("BlueBanner", -342, -337),
        ("Apples", -795, -364),
        ("Oranges", -705, -364),
        ("Greens", -615, -364),
        ("SteppingStones", -506, -413),
        ("SteppingStones", -50, -358),
        ("TallBamboo", 210, -272),
        ("ShortBamboo", 259, -294),
        ("Rickshaw", 962, -443),
        ("StoneLantern", 871, -302),
        ("StoneLantern", 326, -301),
        ("TallBamboo", 1236, -424),
        ("ShortBamboo", 1526, -427),
    ):
        obj = bpy.data.objects.new(name, objects[name].data)
        row.objects.link(obj)
        obj.location = x, y, 0
    render("StreetRow")
