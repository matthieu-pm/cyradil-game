import base64
import json
import struct
from pathlib import Path


def packed(data):
    return base64.b64encode(data).decode('ascii')


def geometry(obj):
    data = obj.data
    colors = data.color_attributes['Pigment'].data
    buf = bytearray()
    for tri in data.loop_triangles:
        color = colors[tri.loops[0]].color_srgb
        xyz = [round(c*100) for i in tri.vertices for c in data.vertices[i].co]
        buf.extend(struct.pack('<9h3B', *xyz, *(round(c*255) for c in color[:3])))
    return packed(buf)


def viewer(here, models, center=71):
    template = (here / 'viewer.html').read_text()
    renderer = Path(__file__).with_name('renderer.js').read_text()
    renderer = renderer.replace('/*CENTER*/', str(center))
    data = json.dumps(models, separators=(',', ':'))
    page = template.replace('/*RENDERER*/', renderer.rstrip()).replace('/*MODELS*/[]', data)
    (here / (here.name + '.html')).write_text(page)
