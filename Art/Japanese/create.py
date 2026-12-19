import sys
from math import pi
from pathlib import Path

import bpy

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
from blocks import block, scene
from buildings import buildings
from export import export
from props import props
from studio import (
    backdrop,
    build,
    group,
    lighting,
    render,
    sheet,
    street_row,
    streetlight,
    view,
    viewport,
)
from town import barriers, layout
from waterfront import terrain

folder = here.parents[1] / "Content/Voxels/Japanese"
folder.mkdir(exist_ok=True, parents=True)
catalog = {"Buildings": buildings(), "Props": props(), "Waterfront": list(terrain())}
models = {m.name: m for items in catalog.values() for m in items}
objects = {name: build(m) for name, m in models.items()}
lights = {name: build(m, True) for name, m in models.items() if any(p[-1] for p in m.parts)}
collections = {}
for title, items in catalog.items():
    collection = group(title)
    for item in items:
        collections[item.name] = collection
night = group("Night lights")
loose = group("Loose details")
loose.hide_render = loose.hide_viewport = True
collision = group("Collision")
water = objects["CanalWater"]
water.data.materials[0] = water.data.materials[0].copy()
water.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.105


def place(obj, collection, x, y, turn):
    if obj.users_collection:
        obj = obj.copy()
        obj.asset_clear()
        obj["preview"] = True
    collection.objects.link(obj)
    obj.location = x, y, 0
    obj.rotation_euler.z = turn * pi / 2


with (folder / "map.txt").open("w") as stream:
    for name, x, y, turn in layout():
        place(objects[name], collections[name], x, y, turn)
        if name in lights:
            place(lights[name], night, x, y, turn)
        if name == "StreetLamp":
            streetlight(night, x, y)
        print(name, y, x, -90 * turn, int(name in lights), file=stream)

for name, obj in objects.items():
    if not obj.users_collection:
        x = len(loose.objects) * 250 - 750
        place(obj, loose, x, -3000, 0)
        if name in lights:
            place(lights[name], loose, x, -3000, 0)

for x, y, z, w, d, h in barriers(models):
    barrier = block(x, y, w, d, h)
    barrier.location.z = z
    collision.objects.link(barrier)
    scene.collection.objects.unlink(barrier)

export(scene, folder)
backdrop()
view((0.94, 1, -0.97), (0, 0, 151), 8100, (2000, 1420))
scene.frame_end = 2
lighting(False, night)
lighting(True, night)
scene.frame_set(1)
viewport()
bpy.ops.wm.save_as_mainfile(filepath=str(here / "Japanese.blend"), compress=True)

if "--preview" in sys.argv or "--town" in sys.argv:
    render("Day")
    scene.frame_set(2)
    render("Night")
    foreground = [obj for obj in scene.objects if obj.location.y < -400 and obj.type in ("MESH", "LIGHT")]
    for obj in foreground:
        obj.animation_data_clear()
        obj.hide_render = True
    view((0.49, 1, -0.37), (-219, 704, 263), 2220, (1920, 1080))
    render("LanternStreet")
    for obj in foreground:
        if loose not in obj.users_collection:
            obj.hide_render = False
    view((0.49, 1, -0.46), (-692, -1769, 128), 1290, (1920, 1080))
    render("Market")

if "--preview" in sys.argv:
    for collection in scene.collection.children:
        collection.hide_render = True
    for (title, items), columns in zip(catalog.items(), (5, 6, 4)):
        sheet([objects[m.name] for m in items], title, columns)
    street_row(objects)
