"""Build the editable Blender asset library, with one collection per theme."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import themes
from themes import kit, here

themes.build()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'Dungeon kits'
scene.world = bpy.data.worlds.new('Dusk')
scene.world.color = (.03,.04,.07)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.render.resolution_x = 2400
scene.render.resolution_y = 1500
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'


def pigment(name,emission):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    color = nodes.new('ShaderNodeVertexColor')
    color.layer_name = 'Pigment'
    shader = nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value = .82
    material.node_tree.links.new(color.outputs[0],shader.inputs['Base Color'])
    if emission:
        material.node_tree.links.new(color.outputs[0],shader.inputs['Emission Color'])
        shader.inputs['Emission Strength'].default_value = 6
    return material


paint = pigment('Pigment',False)
glow = pigment('Fire',True)
roles = [
    ('Wall0',3.6), ('Wall1',3.6), ('Wall2',3.6), ('Pier',1.6), ('Arch',3.6),
    ('Prop0',3.1), ('Prop1',2), ('Prop2',2), ('Beacon',1.6), ('Glow',0),
    ('Floor0',1.9), ('Floor1',1.9), ('Floor2',1.9), ('Stairs',3.6),
    ('Bridge',3.6), ('Rail',3.6), ('PitRim',4), ('Foundation',3.6),
]
assert {theme+role for theme in themes.palettes for role,_ in roles}==set(kit.models)
for row,theme in enumerate(themes.palettes):
    group = bpy.data.collections.new(theme)
    scene.collection.children.link(group)
    x = -sum(width for _,width in roles)/2
    for role,width in roles:
        name = theme+role
        vertices,faces,colors = [],[],[]
        for part in kit.models[name]:
            n = len(vertices)
            vertices.extend(tuple(v/100 for v in xyz) for xyz in kit.corners(part))
            faces.extend(tuple(n+i for i in f) for f in kit.faces)
            colors.extend((*kit.linear(part[-1]),1.)*24)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',colors)
        mesh.materials.append(glow if role=='Glow' else paint)
        obj = bpy.data.objects.new(name,mesh)
        group.objects.link(obj)
        if width: center = x+width/2
        obj.location = (center, (2-row)*8, 0)
        obj.asset_mark()
        x += width

for x,y,tint in [(-14,-14,'ffe7c0'),(12,6,'c8e4ff'),(-16,17,'fff3d4'),(14,-18,'ffdfbb')]:
    data = bpy.data.lights.new('Softbox','AREA')
    data.energy = 9800
    data.size = 23
    data.color = kit.linear(tint)
    lamp = bpy.data.objects.new('Softbox',data)
    scene.collection.objects.link(lamp)
    lamp.location = (x,y,18)

data = bpy.data.cameras.new('Library')
data.type = 'ORTHO'
data.ortho_scale = 61
camera = bpy.data.objects.new('Library',data)
scene.collection.objects.link(camera)
camera.location = Vector((1,-48,42))
camera.rotation_euler = (-camera.location).to_track_quat('-Z','Y').to_euler()
camera.location.z -= 3.6
scene.camera = camera
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective = 'CAMERA'
        area.spaces.active.shading.color_type = 'VERTEX'
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Themes.blend'),compress=True)
if '--' in sys.argv and 'Kit' in sys.argv:
    scene.render.filepath = str(here/'Kit.png')
    bpy.ops.render.render(write_still=True)
