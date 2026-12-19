import math
from pathlib import Path
import sys
import bpy
from mathutils import Euler, Vector

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here),str(here.parent)]
from blocks import scene, box, mesh, block, verts
from export import export
from world import library, layout, barriers
from rooms import entrances, flame

folder = here.parents[1]/'Content/Voxels/Medieval'
models = library()
tiles = [name for name,model in models.items() if model.is_tile]
scene.name = 'Medieval'
glow = bpy.data.materials.new('Candlelight')
glow.use_nodes = True
lamp = glow.node_tree.nodes.get('Principled BSDF')
lamp.inputs['Emission Color'].default_value = (1,.66,.2,1)
lamp.inputs['Emission Strength'].default_value = 4


def build(model,night=False):
    for center,dimensions,angles,color,lit in model.parts:
        if night and not lit:
            continue
        w,d,h = dimensions
        if night:
            w,d,h = w+.6,d+.6,h+.6
            color = 'ffcf75'
        if any(angles):
            rotation = Euler(angles).to_matrix()
            box(0,0,0,w,d,h,color)
            verts[-8:] = [tuple(rotation @ Vector(p)+Vector(center)) for p in verts[-8:]]
        else:
            box(*center,w,d,h,color)
    obj = mesh(model.name+('Glow' if night else ''))
    if night:
        obj.data.materials[0] = glow
    else:
        obj.asset_mark()
    return obj


objects = {name:build(m) for name,m in models.items()}
lights = {name:build(m,True) for name,m in models.items() if any(p[-1] for p in m.parts)}


def group(name):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection


land,buildings,night = group('Terrain'),group('Town'),group('Night lights')
collision = group('Collision')
for x,y,z,a,b,c in barriers(models):
    barrier = block(x*25,y*25,a*50,b*50,c*50)
    barrier.location.z = z*25
    collision.objects.link(barrier)
    scene.collection.objects.unlink(barrier)


def place(obj,collection,x,y,turn):
    if obj.name in scene.collection.objects:
        scene.collection.objects.unlink(obj)
    else:
        obj = obj.copy()
        obj.asset_clear()
        obj['preview'] = True
    collection.objects.link(obj)
    obj.location = x*25,y*25,0
    obj.rotation_euler.z = turn*math.pi/2
    return obj


folder.mkdir(exist_ok=True,parents=True)
with (folder/'map.txt').open('w') as stream:
    for name,x,y,turn in layout():
        place(objects[name],land if name in tiles else buildings,x,y,turn)
        if name in lights:
            place(lights[name],night,x,y,turn)
        print(name,y*25,x*25,-90*turn,int(name in lights),file=stream)

interiors = group('Interiors')
interiors.hide_render = True
room_glow = group('Interior lights')
room_glow.hide_render = room_glow.hide_viewport = True
results = group('Activities')
results.hide_render = True
room_names = []
flame_mesh = build(flame())
fireplaces = {}
with (folder/'rooms.txt').open('w') as stream:
    for i,(room,(east,north),turn) in enumerate(entrances(models,layout())):
        level = getattr(room,'level',0)
        x,y = (i%4-1.5)*3200,-5300-2350*(i//4)
        room_names.append(room.name)
        objects[room.name] = build(room)
        place(objects[room.name],interiors,x/25,y/25,0)
        place(build(room,True),room_glow,x/25,y/25,0)
        if room.result.parts:
            objects[room.result.name] = build(room.result)
            place(objects[room.result.name],results,x/25,y/25,0)
        for u,v,height,w,d,h in room.blocks:
            barrier = block(x+u,y+v,w,d,h)
            barrier.location.z = height
            collision.objects.link(barrier)
            scene.collection.objects.unlink(barrier)
        fireplaces[room.name] = room.fires
        for u,v,h,scale in room.fires:
            fire = place(flame_mesh,results,(x+u)/25,(y+v)/25,0)
            fire.location.z = h
            fire.scale = (1,scale,scale)
        print(room.name[:-4],north,east,-90*turn,y,x,*room.work[::-1],
              room.title.replace(' ','_'),*(a.replace(' ','_') for a in room.actions),
              level,len(room.beds),*(v for bed in room.beds for v in bed[::-1]),
              *(v for u,y0,z,k in room.fires for v in (y0,u,z,k)),file=stream)

export(scene,folder)
scene.world = bpy.data.worlds.new('Sky')
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get('Background').inputs[0]
sun = bpy.data.lights.new('Sun','SUN')
sun.angle = .065
source = bpy.data.objects.new('Sun',sun)
scene.collection.objects.link(source)
source.rotation_euler = Vector((.45,.75,-1)).to_track_quat('-Z','Y').to_euler()
camera = bpy.data.objects.new('View',bpy.data.cameras.new('View'))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.clip_end = 100000
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 9100
camera.location = Vector((1200,800,400))+Vector((10000,-10000,8700))
camera.rotation_euler = Vector((-1,1,-.87)).to_track_quat('-Z','Y').to_euler()
scene.render.engine = 'CYCLES'
scene.cycles.samples = 4
scene.cycles.max_bounces = 2
scene.cycles.use_denoising = True
scene.render.resolution_x = 1920
scene.render.resolution_y = 1400
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.clip_end = 100000
        area.spaces.active.region_3d.view_perspective = 'CAMERA'
        area.spaces.active.shading.color_type = 'VERTEX'


def time_of_day(dark):
    sky.default_value = (.018,.025,.073,1) if dark else (.44,.54,.69,1)
    sun.energy = .85 if dark else 2.85
    sun.color = (.38,.51,1) if dark else (1,.95,.89)
    night.hide_render = night.hide_viewport = not dark


def render(name):
    scene.render.filepath = str(here/(name+'.png'))
    bpy.ops.render.render(write_still=True)


time_of_day(False)
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Medieval.blend'),compress=True)
if '--preview' in sys.argv:
    render('Day')
    time_of_day(True)
    render('Night')


def sheet(names,title,columns=5):
    import re
    time_of_day(False)
    land.hide_render = buildings.hide_render = True
    board = group(title)
    scene.render.resolution_y = 1920*len(names)//columns**2
    camera.data.ortho_scale = columns*2000
    if title in ('Interiors','Keep'):
        camera.rotation_euler = Vector((0,1,-1)).to_track_quat('-Z','Y').to_euler()
    camera.location = camera.rotation_euler.to_matrix() @ Vector((0,0,18000))
    sky.default_value = (.95,.923,.852,1)
    sun.energy = 2.1
    ink = bpy.data.materials.new('Umber')
    ink.use_nodes = True
    text_shader = ink.node_tree.nodes.get('Principled BSDF')
    text_shader.inputs['Base Color'].default_value = (.035,.016,.008,1)
    text_shader.inputs['Specular IOR Level'].default_value = 0
    for i,name in enumerate(names):
        model = objects[name]
        x,y = (i%columns-(columns-1)/2)*2000,((len(names)/columns-1)/2-i//columns)*2000
        view = camera.rotation_euler.to_matrix()
        points = [view.transposed() @ v.co for v in model.data.vertices]
        low,high = [Vector([f(p[k] for p in points) for k in range(3)]) for f in (min,max)]
        scale = min(1490/(high.y-low.y),1620/(high.x-low.x))
        copy = bpy.data.objects.new(name,model.data)
        board.objects.link(copy)
        copy.scale = (scale,)*3
        copy.location = view @ (Vector((x,y+100,0))-(low+high)*scale/2)
        result = objects.get(name.removesuffix('Room')+'Result')
        if result:
            detail = bpy.data.objects.new(result.name,result.data)
            board.objects.link(detail)
            detail.scale = copy.scale
            detail.location = copy.location
        for u,v,h,k in fireplaces.get(name,[]):
            fire = bpy.data.objects.new('Fire',flame_mesh.data)
            board.objects.link(fire)
            fire.location = copy.location+Vector((u,v,h))*scale
            fire.scale = (scale,k*scale,k*scale)
        font = bpy.data.curves.new('Caption','FONT')
        font.body = re.sub('([a-z])([A-Z])',r'\1 \2',name).replace('Road T','Road T-junction')
        if title=='Keep':
            font.body = str(i+1)+'   '+('Great Hall','Armoury','Royal Chambers','High Council')[i]
        font.align_x = 'CENTER'
        font.size = 143
        font.materials.append(ink)
        label = bpy.data.objects.new(name,font)
        board.objects.link(label)
        label.rotation_euler = camera.rotation_euler
        label.location = view @ Vector((x,y-864,0))
    render(title)
    board.hide_render = True


if '--preview' in sys.argv:
    sheet([name for name in models if name not in tiles],'Models')
    sheet(tiles,'Tiles')
    sheet(room_names,'Interiors',5)
    sheet(['KeepRoom','ArmouryRoom','RoyalChambersRoom','HighCouncilRoom'],'Keep',2)
