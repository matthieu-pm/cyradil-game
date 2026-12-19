"""Build Vellmoor.blend and export the game meshes, placements, collision, lights and spots.

blender -b --factory-startup --python-exit-code 1 -P Art/Vellmoor/create.py -- --preview
"""

import sys
from math import pi, radians
from pathlib import Path

import bpy
from mathutils import Euler, Vector

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
from blocks import block, box, colors, faces, mesh, rgba, scene, verts
from buildings import buildings
from export import export
from props import TOOLS, props
from rooms import rooms
from terrain import chunks, dressing, forest, grid, water_barriers, water_sheet
from town import ROUTES, Town

scene.name = "Vellmoor"
folder = here.parents[1] / "Content/Voxels/Vellmoor"
folder.mkdir(exist_ok=True, parents=True)
# Everything in the folder comes from this script, so clear it to drop meshes that are no longer made.
for old in folder.glob("*.vxm"):
    old.unlink()

glow = bpy.data.materials.new("Lamplight")
glow.use_nodes = True
shader = glow.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.6, 0.25, 1)
shader.inputs["Emission Strength"].default_value = 9


def group(name, hidden=False):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    collection.hide_render = collection.hide_viewport = hidden
    return collection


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


def raw(name, v, f, c, collection):
    """A mesh straight from vertex, quad and per-face colour lists."""
    data = bpy.data.meshes.new(name)
    data.from_pydata(v, [], f)
    data.update()
    data.color_attributes.new(name="Pigment", type="BYTE_COLOR", domain="CORNER").data.foreach_set(
        "color", [k for tint in c for k in rgba(tint) * 4])
    data.materials.append(bpy.data.materials["Pigment"])
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    return obj


room_models = {r.name: r for r in rooms()}
models = {m.name: m for m in [*buildings(), *props()]}
models.update(room_models)
town = Town(models).build(room_models)

catalog = group("Kit")
objects = {name: build(m) for name, m in models.items()}
lights = {name: build(m, True) for name, m in models.items() if any(p[-1] for p in m.parts)}
for obj in [*objects.values(), *lights.values()]:
    catalog.objects.link(obj)
catalog.hide_render = True
catalog.hide_viewport = True

land, placed, night, trees, collision = (group("Ground"), group("Town"), group("Night lights"), group("Forest"),
                                         group("Collision", True))
cells = grid()
for name, v, f, c in chunks(cells):
    raw(name, v, f, c, land)
water = raw("Water", *water_sheet(cells), land)
water.data.materials[0] = water.data.materials[0].copy()
water.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.04

dressing(cells, town.taken, box)
land.objects.link(mesh("Dressing"))
scene.collection.objects.unlink(land.objects["Dressing"])


def place(obj, collection, x, y, z, yaw):
    copy = obj.copy()
    copy.asset_clear()
    copy["preview"] = True
    collection.objects.link(copy)
    copy.location = x, y, z
    copy.rotation_euler.z = radians(-yaw)


with (folder / "map.txt").open("w") as stream:
    for name, x, y, z, yaw, flags in town.rows:
        flags = flags + ("g" if name in lights else "")
        local = name if "/" in name else "Vellmoor/" + name
        print(local, round(y), round(x), round(z), round(yaw), flags or "-", file=stream)
        if name in objects:
            place(objects[name], placed, x, y, z, yaw)
            if name in lights:
                place(lights[name], night, x, y, z, yaw)

pines = list(forest(cells, town.taken))
with (folder / "groves.txt").open("w") as stream:
    for name, x, y, z, yaw, scale in pines:
        print(name, y, x, z, yaw, scale, file=stream)
        copy = objects[name].copy()
        copy["preview"] = True
        trees.objects.link(copy)
        copy.location = x, y, z
        copy.rotation_euler.z = radians(yaw)
        copy.scale = (scale,) * 3

with (folder / "lights.txt").open("w") as stream:
    for x, y, z, radius, color, strength in town.lights:
        print(round(y), round(x), round(z), radius, color, strength, file=stream)
        light = bpy.data.lights.new("Lamp", "POINT")
        light.energy = strength * 600
        light.color = rgba(color)[:3]
        light.shadow_soft_size = 40
        obj = bpy.data.objects.new("Lamp", light)
        night.objects.link(obj)
        obj.location = x, y, z

with (folder / "places.txt").open("w") as stream:
    for name, (x, y, z, yaw) in sorted(town.spots.items()):
        print("spot", name, y, x, z, yaw, file=stream)
    for name, path in ROUTES.items():
        print("route", name, *path, file=stream)

solid = list(town.solid)
solid += list(water_barriers(cells))
for x, y, z, w, d, h in solid:
    barrier = block(x, y, w, d, h)
    barrier.location.z = z + h / 2
    collision.objects.link(barrier)
    scene.collection.objects.unlink(barrier)
# Keep the heir inside the map.
for x, y, w, d in ((0, 12100, 24400, 200), (0, -11100, 24400, 200), (12100, 500, 200, 23400), (-12100, 500, 200, 23400)):
    barrier = block(x, y, w, d, 3000)
    barrier.location.z = 0
    collision.objects.link(barrier)
    scene.collection.objects.unlink(barrier)

# Hidden copies keep the kit out of the preview but in the export.
for obj in catalog.objects:
    obj.hide_render = False
export(scene, folder)
for obj in catalog.objects:
    obj.hide_render = True

# Dusk studio ----------------------------------------------------------------------------------
scene.world = bpy.data.worlds.new("Dusk")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.34, 0.38, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.75
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 1.9
sun.color = (1, 0.62, 0.52)
sun.angle = 0.2
source = bpy.data.objects.new("Sun", sun)
scene.collection.objects.link(source)
source.rotation_euler = Vector((-0.4, 0.8, -0.45)).to_track_quat("-Z", "Y").to_euler()
camera = bpy.data.objects.new("Lens", bpy.data.cameras.new("Lens"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = "ORTHO"
camera.data.clip_end = 200000
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"


def view(direction, target, width, resolution):
    camera.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    camera.location = Vector(target) - Vector(direction).normalized() * 60000
    camera.data.ortho_scale = width
    scene.render.resolution_x, scene.render.resolution_y = resolution


def render(name):
    scene.render.filepath = str(here / (name + ".png"))
    bpy.ops.render.render(write_still=True)


view((1, 1, -1.15), (-1500, 400, 0), 30000, (2000, 1300))
for area in getattr(bpy.context.screen, "areas", []):
    if area.type == "VIEW_3D":
        area.spaces.active.shading.color_type = "VERTEX"
bpy.ops.wm.save_as_mainfile(filepath=str(here / "Vellmoor.blend"), compress=True)

if "--preview" in sys.argv:
    render("Dusk")
    view((0.45, 1, -0.6), (-800, -1200, 200), 6500, (1920, 1080))
    render("Market")
    view((0.6, 1, -0.6), (6200, -3800, 200), 6500, (1920, 1080))
    render("Harbor")
