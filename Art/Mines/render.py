import sys
from pathlib import Path
from math import radians
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import mines
from mines import kit, here

mines.build()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'Deepbell'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.cycles.max_bounces = 4
scene.cycles.use_denoising = True
scene.render.resolution_x = 2000
scene.render.resolution_y = 1500
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new('Dusk')
scene.world.color = (.014,.019,.046)
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
paint = bpy.data.materials.new('Pigment')
paint.use_nodes = True
nodes = paint.node_tree.nodes
bsdf = nodes.get('Principled BSDF')
bsdf.inputs['Roughness'].default_value = .8
pigment = nodes.new('ShaderNodeVertexColor')
pigment.layer_name = 'Pigment'
paint.node_tree.links.new(pigment.outputs[0],bsdf.inputs['Base Color'])
glow = paint.copy()
glow.name = 'Lantern glass'
shader = glow.node_tree.nodes.get('Principled BSDF')
shader.inputs['Emission Color'].default_value = (1,.45,.08,1)
shader.inputs['Emission Strength'].default_value = 10

for name,parts in kit.models.items():
    verts,faces,colors = [],[],[]
    for part in parts:
        n = len(verts)
        verts.extend(tuple(v/100 for v in xyz) for xyz in kit.corners(part))
        faces.extend(tuple(n+i for i in f) for f in kit.faces)
        colors.extend((*kit.linear(part[-1]),1.)*24)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',colors)
    mesh.materials.append(glow if name=='Flame' else paint)
    mesh.asset_mark()


def group(name):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection


def add(data,xyz):
    obj = bpy.data.objects.new(data.name,data)
    layer.objects.link(obj)
    obj.location = xyz
    return obj


def place(name,x,y,z=0,turn=0):
    obj = add(bpy.data.meshes[name],(x,y,z))
    obj.rotation_euler.z = radians(-90*turn)
    return obj


def light(x,y,z,watts,color,size=.3):
    data = bpy.data.lights.new('Light','AREA' if size>1 else 'POINT')
    data.energy = watts
    data.color = kit.linear(color)
    if size>1: data.size = size
    else: data.shadow_soft_size = size
    add(data,(x,y,z))


def lantern(x,y,z):
    for name in ('Lantern','Flame'): place(name,x,y,z)
    light(x,y-.22,z+.28,150,'ffac52')


def camera(name,target,offset,width):
    data = bpy.data.cameras.new(name)
    data.type = 'ORTHO'
    data.ortho_scale = width
    cam = add(data,Vector(target)+Vector(offset))
    cam.rotation_euler = (-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    return cam


layer = group('Cutaway')
for x,y,style,rail,turn in [(0,0,'Dust','Stop',1),(6,0,'Gravel','Bend',3),
                            (6,6,'Dust','Bend',2),(0,6,'Chalk','Stop',1)]:
    place('Floor'+style,x,y)
    place('Rail'+rail,x,y,0,turn)
for k in (0,6):
    place('WallBanded',k,8.6)
    place('WallBasalt',-2.6,k,0,3)
for k in (-2.6,2.6,3.4,8.6):
    place('Pier',k,8.6)
    if k!=8.6: place('Pier',-2.6,k)
place('Gantry',6,3)
lantern(4.64,3,2.13)
lantern(7.36,3,2.13)
place('Cart',.4,0,.15,1)
place('Cart',0,6,.15,1)
place('Hoist',2.4,7.78)
place('Crystals',8.15,3.8,0,1)
place('Kegs',1.45,-2.25)
place('AssayBench',2.55,3.5)
lantern(3.24,3.5,.91)
place('Pickaxe',1.8,3,.27,1)
for x,y,z in [(0,3.1,0),(.72,3.1,0),(.72,3.1,.65),(8.2,6.8,0),(8.2,6.08,0)]:
    place('Crate',x,y,z)
for i,(x,y,a) in enumerate([(0,8.2,0),(-2.2,5,3),(-2.2,-.4,3),(6,8.2,0)]):
    ore = list(mines.ores)[i]
    place(ore+'Vein',x,y,0,a)
    place(ore+'Shard',x+(1 if a else .3),y-(.4 if a else 1))
    light(x+(1.4 if a else 0),y-(0 if a else 1.4),1.6,130,'65ecff' if i==3 else 'ffe2a6')
for x,y in [(-1.6,2),(4.1,7.6),(7.7,.3)]:
    place('Glowcaps',x,y)
    light(x,y,.75,68,'44fddf')
for x,y in [(8,-1.7),(-1.4,7.7),(1,7.65),(-1.4,1)]:
    place('Rockfall',x,y)
for x,y in [(3,-2),(4,4.7),(1,4.35),(7,1),(3.6,1.95),(.2,-1.45),(2.6,7.5)]:
    place('Scree',x,y)
for x in (4.8,7.25): place('Fence',x,-2.62)
lantern(-1.5,-1.62,0)
lantern(8.2,6.08,.65)
light(1,1,10,1450,'acbbff',8)
light(8,7,9,1750,'97ccff',5)
light(-3,6,9,1250,'c7a6ff',6)
scene.camera = camera('Deepbell',(3,3,.8),(11,-21,16),19.6)
camera('LoadingBay',(1.3,1.2,.9),(7,-11,6),10.5)

layer = group('Asset library')
rows = [
    (['FloorDust','FloorGravel','FloorChalk','WallSlate','WallBasalt','WallBanded'],6.6),
    (['RailStop','RailStraight','RailBend','RailSwitch','RailCross'],7.5),
    (['Gantry','Barricade','Pier','Post','Fence','Cart','AssayBench','Hoist','Kegs','Crate','Rockfall','Scree','Glowcaps','Crystals'],2.95),
    ([ore+part for ore in mines.ores for part in ('Vein','Shard')]+['Pickaxe','Lantern','Flame'],3.4)
]
assert {name for row,_ in rows for name in row}==set(kit.models)
for j,(row,spacing) in enumerate(rows):
    for i,name in enumerate(row):
        x = (i-(len(row)-1)/2)*spacing
        if name=='Gantry': x -= 1.1
        obj = place(name,50+x,10-7*j,.27 if name=='Pickaxe' else 0)
        if name=='Pickaxe': obj.rotation_euler.z = radians(90)
        obj.asset_mark()
light(49,-4,15,16000,'fff3dd',22)
light(55,10,12,9000,'adcfff',16)
camera('Kit',(49,.5,.5),(2,-22,27),46)
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Mines.blend'),compress=True)
for shot in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []:
    scene.camera = bpy.data.objects[shot]
    scene.render.filepath = str(here/(shot+'.png'))
    bpy.ops.render.render(write_still=True)
