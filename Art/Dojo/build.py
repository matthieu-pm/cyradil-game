import sys
from pathlib import Path

import bpy

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here),str(here.parent)]
from export import export

folder = here.parents[1] / 'Content/Voxels/Dojo'


def write_meshes(scene):
    export(scene, folder)
    (folder/'collision.txt').unlink()


if bpy.context.scene.name == 'Dojo':
    write_meshes(bpy.context.scene)
else:
    import clothing
    import hats
    import gear
    import studio
    from model import scene

    scene.name = 'Dojo'
    gear.build()
    hats.build()
    clothing.build()
    write_meshes(scene)
    studio.lighting()
    equipment = studio.equipment()
    outfits = studio.wardrobe()
    bamboo = studio.closeup()
    scene.frame_end = 3
    scene.frame_set(1)
    scene.camera = equipment
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.clip_end = 20000
            view.region_3d.view_perspective = 'CAMERA'
            view.overlay.show_overlays = False
            view.shading.color_type = 'VERTEX'
    bpy.ops.object.select_all(action='DESELECT')
    if '--draft' not in sys.argv:
        bpy.ops.wm.save_as_mainfile(filepath=str(here/'Dojo.blend'),compress=True)
    else:
        scene.cycles.samples = 3
        scene.render.resolution_percentage = 60
    if '--preview' in sys.argv:
        for i in range(1,5):
            cam = (equipment,outfits,bamboo)[i-1] if i<4 else studio.fit()
            scene.frame_set(i)
            scene.camera = cam
            scene.render.filepath = str(here/(cam.name+'.png'))
            bpy.ops.render.render(write_still=True)
