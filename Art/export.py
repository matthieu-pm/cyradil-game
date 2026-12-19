import bpy
import struct
from pathlib import Path


def save(obj, folder):
    mesh = obj.data
    colors = mesh.color_attributes['Pigment'].data
    with (folder / (obj.name + '.vxm')).open('wb') as stream:
        stream.write(b'VXM2')
        mesh.calc_loop_triangles()
        for face in mesh.loop_triangles:
            rgb = colors[face.loops[0]].color
            points = [mesh.vertices[v].co for v in face.vertices]
            stream.write(struct.pack('<9f4B',
                *(c for x, y, z in points for c in (y, x, z)),
                *(round(c * 255) for c in rgb)))


def export(scene, folder):
    folder.mkdir(exist_ok=True, parents=True)
    if scene.name == 'Village':
        with (folder / 'plots.txt').open('w') as stream:
            for obj in scene.objects:
                if obj.get('plot'):
                    x, y, z = obj.location
                    print(y, x, z, obj.scale.y, obj.scale.x, file=stream)
        with (folder / 'groves.txt').open('w') as stream:
            for obj in scene.objects:
                if obj.instance_type == 'VERTS':
                    for child in obj.children:
                        for vertex in obj.data.vertices:
                            x, y, z = vertex.co
                            print(child.name, y, x, round(z, 2), file=stream)
    for obj in scene.objects:
        if obj.type != 'MESH' or obj.instance_type == 'VERTS' or obj.get('preview'):
            continue
        save(obj, folder)
    with (folder / 'collision.txt').open('w') as stream:
        for obj in scene.objects:
            if obj.type == 'EMPTY' and obj.name.startswith('Barrier'):
                x, y, z = obj.location
                a, b, c = obj.scale
                print(y, x, z, b, a, abs(c), file=stream)


if __name__ == '__main__':
    folder = Path(bpy.path.abspath('//')).parent / 'Content/Voxels'
    if bpy.context.scene.name == 'Village':
        folder /= 'Village'
    export(bpy.context.scene, folder)
