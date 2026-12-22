"""Blender side of the eastern kits: meshes, export and contact sheets from the game's camera angle."""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
import numpy
from mathutils import Euler, Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from blocks import box, mat, mesh, rgba, scene, verts
from export import save

PITCH = radians(49)
WIDTH = 2400


class Studio:
    def __init__(self, realm, models, ground):
        self.realm, self.models, self.ground = realm, models, ground
        self.camera = None
        self.glow = bpy.data.materials.new("Glow")
        self.glow.use_nodes = True
        tree = self.glow.node_tree
        paint = tree.nodes.new("ShaderNodeVertexColor")
        paint.layer_name = "Pigment"
        shader = tree.nodes["Principled BSDF"]
        tree.links.new(paint.outputs[0], shader.inputs["Emission Color"])
        tree.links.new(paint.outputs[0], shader.inputs["Base Color"])
        shader.inputs["Emission Strength"].default_value = 1.6
        self.objects = {name: self.build(m) for name, m in models.items()}
        self.lit = {name: self.build(m, True) for name, m in models.items() if any(p[-1] for p in m.parts)}

    def build(self, model, night=False):
        for center, size, angles, color, lit in model.parts:
            if night and not lit:
                continue
            if night:
                size = tuple(i + 0.6 for i in size)
            box(0, 0, 0, *size, color)
            turn = Euler(angles).to_matrix() if any(angles) else None
            move = Vector(center)
            verts[-8:] = [tuple((turn @ Vector(p) if turn else Vector(p)) + move) for p in verts[-8:]]
        obj = mesh(model.name + ("Glow" if night else ""), hidden=True)
        if night:
            obj.data.materials[0] = self.glow
        return obj

    def export(self, folder, rows):
        folder.mkdir(parents=True, exist_ok=True)
        # Everything in the folder comes from this script, so drop meshes that are no longer made.
        for old in folder.glob("*.vxm"):
            old.unlink()
        for obj in [*self.objects.values(), *self.lit.values()]:
            save(obj, folder)
        (folder / "kit.txt").write_text("\n".join(rows) + "\n")

    def stage(self):
        scene.render.engine = "BLENDER_EEVEE"
        scene.eevee.taa_render_samples = 24
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - High Contrast"
        scene.view_settings.exposure = -0.05
        scene.world = bpy.data.worlds.new("Sky")
        scene.world.use_nodes = True
        sky = scene.world.node_tree.nodes["Background"]
        sky.inputs[0].default_value = (0.55, 0.68, 0.95, 1)
        sky.inputs[1].default_value = 0.62
        sun = bpy.data.lights.new("Sun", "SUN")
        sun.energy = 4.2
        sun.color = (1, 0.9, 0.74)
        sun.angle = 0.03
        lamp = bpy.data.objects.new("Sun", sun)
        lamp.rotation_euler = Vector((0.62, 0.5, -0.95)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lamp)
        bpy.ops.mesh.primitive_plane_add(size=400000, location=(0, 0, -1.5))
        self.floor = bpy.context.object
        paint = bpy.data.materials.new("Ground")
        paint.use_nodes = True
        paint.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgba(self.ground)
        paint.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
        self.floor.data.materials.append(paint)
        self.camera = bpy.data.objects.new("Lens", bpy.data.cameras.new("Lens"))
        scene.collection.objects.link(self.camera)
        scene.camera = self.camera
        self.camera.data.type = "ORTHO"
        self.camera.data.clip_end = 100000
        self.ink = bpy.data.materials.new("Ink")
        self.ink.use_nodes = True
        self.ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.015, 0.015, 1)

    def label(self, text, x, y, size):
        data = bpy.data.curves.new(text, "FONT")
        data.body = text
        data.size = size
        data.align_x = "CENTER"
        data.materials.append(self.ink)
        obj = bpy.data.objects.new(text, data)
        obj.rotation_euler.x = pi / 2 - PITCH
        obj.location = x, y, 4
        scene.collection.objects.link(obj)
        return obj

    def person(self, x, y):
        for z, w, d, h, c in ((43, 30, 20, 86, "3b3f5c"), (112, 44, 24, 54, "9c3943"), (156, 24, 24, 28, "c98f68"),
                              (172, 27, 27, 10, "4a2f26")):
            box(x, y, z, w, d, h, c)
        return mesh("Person")

    def band(self, names):
        """One row of pieces standing side by side, cropped to what they cover."""
        shown = []
        x, low, high = 0, 1e9, -1e9
        gap = 160 if len(names) < 9 else 90
        for name in names:
            obj = self.objects[name]
            corners = [v.co for v in obj.data.vertices]
            left, right = min(c.x for c in corners), max(c.x for c in corners)
            front = min(c.y for c in corners)
            x += gap - left
            sunk = min(0, *(c.z for c in corners)) if name in ("Dock", "Bridge") else 0
            for item in (obj, self.lit.get(name)):
                if item:
                    item.location = x, -front, -sunk
                    item.hide_render = False
                    item.hide_set(False)
                    shown.append(item)
            rise = [(c.y - front) * sin(PITCH) + (c.z - sunk) * cos(PITCH) for c in corners]
            low, high = min(low, *rise), max(high, *rise)
            middle = x + (left + right) / 2
            shown.append((name, middle))
            for i, j, k, color in self.models[name].lights:
                data = bpy.data.lights.new("Glow", "POINT")
                data.energy = 1.2e6
                data.color = rgba(color)[:3]
                data.shadow_soft_size = 20
                bulb = bpy.data.objects.new("Glow", data)
                bulb.location = x + i, j - front, k - sunk
                scene.collection.objects.link(bulb)
                shown.append(bulb)
            x += right
        total = x + gap
        size = total / 95
        extra = []
        for item in shown:
            if isinstance(item, tuple):
                extra.append(self.label(item[0], item[1], -size * 1.9, size))
        extra.append(self.person(gap * 0.45, -20))
        low -= size * 2.4
        high += size * 1.2
        # The view plane passes through the origin, so a point's height on screen is y sin + z cos.
        middle = (low + high) / 2
        look = Vector((0, cos(PITCH), -sin(PITCH)))
        up = Vector((0, sin(PITCH), cos(PITCH)))
        self.camera.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
        self.camera.location = Vector((total / 2, 0, 0)) + up * middle - look * 40000
        width = WIDTH
        height = round(width * (high - low) / total)
        self.camera.data.ortho_scale = total if width >= height else high - low
        scene.render.resolution_x, scene.render.resolution_y = width, height
        shot = Path("/tmp/ct/kits-east/band.png")
        shot.parent.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(shot)
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(str(shot))
        pixels = numpy.empty(width * height * 4, dtype=numpy.float32)
        image.pixels.foreach_get(pixels)
        bpy.data.images.remove(image)
        for item in [*shown, *extra]:
            if isinstance(item, tuple):
                continue
            if item.name in self.objects or item in self.lit.values():
                item.hide_render = True
            else:
                bpy.data.objects.remove(item)
        return pixels.reshape(height, width, 4)

    def sheet(self, bands, path):
        if not self.camera:
            self.stage()
        shots = [self.band(names) for names in bands]
        whole = numpy.concatenate(shots[::-1])
        image = bpy.data.images.new("Sheet", WIDTH, whole.shape[0])
        image.pixels.foreach_set(whole.ravel())
        image.filepath_raw = str(path)
        image.file_format = "PNG"
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.parent == here:
            image.scale(1600, round(whole.shape[0] * 1600 / WIDTH))
        image.save()
