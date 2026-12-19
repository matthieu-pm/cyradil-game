import sys
from pathlib import Path
import bpy
from math import radians
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import kit
import level

level.build()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=6
devices=bpy.context.preferences.addons['cycles'].preferences
if sys.platform=='darwin':
    devices.compute_device_type='METAL'
    devices.refresh_devices()
    if any(d.type=='METAL' for d in devices.devices):
        for d in devices.devices: d.use=d.type=='METAL'
        scene.cycles.device='GPU'
scene.cycles.max_bounces=4
scene.cycles.use_denoising=True
scene.render.resolution_x=2400
scene.render.resolution_y=1440
scene.world=bpy.data.worlds.new('Midnight')
scene.world.color=(.067,.075,.14)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-1.05
scene.render.film_transparent=False

paint=bpy.data.materials.new('Pigment')
paint.use_nodes=True
nodes=paint.node_tree.nodes
bsdf=nodes.get('Principled BSDF')
bsdf.inputs['Roughness'].default_value=.82
bsdf.inputs['Specular IOR Level'].default_value=.18
color=nodes.new('ShaderNodeVertexColor')
color.layer_name='Pigment'
paint.node_tree.links.new(color.outputs[0],bsdf.inputs['Base Color'])
glow=paint.copy()
glow.name='Ember'
bsdf=glow.node_tree.nodes.get('Principled BSDF')
glow.node_tree.links.new(glow.node_tree.nodes.get(color.name).outputs[0],bsdf.inputs['Emission Color'])
bsdf.inputs['Emission Strength'].default_value=10

for name,parts in kit.models.items():
    verts,faces,colors=[],[],[]
    for part in parts:
        n=len(verts)
        verts.extend(tuple(v/100 for v in xyz) for xyz in kit.corners(part))
        faces.extend(tuple(n+i for i in f) for f in kit.faces)
        colors.extend((*kit.linear(part[-1]),1.)*24)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',colors)
    mesh.materials.append(glow if name=='Flame' else paint)
    mesh.use_fake_user=True
    mesh.asset_mark()

def add(name,data,pos):
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location=pos
    return obj

for name,x,y,z,a,s,kind in kit.instances:
    obj=add(name,bpy.data.meshes[name],(x/100,y/100,z/100))
    obj.rotation_euler.z=radians(a)
    obj.scale=(s,s,s)
    obj['Action']=kind

for x,y,z,p,r,c in kit.lights:
    data=bpy.data.lights.new('Torch','POINT')
    data.energy=p*.56
    data.color=kit.linear(c)
    data.shadow_soft_size=.32
    add('Torch',data,(x/100,y/100,z/100))

for pos,power,size,tint in [((0,-7,11),1700,8,'b5cfff'),((0,8,12),1200,8,'ffdeca'),
                            ((22,7,9),2200,10,'ffddba'),((-23,7,10),2000,9,'a2c2ff'),
                            ((-23,-11,11),1750,8,'9fc5ff')]:
    data=bpy.data.lights.new('Skylight','AREA')
    data.energy=power*.46
    data.color=kit.linear(tint)
    data.shape='DISK'
    data.size=size
    add('Skylight',data,pos)

def camera(name,pos,target,lens,ortho=False):
    cam=add(name,bpy.data.cameras.new(name),pos)
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    if ortho:
        cam.data.type='ORTHO'
        cam.data.ortho_scale=lens
    else: cam.data.lens=lens
    return cam

scene.camera=camera('Causeway',(0,-22.3,9.8),(0,.2,1.45),30)
camera('Overview',(13,-54,56),(0,-.7,.3),74,True)
camera('Treasury',(-3.9,0.65,5.8),(0,7.6,1.35),36)
camera('Quarters',(14,-7,15),(22.5,7,1),22,True)
camera('Prison',(-15,-8,15),(-22.5,7,1),22,True)
camera('Garden',(-14,-26,14),(-22.5,-12,1),23,True)
camera('Armory',(14,-26,14),(22.5,-12,1),23,True)
scene.use_nodes=True
tree=bpy.data.node_groups.new('Torchlight','CompositorNodeTree')
scene.compositing_node_group=tree
tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
layers=tree.nodes.new('CompositorNodeRLayers')
flare=tree.nodes.new('CompositorNodeGlare')
flare.inputs['Type'].default_value='Fog Glow'
flare.inputs['Quality'].default_value='High'
tree.links.new(layers.outputs['Image'],flare.inputs['Image'])
tree.links.new(flare.outputs['Image'],tree.nodes.new('NodeGroupOutput').inputs['Image'])
bpy.ops.wm.save_as_mainfile(filepath=str(kit.here/'Dungeon.blend'),compress=True)
for name in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []:
    scene.camera=bpy.data.objects[name]
    scene.render.resolution_percentage=90 if name in ('Causeway','Overview') else 65
    scene.view_settings.exposure=-1.05 if name in ('Causeway','Treasury') else -.3
    scene.render.filepath=str(kit.here/(name+'.png'))
    bpy.ops.render.render(write_still=True)
