import bpy
import re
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


def wolf_motion(scene, folder):
    markers = sorted(scene.timeline_markers, key=lambda marker: marker.frame)
    assert [m.name for m in markers] == ['Idle', 'Run', 'Attack', 'Hit', 'Death']
    starts = [m.frame for m in markers] + [scene.frame_end+1]
    counts = [end-start for start,end in zip(starts,starts[1:])]
    current = scene.frame_current
    for group in scene.collection.children:
        parts = sorted(group.objects,key=lambda obj: obj.name)
        with (folder / (group.name+'.txt')).open('w') as stream:
            print(scene.render.fps, *counts, file=stream)
            for obj in parts:
                print(obj.name, file=stream)
        with (folder / (group.name+'.poses')).open('wb') as stream:
            for frame in range(starts[0],starts[-1]):
                scene.frame_set(frame)
                for obj in parts:
                    p,q,s = obj.matrix_world.decompose()
                    # The mesh exporter exchanges X and Y, reflecting the rotation axis.
                    stream.write(struct.pack('<10f', p.y,p.x-group['lineup_x'],p.z,
                                             -q.y,-q.x,-q.z,q.w, s.y,s.x,s.z))
    scene.frame_set(current)


def export(scene, folder):
    folder.mkdir(exist_ok=True, parents=True)
    if scene.name == 'Village':
        with (folder / 'plots.txt').open('w') as stream:
            for obj in sorted(scene.objects,key=lambda o:o.get('plot',0)):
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
        if folder.name == 'Voxels':
            if obj.name.startswith('Hair') or obj.name in {'Face','Eyes','Beard','Ears','Horns'}:
                continue
            # Earlier Blender scenes contain the old mannequin's unfitted equipment.
            if not obj.get('wearable') and re.fullmatch(r'(Hood|Cape|Train|Tunic|Panel|Sleeve|Glove|Boot|Foot|Belt|Thigh)\d*', obj.name):
                continue
        save(obj, folder)
    if scene.name == 'Wolves':
        wolf_motion(scene, folder)
        return
    barriers = {'collision': []}
    for obj in scene.objects:
        if obj.type == 'EMPTY' and obj.name.startswith('Barrier'):
            x, y, z = obj.location
            a, b, c = obj.scale
            # Barriers that come and go with a landmark have their own file.
            barriers.setdefault(obj.get('work', 'collision'), []).append((y, x, z, b, a, abs(c)))
    for name, rows in barriers.items():
        (folder / (name + '.txt')).write_text(''.join(' '.join(map(str, row)) + '\n' for row in rows))


if __name__ == '__main__':
    art = Path(bpy.path.abspath('//'))
    scene = bpy.context.scene
    if scene.name in ('Wolves','Medieval','Japanese','Vellmoor'):
        art = art.parent
    folder = art.parent / 'Content/Voxels'
    if scene.name in ('Wolves','Village','Medieval','Japanese','Vellmoor'):
        folder /= scene.name
    export(scene, folder)
