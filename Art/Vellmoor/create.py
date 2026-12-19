"""Build Vellmoor.blend and export the game meshes, placements, collision, lights and spots.

blender -b --factory-startup --python-exit-code 1 -P Art/Vellmoor/create.py -- --preview
"""

import struct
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
from plan import EAST, NORTH, SOUTH, WEST
from props import TOOLS, props
from rooms import rooms
from terrain import chunks, dressing, forest, grid, paving, water_barriers, water_sheet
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
shader.inputs["Emission Color"].default_value = (1, 0.245, 0.125, 1)
shader.inputs["Emission Strength"].default_value = 12


stained_glow = glow.copy()
stained_glow.name = "Stained glass"
stained_glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4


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
        obj.data.materials[0] = stained_glow if model.name == "Cathedral" else glow
    else:
        obj.asset_mark()
    scene.collection.objects.unlink(obj)
    return obj


def fleet_asset(name):
    """Reuse the game's harbour meshes for the Blender preview."""
    payload = (folder.parent / (name + ".vxm")).read_bytes()
    triangles = list(struct.iter_unpack("<9f4B", payload[4:]))
    data = bpy.data.meshes.new(name)
    points = [(row[i + 1], row[i], row[i + 2]) for row in triangles for i in (0, 3, 6)]
    data.from_pydata(points, [], [(i, i + 1, i + 2) for i in range(0, len(points), 3)])
    data.color_attributes.new(name="Pigment", type="BYTE_COLOR", domain="CORNER").data.foreach_set(
        "color", [c / 255 for row in triangles for c in row[9:] * 3])
    data.materials.append(bpy.data.materials["Pigment"])
    return bpy.data.objects.new(name, data)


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
for name in sorted({row[0] for row in town.rows if row[0].startswith("Harbor/")}):
    objects[name] = fleet_asset(name)
    objects[name]["preview"] = True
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
surface = water.data.materials[0].node_tree
mirror = surface.nodes["Principled BSDF"]
mirror.inputs["Roughness"].default_value = 0.16
mirror.inputs["Metallic"].default_value = 0.94
ripples = surface.nodes.new("ShaderNodeTexNoise")
ripples.inputs["Scale"].default_value = 0.012
ripples.inputs["Detail"].default_value = 2
bump = surface.nodes.new("ShaderNodeBump")
bump.inputs["Distance"].default_value = 2.3
position = surface.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
surface.links.new(position, ripples.inputs["Vector"])
stretch = surface.nodes.new("ShaderNodeVectorMath")
stretch.operation = "MULTIPLY"
stretch.inputs[1].default_value = (0.004, 0.028, 0)
surface.links.new(position, stretch.inputs[0])
crests = surface.nodes.new("ShaderNodeTexNoise")
crests.inputs["Scale"].default_value = 1
crests.inputs["Detail"].default_value = 1.2
surface.links.new(stretch.outputs[0], crests.inputs["Vector"])
sparkle = surface.nodes.new("ShaderNodeMapRange")
sparkle.inputs["From Min"].default_value = 0.68
sparkle.inputs["From Max"].default_value = 0.76
surface.links.new(crests.outputs["Fac"], sparkle.inputs["Value"])
mirror.inputs["Emission Color"].default_value = (1.4, 1.28, 1.2, 1)
surface.links.new(sparkle.outputs[0], mirror.inputs["Emission Strength"])
surface.links.new(ripples.outputs["Fac"], bump.inputs["Height"])
surface.links.new(bump.outputs["Normal"], mirror.inputs["Normal"])

paving(cells, town.solid, box)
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

# The cutter is animated by the game. Show it on the south leg in the stills.
x, y, z, _ = town.spots["sail6"]
place(objects["Harbor/PearlCutter"], placed, x, y, z + 8, -24)

pines = list(forest(cells, town.taken))
with (folder / "groves.txt").open("w") as stream:
    for name, x, y, z, yaw, scale in pines:
        print(name, y, x, z, yaw, scale, file=stream)
        copy = objects[name].copy()
        copy["preview"] = True
        trees.objects.link(copy)
        copy.location = x, y, z
        copy.rotation_euler.z = radians(-yaw)
        copy.scale = (scale,) * 3

with (folder / "lights.txt").open("w") as stream:
    for x, y, z, radius, color, strength in town.lights:
        print(round(y), round(x), round(z), radius, color, strength, file=stream)
        light = bpy.data.lights.new("Lamp", "POINT")
        light.energy = strength * 4300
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
mid_x, mid_y = (EAST + WEST) / 2, (NORTH + SOUTH) / 2
for x, y, w, d in ((mid_x, NORTH + 100, EAST - WEST, 200), (mid_x, SOUTH - 100, EAST - WEST, 200),
                   (EAST + 100, mid_y, 200, NORTH - SOUTH), (WEST - 100, mid_y, 200, NORTH - SOUTH)):
    barrier = block(x, y, w, d, 3500)
    barrier.location.z = 1000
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
sky = scene.world.node_tree
reflection = sky.nodes.new("ShaderNodeMixRGB")
reflection.inputs[1].default_value = (0.32, 0.112, 0.195, 1)
reflection.inputs[2].default_value = (1.9, 1.64, 1.51, 1)
sky.links.new(sky.nodes.new("ShaderNodeLightPath").outputs["Is Glossy Ray"], reflection.inputs[0])
sky.links.new(reflection.outputs[0], sky.nodes["Background"].inputs[0])

bpy.ops.mesh.primitive_plane_add(size=90000, location=(0, 0, -235))
stage = bpy.context.object
stage.name = "Dusk backdrop"
stage["preview"] = True
backdrop = bpy.data.materials.new("Rose dusk")
stage.data.materials.append(backdrop)
backdrop.use_nodes = True
ground = backdrop.node_tree
distance = ground.nodes.new("ShaderNodeVectorMath")
distance.operation = "DISTANCE"
distance.inputs[1].default_value = (0.65, 0.63, 0)
window = ground.nodes.new("ShaderNodeVectorMath")
window.operation = "MULTIPLY"
window.inputs[1].default_value = (1.3, 1, 0)
ground.links.new(ground.nodes.new("ShaderNodeTexCoord").outputs["Window"], window.inputs[0])
ground.links.new(window.outputs[0], distance.inputs[0])
fade = ground.nodes.new("ShaderNodeValToRGB")
fade.color_ramp.elements[0].color = (0.88, 0.62, 0.45, 1)
fade.color_ramp.elements[1].position = 0.67
fade.color_ramp.elements[1].color = (0.025, 0.005, 0.014, 1)
fade.color_ramp.interpolation = "EASE"
ground.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
ground.links.new(distance.outputs["Value"], fade.inputs[0])
ground.links.new(fade.outputs[0], ground.nodes["Principled BSDF"].inputs["Base Color"])
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 2.0
sun.color = (1, 0.36, 0.49)
sun.angle = 0.31
source = bpy.data.objects.new("Sun", sun)
scene.collection.objects.link(source)
source.rotation_euler = Vector((-0.12, -0.5, -0.71)).to_track_quat("-Z", "Y").to_euler()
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


bloom = bpy.data.node_groups.new("Lantern glow", "CompositorNodeTree")
scene.compositing_node_group = bloom
bloom.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
glare = bloom.nodes.new("CompositorNodeGlare")
glare.inputs["Type"].default_value = "Fog Glow"
glare.inputs["Threshold"].default_value = 2.2
glare.inputs["Strength"].default_value = 2.35
glare.inputs["Size"].default_value = 0.48
bloom.links.new(bloom.nodes.new("CompositorNodeRLayers").outputs["Image"], glare.inputs["Image"])
haze = bloom.nodes.new("ShaderNodeMix")
haze.data_type = "RGBA"
haze.blend_type = "ADD"
haze.inputs[0].default_value = 1
haze.inputs[7].default_value = (0.029, 0.0045, 0.012, 1)
bloom.links.new(glare.outputs["Image"], haze.inputs[6])
bloom.links.new(haze.outputs[2], bloom.nodes.new("NodeGroupOutput").inputs["Image"])


def view(direction, target, width, resolution):
    camera.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    camera.location = Vector(target) - Vector(direction).normalized() * 60000
    camera.data.ortho_scale = width
    scene.render.resolution_x, scene.render.resolution_y = resolution


def render(name):
    scene.render.filepath = str(here / (name + ".png"))
    bpy.ops.render.render(write_still=True)


view((1, 1, -1.00), (-1100, 400, 1120), 29400, (2000, 1300))
for area in getattr(bpy.context.screen, "areas", []):
    if area.type == "VIEW_3D":
        area.spaces.active.shading.color_type = "VERTEX"
bpy.ops.wm.save_as_mainfile(filepath=str(here / "Vellmoor.blend"), compress=True)

if "--preview" in sys.argv:
    render("Dusk")
    view((0.45, 1, -0.6), (-800, -1200, 200), 6500, (1920, 1080))
    render("Market")
    view((-0.8, 1, -0.68), (6520, -1650, 380), 6500, (1920, 1080))
    render("Harbor")
