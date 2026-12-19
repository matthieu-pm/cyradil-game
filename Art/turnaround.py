import bpy
import math
from pathlib import Path
from mathutils import Vector, Matrix

scene = bpy.context.scene
here = Path(__file__).resolve().parent
pieces = []
for obj in list(scene.objects):
    if obj.type=='LIGHT' or obj.name in {'Hall','Dummy'}:
        obj.hide_render = True
    elif obj.type=='MESH' and not obj.hide_render:
        pieces.append((obj,obj.matrix_world.copy()))

for i, angle in enumerate([18,90,198]):
    pose = Matrix.Translation(((i-1)*127,0,0)) @ Matrix.Rotation(math.radians(angle),4,'Z') @ Matrix.Translation((0,240,0))
    for obj,world in pieces:
        instance = obj if i==0 else obj.copy()
        if i:
            scene.collection.objects.link(instance)
        instance.matrix_world = pose @ world

bpy.ops.mesh.primitive_plane_add(size=9000, location=(0,0,-.2))
floor=bpy.context.object
mat=bpy.data.materials.new('Studio')
mat.diffuse_color=(.93,.98,1,1)
floor.data.materials.append(mat)
scene.world.color=(.25,.27,.34)
scene.view_settings.look = 'AgX - High Contrast'
bpy.ops.mesh.primitive_plane_add(size=2000, location=(0,140,200), rotation=(math.pi/2,0,0))
wall = bpy.context.object
backdrop = bpy.data.materials.new('Paper')
backdrop.use_nodes=True
bsdf = backdrop.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Emission Color'].default_value=(.94,.97,1,1)
bsdf.inputs['Emission Strength'].default_value=9
wall.data.materials.append(backdrop)
wall.visible_diffuse=False
wall.visible_glossy=False
wall.visible_shadow=False
for pos,energy,color,size in [((240,-290,340),2500,(1,.84,.59),195),
                              ((-170,80,260),1900,(.58,.85,1),145),
                              ((0,200,380),3300,(1,.99,.92),250)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    lamp=bpy.context.object
    lamp.data.energy=energy*3100
    lamp.data.size=size
    lamp.data.color=color
    lamp.rotation_euler=(Vector((0,0,105))-lamp.location).to_track_quat('-Z','Y').to_euler()
camera=scene.camera
camera.data.type='ORTHO'
camera.data.ortho_scale=399
camera.location=(0,-920,135)
camera.rotation_euler=(Vector((0,0,99))-camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=1800
scene.render.resolution_y=1100
scene.cycles.samples=8
scene.render.filepath=str(here/'Turnaround.png')
bpy.ops.render.render(write_still=True)
