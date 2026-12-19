from math import cos, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from blocks import box, colors, faces, mesh, rgba, scene, verts

exec((Path(__file__).parents[1] / 'forms.py').read_text())


def group(name):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection


def finish(collection, name, pivot=(0, 0, 0)):
    obj = mesh(name)
    scene.collection.objects.unlink(obj)
    collection.objects.link(obj)
    obj.data.transform(Matrix.Translation(-Vector(pivot)))
    obj.location = pivot
    return obj


def rotate(start, angle, axis='Z', center=(0, 0, 0)):
    origin = Vector(center)
    rotation = Matrix.Rotation(radians(angle), 3, axis)
    verts[start:] = [origin + rotation @ (Vector(p)-origin) for p in verts[start:]]


def solid(bottom, top, color, side=None):
    poly(bottom[::-1], color)
    bridge(bottom, top, side or color)
    poly(top, color)


def rectangle(x, y, z, width, depth, cut=0):
    a, b = width/2, depth/2
    if cut:
        points = [(-a+cut,-b), (a-cut,-b), (a,-b+cut), (a,b-cut),
                  (a-cut,b), (-a+cut,b), (-a,b-cut), (-a,-b+cut)]
    else:
        points = [(-a,-b), (a,-b), (a,b), (-a,b)]
    return [(x+u, y+v, z) for u, v in points]


def beam(x, y, low, high, width, depth, color):
    box(x, y, (low+high)/2, width, depth, high-low, color)
