import bpy
from pathlib import Path
from mathutils import Vector

scene = bpy.context.scene
here = Path(__file__).resolve().parent
camera = scene.camera


def view(pos, target):
    camera.location = pos
    camera.rotation_euler = (Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()


for label in ('Hall', 'Hero'):
    if label == 'Hero':
        view((160, -814, 180), (0, -240, 98))
    scene.render.filepath = str(here / (label + '.png'))
    bpy.ops.render.render(write_still=True)
for name in ['Hood0','Cape0','Train0','Panel00','Panel01','Tunic00','Weapon4','PreviewString','Ears']:
    bpy.data.objects[name].hide_render = True
for name in ['Hood1','Cape1','Train1','Panel10','Panel11','Tunic10','Weapon0','Beard']:
    bpy.data.objects[name].hide_render = False
for name in ['Beard','Hair0']:
    bpy.data.objects[name].color = (.88,.69,.46,1.0)
view((-120,-869,173),(0,-240,111))
scene.render.filepath = str(here / 'Sage.png')
bpy.ops.render.render(write_still=True)
