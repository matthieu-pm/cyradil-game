import bpy
import math
import random
import sys
from pathlib import Path
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from export import export

from blocks import (scene, mat, nodes, paint, bsdf, rgba, verts, faces, colors,
                    box, mesh, block, light, crest, pick, rand, oak, slate, stone,
                    dark, iron, gold, brass, teal, jade, wine, moss)


def candles(x, y, z):
    for i, h in enumerate([20, 33, 14]):
        a, b = x+i*12-12, y+5*(i%2)
        box(a, b, z+h/2, 9, 9, h, 'edc89b')
        box(a, b, z+h+5, 6, 6, 10, 'fff190')
    light((x, y-15, z+55), 'ffac52', 120, 25)


def hall():
    box(0, 0, -49, 2070, 1660, 78, '252130')
    block(0, 0, 2000, 1600, -40)
    for j in range(32):
        for i in range(-10, 11):
            a = max(-1000, i*100-50*(j%2))
            b = min(1000, i*100+100-50*(j%2))
            if b > a:
                box((a+b)/2, j*50-775, -5, b-a-1, 49, 10, pick(slate))
    for j in range(63):
        y = 425-j*18
        if j in (20, 21, 46, 47):
            continue
        w = 300-rand(0, 3)*12 if j in (0, 19, 22, 45, 48, 62) else 300
        box(0, y, 1, w, 18, 2, pick(['85323f', '772e40', '8e3744']))
        for s in (-1, 1):
            box(s*(w/2-18), y, 2.2, 7, 18, 1, brass)
            if j%4 == 0:
                box(s*(w/2-34), y, 2.2, 12, 12, 1, gold)
            if j%12 != 6 or s == 1: box(s*abs(j%12-6)*14, y, 2.2, 14, 18, 1, 'b65349')
    for s in (-1, 1):
        block(1015*s, 0, 60, 1640)
        block(0, 815*s, 2040, 60)
        for i in range(20):
            y = i*80-760
            for j in range(2+max(0, (i-5)//2)):
                box(s*1010, y, 26+j*52, 65, 79, 51, pick(slate))
            if i%5 == 4:
                box(s*985, y, 160, 74, 80, 320, dark)
        for j in range(5):
            box(1000*s, 50, 20+j*38, 65, 120, 37, pick(stone))
    for j in range(14):
        for i in range(-13, 14):
            box(i*80+40*(j%2), 820, j*44+22, 79, 74, 43, pick(slate))
    for x in range(-900, 901, 300):
        box(x, 756, 305, 62, 70, 610, dark)
        box(x, 718, 305, 34, 9, 610, oak[0])
        for z, w in [(30, 104), (80, 88), (110, 75), (485, 80), (530, 100)]:
            box(x, 750, z, w, w, 39, pick(stone))
        block(x, 740, 98, 91)
        for i in range(5):
            for s in (-1, 1):
                box(x+s*(40+i*22), 749, 442+i*22, 24, 50, 52, oak[0])
    for z in [154, 575]:
        box(0, 754, z, 2070, 51, 52, dark)
    for x in [-750, -450, 450, 750]:
        for i in range(-3, 4):
            h = 225+25*(3-abs(i))
            box(x+i*21, 773, 200+h/2, 22, 25, h+38, '282b42')
            box(x+i*21, 759, 200+h/2, 20, 9, h, pick(['77c2c7', '5293b0', '88beba']))
        box(x, 745, 334, 13, 20, 289, iron)
        for z in [186, 300, 410]:
            box(x, 743, z, 166, 25, 16, iron)
        box(x, 739, 185, 202, 68, 23, stone[1])
        light((x, 669, 380), '82cfff', 540, 80)
    for x in [-149, 149]:
        for i in range(-5, 6):
            h = 280+16*(5-abs(i))-rand(0, 3)*13
            box(x+i*16, 681, 540-h/2, 16, 8, h, teal if abs(i)<5 else brass)
        box(x, 682, 540, 209, 20, 14, gold)
        crest(x, 674, 390, 16)
    for s in [-1, 1]:
        for x, y in [(570*s, 552), (781*s, -80)]:
            block(x, y, 281, 107, 100)
            for i in range(4):
                box(x, y-39+i*26, 90, 280, 25, 14, pick(oak))
            for a in [-113, 113]:
                for b in [-33, 33]:
                    box(x+a, y+b, 44, 21, 21, 88, dark)
            candles(x+63, y, 97)
            for i in range(4):
                box(x-68+rand(-6, 6), y, 102+i*10, 36, 44, 10, pick([wine, teal, brass]))
        x, y = 754*s, -590
        block(x, y, 350, 187, 120)
        for offset in range(-120, 121, 120):
            a = x+offset
            for z in [52, 155][:2 if offset == 0 else 1]:
                box(a, y, z, 110, 111, 102, dark)
                for i in range(-2, 3):
                    box(a+i*19, y-56, z, 18, 8, 92, pick(oak))
                    box(a+i*19, y-62, z+i*18, 21, 6, 17, brass)
                for h in [-43, 43]:
                    box(a, y, z+h, 114, 122, 13, pick(oak))
        for y in [306, -408]:
            x = s*645
            block(x, y, 100, 100)
            for h, w in [(25, 110), (60, 90), (100, 69)]:
                box(x, y, h, w, w, 45, pick(stone))
            box(x, y, 144, 75, 75, 44, dark)
            candles(x, y, 166)
        for i in range(24):
            x = rand(360, 960)*s
            for j in range(rand(2, 16)):
                box(x+rand(-12, 12), 691, 601-15*j, 18, 16, 19, pick(moss))
    for _ in range(130):
        x, y = rand(-950, 950), rand(-770, 749)
        if abs(x) > 176:
            box(x, y, 3, rand(7, 31), rand(8, 26), rand(6, 15), pick(stone+oak))
    for _ in range(25):
        x, y = rand(-920, 920), rand(-680, 730)
        if abs(x) > 180:
            for i in range(rand(5, 19)):
                box(x+rand(-40, 40), y+rand(-40, 40), 4, 16, 16, rand(9, 22), pick(moss))
    for i in range(9):
        box(-445+i*17, 100+i*16, 5, 74, 17, 10, pick(oak))
    mesh('Hall')
    block(320, 130, 93, 73)
    box(0, 0, 12, 98, 75, 24, dark)
    box(0, 0, 101, 19, 19, 165, oak[2])
    box(0, 0, 135, 174, 15, 17, oak[2])
    for x in [-66, 66]:
        box(x, 0, 136, 27, 38, 39, brass)
    box(0, 0, 117, 84, 55, 85, 'df9950')
    box(0, 0, 181, 50, 50, 49, 'ffc278')
    for x in [-11, 11]:
        box(x, -25, 183, 8, 4, 11, dark)
    for i in range(4):
        r = 72-18*i
        box(0, -30-i*3, 117, r, 5, r, [wine, 'fff4bd'][i%2])
    mesh('Dummy', (320, 130, 0))


hall()
box(0, 0, 0, 14, 14, 14, "ffffff")
mesh("Spark", hidden=True)
exec((here / 'hero.py').read_text())
export(scene, here.parent / 'Content/Voxels')
scene.world = bpy.data.worlds.new('Dusk')
scene.world.color = (0.32, 0.38, 0.54)
sun = bpy.data.lights.new('Sun', 'SUN')
sun.energy = 2.4
sun.angle = 0.18
ob = bpy.data.objects.new('Sun', sun)
scene.collection.objects.link(ob)
ob.rotation_euler = (0.42, -0.5, 0.2)
camera = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.clip_end = 10000
camera.data.lens = 47
scene.render.engine = 'CYCLES'
scene.cycles.samples = 8
scene.render.resolution_x = 1440
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100


def view(pos, target):
    camera.location = pos
    camera.rotation_euler = (Vector(target)-camera.location).to_track_quat('-Z', 'Y').to_euler()


view((0, -1610, 1560), (0, 60, 90))
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.clip_end = 10000
        area.spaces.active.region_3d.view_perspective = 'CAMERA'
        area.spaces.active.shading.color_type = 'VERTEX'
bpy.ops.wm.save_as_mainfile(filepath=str(here / 'Cyradil.blend'), compress=True)
if '--preview' in sys.argv:
    exec((here / 'preview.py').read_text())
