from math import cos, radians, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from model import group, rgba, scene
from blocks import bsdf

here = Path(__file__).parent
objects = bpy.data.objects


def lighting():
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'Standard'
    scene.world = bpy.data.worlds.new('Sky')
    scene.world.color = (.54,.56,.58)
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    bsdf.inputs['Specular IOR Level'].default_value = .06
    for pos, power, size, tint in [((-3,-4,6),2.1,.58,(1,.94,.85)),
                                    ((4,-3,3),1.2,.65,(.87,.91,1)),
                                    ((1,4,5),.85,.45,(1,.95,.9))]:
        bpy.ops.object.light_add(type='SUN',location=pos)
        sun = bpy.context.object
        sun.rotation_euler = (-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        sun.data.energy = power
        sun.data.angle = size
        sun.data.color = tint

    bpy.ops.mesh.primitive_plane_add(size=50000,location=(0,0,-.1))
    floor = bpy.context.object
    floor.name = 'Backdrop'
    floor['preview'] = True
    floor.visible_diffuse = False
    mat = bpy.data.materials.new('Cornflower')
    floor.data.materials.append(mat)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    uv = nodes.new('ShaderNodeTexCoord')
    radius = nodes.new('ShaderNodeVectorMath')
    radius.operation = 'DISTANCE'
    radius.inputs[1].default_value = (.5,.5,0)
    gradient = nodes.new('ShaderNodeValToRGB')
    ramp = gradient.color_ramp
    ramp.elements[0].color = rgba('8de4fa')
    ramp.elements[1].position = .72
    ramp.elements[1].color = rgba('475cfa')
    ramp.elements.new(.42).color = rgba('629cfa')
    diffuse = nodes.new('ShaderNodeBsdfDiffuse')
    links.new(uv.outputs['Window'],radius.inputs[0])
    links.new(radius.outputs['Value'],gradient.inputs[0])
    links.new(gradient.outputs[0],diffuse.inputs[0])
    links.new(diffuse.outputs[0],nodes.get('Material Output').inputs[0])


def camera(name, frame, target, distance, angle, focal):
    tilt = radians(angle)
    pos = Vector(target) + Vector((0,-cos(tilt),sin(tilt)))*distance
    bpy.ops.object.camera_add(location=pos)
    cam = bpy.context.object
    cam.name = name
    cam.rotation_euler = (Vector(target)-pos).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = focal*36/1920
    cam.data.clip_end = 20000
    scene.timeline_markers.new(name,frame=frame).camera = cam
    return cam


def equipment():
    focal, angle = 2030, 24
    cam = camera('Equipment',1,(0,0,45),760,angle,focal)
    bpy.context.view_layer.update()

    def place(name, x, y, height, rotation=(0,0,0), pivot=(0,0,0)):
        obj = objects[name]
        obj.rotation_euler = tuple(map(radians,rotation))
        ray = cam.rotation_euler.to_matrix() @ Vector((x-960,540-y,-focal))
        point = cam.location + ray*((height-cam.location.z)/ray.z)
        obj.location = point - obj.rotation_euler.to_matrix() @ Vector(pivot)

    place('StrawDummy',640,692,0,(0,0,42))
    place('WoodenDummy',900,555,0,(0,0,3))
    for name,x,y,z,rotation in [
        ('Harvest',226,203,176,(-4,0,0)),('Raven',244,420,121,(-3,0,0)),
        ('Night',257,682,55,(0,0,0)),('Rice',1360,153,181,(-2,0,0)),
        ('Sun',1711,191,163,(-4,0,0)),('Ochre',1700,355,112,(-4,0,0)),
        ('Reed',1695,521,57,(-1,0,0))]:
        place('Kasa'+name,x,y,z,rotation,(0,0,177))
    for name,x,y in [('AshSword',1078,566),('BambooSword',1255,586),
                     ('AshScabbard',1154,566),('BambooScabbard',1333,576)]:
        place(name,x,y,0,(0,180,0),(0,0,120 if name.endswith('Sword') else 123))
    place('Fan',540,865,4,(-56,0,0))
    place('JumonjiYari',700,1028,6,(-81,0,-5),(0,0,-85))
    place('Kama',940,916,4,(-58,0,-4),(0,0,-22))
    place('Sai',1115,910,4,(-64,0,4),(0,0,-18))
    place('Arrow',1280,935,4,(31,0,4))
    place('Bow',1348,793,22,(-90,-90,0))
    bow = objects['Bow']
    bow.rotation_euler = (Matrix.Rotation(radians(14),3,'X') @ bow.rotation_euler.to_matrix()).to_euler()
    place('Naginata',1685,1000,6,(-84,0,-3),(0,0,-77))
    return cam


def instance(collection, root, source, pos, mirror=False):
    obj = objects[source].copy()
    collection.objects.link(obj)
    obj['preview'] = True
    obj.parent = root
    obj.location = pos
    obj.rotation_euler = (0,0,0)
    obj.scale.x = -1 if mirror else 1
    obj.hide_render = False
    return obj


def wardrobe():
    for collection in list(scene.collection.children):
        if collection.name.endswith(('kosode','hakama','Footwear')):
            collection.hide_render = True
            collection.hide_viewport = True
    for i,(name,coat,lower,angle) in enumerate([('Snow','Snow','Snow',11),
                                               ('Reed','Snow','Ink',-17),
                                               ('Indigo','Indigo','Ink',-48)]):
        outfit = group(name+' outfit')
        root = bpy.data.objects.new(name,None)
        outfit.objects.link(root)
        root.location = (1500+(i-1)*126,0,0)
        root.rotation_euler.z = radians(angle)
        body = int(name == 'Snow')
        instance(outfit,root,coat+f'Tunic{body}',(0,0,0))
        instance(outfit,root,lower+f'Obi{body}',(0,0,0))
        for j,s in enumerate((-1,1)):
            instance(outfit,root,lower+'Panel'+str(j),(0,-10,104))
            sleeve = instance(outfit,root,coat+'Sleeve',((18-body)*s,0,140),s<0)
            instance(outfit,sleeve,coat+'Cuff',(5,-2,-29))
            instance(outfit,root,'Tabi',(11*s,0,53),s<0)
            instance(outfit,root,'Zori',(11*s,0,11),s<0)
    return camera('Outfits',2,(1500,0,74),760,10,3900)


def fit():
    with bpy.data.libraries.load(str(here.parent/'Cyradil.blend')) as (src, dst):
        dst.objects = ['Face','Eyes','Hair0','Glove0','Thigh']
    for name in ('Snow','Reed','Indigo'):
        root = objects[name]
        outfit = root.users_collection[0]
        if name=='Reed':
            instance(outfit,root,'KasaReed',(0,0,0))
        for part in ('Face','Eyes','Hair0'):
            obj = instance(outfit,root,part,(0,0,0))
            if part=='Hair0':
                obj.color = rgba('321c18')
        for s in (-1,1):
            instance(outfit,root,'Thigh',(11*s,0,101),s<0)
            instance(outfit,root,'Glove0',((22 if name=='Snow' else 23)*s,-2,111),s<0)
    return camera('Fit',4,(1500,0,96),820,12,3220)

def closeup():
    group_shot = group('Bamboo detail')
    for name,y,z,angle,pivot in [('BambooSword',-6,73,117,46),
                                  ('BambooScabbard',6,63,149,71)]:
        obj = instance(group_shot,None,name,(0,0,0))
        obj.rotation_euler = (0,radians(angle),0)
        obj.location = Vector((3000,y,z)) - obj.rotation_euler.to_matrix() @ Vector((0,0,pivot))
    return camera('Bamboo',3,(3000,0,75),650,14,3980)
