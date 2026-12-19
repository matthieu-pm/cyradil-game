import base64
import json
import struct
import sys
from pathlib import Path
from types import SimpleNamespace
from mathutils import Vector, Matrix

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from motion import pose
sys.path.insert(0,str(here.parent))
from export import export

exec((here.parent/'blocks.py').read_text())
exec((here.parent/'forms.py').read_text())

roster = [
    ('Timber', 'Wolf', 'Base'),
    ('Brindle', 'Alpha Wolf', 'Elite'),
]
clips = [('Idle',96), ('Run',20), ('Bite',36), ('Hit',24), ('Death',52)]
scene.name = 'Wolves'
scene.render.fps = 30
scene.frame_end = sum(n+1 for _,n in clips)
frame = 1
for clip, length in clips:
    scene.timeline_markers.new('Attack' if clip == 'Bite' else clip, frame=frame)
    frame += length+1


def oval(center, radii, color, sides=10):
    x,y,z = center
    a,b,c = radii
    rings = [(z+c*sin(p),a*cos(p),b*cos(p),x,y)
             for p in (-1.55,-1.03,-.52,0,.52,1.03,1.55)]
    loft(rings,[color]*6,sides)


def chains(front, rear):
    return {leg+side: [Vector((x*s,y,z)) for x,y,z in points]
            for leg,points in [('fore',front),('hind',rear)]
            for s,side in [(-1,'L'),(1,'R')]}


def model_for(name, species, rank):
    group = bpy.data.collections.new(name)
    group['species'] = species
    group['rank'] = rank
    scene.collection.children.link(group)
    parts = {}

    def part(key):
        if key in parts or not verts:
            raise ValueError(f'{name} invalid part {key}')
        obj = mesh(name+'.'+key)
        group.objects.link(obj)
        scene.collection.objects.unlink(obj)
        parts[key] = obj

    scope = dict(globals(), part=part, parts=parts)
    path = here/(name.lower()+'.py')
    exec(compile(path.read_text(),str(path),'exec'),scope)
    model = SimpleNamespace(**scope)
    for key,points in model.legs.items():
        labels = ['Upper','Lower']+(['Hock'] if len(points)==4 else [])+['Paw']
        for label,point in zip(labels,points):
            model.pivots[key+label] = point
    assert parts.keys() == model.pivots.keys() and not verts
    for key,obj in parts.items():
        obj.data.transform(Matrix.Translation(-Vector(model.pivots[key])))
        obj.rotation_mode = 'QUATERNION'
    return model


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


def bake(name, species, rank, offset):
    model = model_for(name, species, rank)
    bpy.data.collections[name]["lineup_x"] = offset
    result = dict(name=name, species=species, rank=rank, meshes=[geometry(obj) for obj in model.parts.values()], motions=[])
    frame = 1
    for clip,length in clips:
        buf = bytearray()
        for i in range(length+1):
            transforms = pose(model,clip,i/length)
            for key,obj in model.parts.items():
                m = transforms[key]
                pos,rot,scale = m.decompose()
                rot.make_compatible(obj.rotation_quaternion)
                obj.location = pos+Vector((offset,0,0))
                obj.rotation_quaternion = rot
                obj.scale = scale
                for path in ['location','rotation_quaternion','scale']:
                    obj.keyframe_insert(data_path=path,frame=frame)
                buf.extend(struct.pack('<12f',*(c for row in m.row[:3] for c in row)))
            frame += 1
        result['motions'].append(packed(buf))
    print(name,len(model.parts),'parts',sum(len(o.data.loop_triangles) for o in model.parts.values()),'triangles')
    return result


def studio():
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.color = (.55,.62,.78)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 8
    for pos,power,tint in [((400,-450,600),2.6,(1,.89,.76)),((-200,300,450),3.4,(.85,.94,1))]:
        lamp = bpy.data.lights.new('Sun','SUN')
        lamp.energy = power
        lamp.angle = .22
        lamp.color = tint
        obj = bpy.data.objects.new('Sun',lamp)
        scene.collection.objects.link(obj)
        obj.location = pos
        obj.rotation_euler = (-obj.location).to_track_quat('-Z','Y').to_euler()
    camera = bpy.data.objects.new('Lineup',bpy.data.cameras.new('Lineup'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.location = (1250,-1400,480)
    camera.rotation_euler = (Vector((0,0,70))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 575
    camera.data.clip_end = 5000
    scene.render.resolution_x = 2400
    scene.render.resolution_y = 1260
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.clip_end = 10000
            space.region_3d.view_distance = 420
            space.region_3d.view_location = (0,0,75)
            space.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
            space.shading.color_type = 'VERTEX'
            space.overlay.show_overlays = False


wolves = [bake(*entry,(idx-.5)*340) for idx,entry in enumerate(roster)]
scene.frame_set(1)
studio()
export(scene,here.parents[1]/"Content/Voxels/Wolves")
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Wolves.blend'),compress=True)
data = json.dumps(wolves,separators=(',',':'))
template = (here/'viewer.html').read_text()
(here/'Wolves.html').write_text(template.replace('/*MODELS*/[]',data))
