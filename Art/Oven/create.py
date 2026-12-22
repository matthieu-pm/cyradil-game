"""Build The Buried Oven and the things to gather outdoors: blender -b --factory-startup -P Art/Oven/create.py [-- --preview]

The rooms are cut from a one-metre grid, entered from the south. Walls on the near side of a room stay low so the
camera can see over them.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from blocks import scene, box, mesh, pick, rand, verts, rgba
from export import save

voxels = here.parents[1]/'Content/Voxels'
folder, props = voxels/'Oven', voxels/'Props'
folder.mkdir(parents=True, exist_ok=True)
props.mkdir(parents=True, exist_ok=True)
random.seed(319)
brick = ['8f4a35', 'a75337', '7c4232', '96523b', '6d3a2e']
soot = ['3b2f2e', '463836', '332a2b', '51403a']
slab = ['77604f', '836b58', '6b5648', '8d7561']
clay = ['b5673f', 'c67a4a', 'a85a38', 'd08a58']
blue = ['7f9aa6', '8ca7b0', '738d9b']
glaze = ['2f7f86', '3a929a', '49a7a8']
iron = ['3b3f48', '4a4f5a', '2f333b']
fire = ['f4a036', 'ee5d26', 'ffc754']
oak = ['6b4231', '7d5039', '5b3928']
rows = []

# West, south, east and north edges of each room, in metres.
rooms = {'porch': (-6,-2,6,14), 'throat': (-3,14,3,23), 'hall': (-16,23,16,45), 'west': (-41,26,-23,43), 'westway': (-23,32,-16,37),
         'east': (23,26,41,43), 'eastway': (16,32,23,37), 'gateway': (-3,45,3,52), 'heart': (-15,52,15,78)}
floor = set()
for name, (a, b, c, d) in rooms.items():
    for x in range(a, c):
        for y in range(b, d):
            if name == 'heart' and math.hypot((x+.5)/15.4, (y+.5-65)/13.4) > 1:
                continue
            floor.add((x, y))


def spot(kind, name, x, y, tag=0, yaw=0, z=0):
    rows.append(f'{kind} {name} {y*100} {x*100} {z} {yaw} {tag}')


def barrier(x, y, w, d, h, z=0):
    collision.append(f'{y} {x} {z+h/2} {d/2} {w/2} {h/2}')


collision = []
for a, b, c, d in rooms.values():
    barrier((a+c)*50, (b+d)*50, (c-a)*100+200, (d-b)*100+200, 40, -40)


def near(x, y):
    return any((x+i, y+j) in floor for i in (-1, 0, 1) for j in (-1, 0, 1))


heat = {(x, y) for x, y in floor if (x in (-13, 12) and 25 <= y < 43) or (y > 53 and 10.2 < math.hypot(x+.5, y+.5-65) < 11.4 and abs(x+.5) > 4)}
for x, y in sorted(floor):
    if (x, y) in heat:
        box(x*100+50, y*100+50, -9, 100, 100, 6, pick(fire))
        for _ in range(2):
            box(x*100+rand(15,85), y*100+rand(15,85), -5, rand(24,44), rand(20,40), 4, pick(soot))
        continue
    big = (x+y*3) % 5
    box(x*100+50, y*100+50, -7, 97, 97, 14+(big == 2)*2, pick(slab if big else soot))
    if big == 1:
        box(x*100+rand(20,80), y*100+rand(20,80), 1, rand(20,46), rand(14,30), 3, pick(brick))
mesh('Floor')

walls = sorted((x, y) for x in range(-44, 44) for y in range(-5, 82) if (x, y) not in floor and near(x, y))
low = {(x, y) for x, y in walls if any((x+i, y+1) in floor for i in (-1, 0, 1)) and (x, y-1) not in floor}
for x, y in walls:
    top = 60 if (x, y) in low else 250
    n = max(1, top//50)
    for i in range(n):
        shift = 0 if i % 2 else 3
        box(x*100+50+shift-1, y*100+50-shift+1, (i+.5)*top/n, 101-shift, 101-shift, top/n-1.5, pick(brick if (x*7+y*5+i) % 6 else soot))
    box(x*100+50, y*100+50, top+5, 106, 106, 12, pick(soot))
    if top > 60 and (x*5+y*3) % 11 == 0:
        box(x*100+50, y*100+50, top+22, 70, 64, 26, pick(brick))
runs = {}
for x, y in walls:
    runs.setdefault(y, []).append(x)
for y, line in runs.items():
    start = last = line[0]
    for x in line[1:]+[999]:
        if x != last+1:
            barrier((start+last+1)*50, y*100+50, (last-start+1)*100, 100, 300)
            start = x
        last = x
mesh('Walls')


def pot(x, y, z, s, tints=clay, band=None):
    for h, r in ((.1,.6), (.32,.95), (.56,1), (.78,.74), (.94,.42), (1.04,.56)):
        box(x, y, z+h*s*1.5, r*s, r*s, s*.36, band if band and .5 < h < .6 else pick(tints))


def shelf(x, y, w=260):
    for z in (30, 95, 160):
        box(x, y, z, w, 62, 9, pick(oak))
        for i in range(int(w//62)):
            if random.random() < .8:
                pot(x-w/2+38+i*62, y, z+4, rand(26,38), pick([clay, clay, blue, glaze]))
    for k in (-1, 1):
        box(x+k*(w/2-5), y, 88, 11, 66, 176, oak[0])
    barrier(x, y, w, 70, 180)


def pillar(x, y):
    for i in range(6):
        box(x, y, 20+i*40, 118-(i % 2)*10, 118-(i % 2)*10, 39, pick(brick))
    box(x, y, 8, 146, 146, 20, pick(soot))
    box(x, y, 250, 140, 140, 18, pick(soot))
    for k in (-1, 1):
        box(x+k*30, y-62, 168, 18, 14, 30, iron[0])
        box(x+k*30, y-66, 190, 12, 12, 18, pick(fire))
    barrier(x, y, 120, 120, 250)


def furnace(x, y, bars):
    """A beehive furnace, its stamp pressed into the arch above the mouth."""
    for i, r in enumerate((1.16, 1.14, 1.06, .92, .72, .46)):
        n = 14
        for k in range(n):
            t = math.tau*(k+.5*(i % 2))/n
            a, b = math.cos(t)*r*150, math.sin(t)*r*130
            if b < -60 and abs(a) < 62 and i < 3:
                continue
            box(x+a, y+b, 25+i*48, r*72, r*72, 50, pick(brick))
    box(x, y-20, 330, 90, 90, 100, pick(brick))
    box(x, y-20, 385, 110, 110, 16, soot[0])
    box(x, y-20, 60, 130, 180, 110, soot[2])
    for k in (-1, 1):
        box(x+k*76, y-150, 74, 30, 46, 150, pick(slab))
    box(x, y-152, 160, 190, 50, 34, slab[1])
    for i in range(bars):
        box(x+(i-(bars-1)/2)*26, y-180, 161, 12, 9, 24, 'ffe2a0')
    for i in range(5):
        box(x-70+i*35, y-150, 10, 30, 60, 20, pick(soot))
    barrier(x, y-10, 330, 300, 300)
    spot('furnace', 'Furnace', x/100, y/100-1.7, bars)


furnace(3200, 3960, 1)
furnace(-3200, 3960, 2)
furnace(-900, 4220, 3)
for a, b in ((-700,3000), (700,3000), (-700,3700), (700,3700)):
    pillar(a, b)
for a in (-380, 380):
    shelf(a, 1310, 230)
for a in (-3850, -2600, 2600, 3850):
    shelf(a, 4210, 270)
shelf(900, 4410, 400)
# A drying floor in the west, glaze vats in the east.
for i in range(3):
    for j in range(2):
        x, y = -3750+i*330, 3000+j*330
        box(x, y, 26, 190, 120, 12, pick(oak))
        for k in range(3):
            pot(x-58+k*58, y, 32, rand(28,40), pick([clay, blue]))
        barrier(x, y, 190, 120, 80)
for i in range(3):
    x, y = 2750+i*400, 3130
    for k in range(10):
        t = math.tau*k/10
        box(x+math.cos(t)*95, y+math.sin(t)*85, 38, 64, 60, 76, pick(iron))
    box(x, y, 52, 160, 140, 26, glaze[i])
    barrier(x, y, 230, 210, 90)
for _ in range(90):
    x, y = random.choice(sorted(floor))
    if (x, y) in heat or 55 < y < 75 or abs(x) < 3:
        continue
    for _ in range(3):
        box(x*100+rand(0,99), y*100+rand(0,99), 6, rand(9,26), rand(8,22), rand(6,14), pick(clay+blue))
# Heart of the oven: a ring of saggars about the keeper's hearth.
for k in range(14):
    t = math.tau*(k+.5)/14
    x, y = math.cos(t)*1300, 6500+math.sin(t)*1100
    if y < 5650 and abs(x) < 420:
        continue
    pot(x, y, 0, rand(60,86), pick([clay, brick, glaze]), 'ffc573')
    barrier(x, y, 80, 80, 130)
for i, r in enumerate((250, 215, 180)):
    for k in range(18):
        t = math.tau*k/18
        box(math.cos(t)*r, 7300+math.sin(t)*r*.8, 14+i*22, 92, 82, 26, pick(brick+soot))
barrier(0, 7300, 520, 420, 80)
box(0, 7300, 62, 300, 240, 16, soot[2])
for _ in range(26):
    box(rand(-120,120), 7300+rand(-95,95), 76, rand(26,54), rand(24,50), rand(12,26), pick(fire))
for i in range(12):
    box(rand(-520,520), 60+rand(-60,980), 5, rand(30,70), rand(24,60), 5, pick(soot))
mesh('Fittings')

# Barred gate to the heart.
for i in range(9):
    box((i-4)*68, 4520, 125, 22, 24, 250, pick(iron))
for z in (40, 130, 220):
    box(0, 4506, z, 600, 16, 24, iron[2])
for k in (-1, 0, 1):
    box(k*170, 4490, 130, 60, 14, 60, 'c99a45')
    for i in range(k+2):
        box(k*170+(i-(k+1)/2)*14, 4480, 130, 7, 8, 34, soot[2])
mesh('Gate')

# Fire for a lit furnace mouth, about its spot.
for i in range(16):
    box(rand(-42,42), 60+rand(-60,40), rand(22,80), rand(22,40), rand(20,38), rand(26,50), pick(fire))
mesh('Fire')

for name, x, y, level in (('Claykin',-300,1700,5), ('Claykin',300,1950,5), ('Cinderling',-900,2700,6), ('Cinderling',950,2750,6), ('KilnCrab',0,3400,6),
                          ('Claykin',400,4050,7), ('Cinderling',2700,3560,7), ('Cinderling',3600,3500,7), ('KilnCrab',3200,2800,7),
                          ('Claykin',-2700,3650,7), ('Claykin',-3700,3700,7), ('Claykin',-3200,2800,7), ('OvenKeeper',0,6700,9)):
    spot('den', name, x/100, y/100, level)
spot('cache', 'Cache', 39.5, 27.5, 6)
spot('cache', 'Cache', -39.5, 27.5, 6)
spot('cache', 'Hoard', 0, 76.2, 9)
spot('gate', 'Gate', 0, 45.2)
for x, y, h in ((-4.5,10,150), (4.5,10,150), (-13,30,60), (12.5,30,60), (-13,40,60), (12.5,40,60), (-32,34,190), (32,34,190), (0,73,170),
                (-10.5,65,60), (10.5,65,60), (0,20,190)):
    spot('light', 'Fire', x, y, h)
(folder/'collision.txt').write_text('\n'.join(collision)+'\n')
(folder/'spots.txt').write_text('\n'.join(rows)+'\n')
interior = [o for o in scene.objects]
for o in interior:
    save(o, folder)

# Things to gather, each about its own foot.
goods = []


def prop(name):
    goods.append(mesh(name))


for i in range(9):
    t = i*2.4
    box(math.cos(t)*26, math.sin(t)*24, 10+(i % 3)*7, rand(30,46), rand(26,40), 24, pick(blue))
box(0, 0, 32, 34, 30, 20, '9db7bf')
prop('Clay')
for i in range(8):
    t = i*2.4
    box(math.cos(t)*24, math.sin(t)*22, 14+(i % 3)*9, rand(28,42), rand(26,38), 30, pick(['6b6662', '7a746d', '5d5856']))
for i in range(9):
    box(rand(-32,32), rand(-34,20), rand(18,50), 11, 11, 11, pick(['c98a4a', 'e0a55c', 'b8743c']))
prop('Ore')
for i in range(13):
    t = i*2.4
    x, y, h = math.cos(t)*(8+i*2), math.sin(t)*(8+i*2), rand(26,48)
    box(x, y, h/2, 5, 5, h, '5f8a3f')
    box(x, y, h+3, 12, 12, 9, pick(['b48ad8', '8f6fd0', 'f0e6ff']))
    box(x+6, y, h*.5, 13, 5, 5, '79a34f')
prop('Herbs')
for i in range(7):
    t = i*2.4
    h = rand(24,56)
    box(math.cos(t)*20, math.sin(t)*18, h/2, 17, 17, h, pick(['f0e6c8', 'fbf3d8', 'e4d5ae']))
    box(math.cos(t)*20, math.sin(t)*18, h+4, 4, 4, 9, 'ffc754')
box(0, 0, 4, 78, 66, 9, 'e4d5ae')
prop('Wax')
for i, (x, y, z) in enumerate(((-26,0,17), (12,4,17), (-7,2,46))):
    for k in range(5):
        box(x, y-52+k*26, z, 32, 27, 30, pick(oak))
    box(x, y-67, z, 24, 4, 23, 'd8b07a')
prop('Wood')
box(0, 0, 22, 56, 50, 44, 'd9a441')
box(0, 0, 52, 46, 42, 18, 'e6b855')
box(0, 0, 66, 30, 28, 12, 'f0cb6b')
box(0, -26, 22, 18, 5, 15, '4a3320')
for i in range(5):
    box(rand(-40,40), rand(-40,20), rand(50,86), 5, 5, 5, 'ffd95c')
prop('Honey')
for i in range(17):
    t = i*2.4
    box(math.cos(t)*24, math.sin(t)*22, 18+(i % 4)*10, 24, 22, 20, pick(['4f7a38', '5f8a3f', '436b33']))
for i in range(13):
    t = i*2.1
    box(math.cos(t)*33, math.sin(t)*30, 20+(i % 4)*11, 10, 10, 10, pick(['a3264f', '7d1f56', 'c43d62']))
prop('Berries')


def chest(open_lid):
    box(0, 0, 24, 84, 54, 48, oak[1])
    for k in (-1, 0, 1):
        box(k*34, 0, 24, 9, 58, 50, 'b98a3c')
    if open_lid:
        box(0, 26, 72, 86, 12, 50, oak[0])
        box(0, 0, 48, 74, 44, 4, '241b1c')
    else:
        box(0, 0, 58, 86, 56, 22, oak[0])
        for k in (-1, 0, 1):
            box(k*34, 0, 59, 10, 59, 23, 'c99a45')
        box(0, -30, 46, 15, 7, 18, 'ffe08a')


chest(False)
prop('Chest')
chest(True)
prop('ChestOpen')
# A swallow in flight, for the pit.
box(0, 0, 0, 9, 26, 8, '27324f')
box(0, -14, 2, 9, 9, 8, '33426a')
box(0, -15, -3, 7, 6, 4, 'c4623c')
box(0, 2, -4, 7, 18, 3, 'f0e6d2')
for k in (-1, 1):
    box(k*13, 0, 3, 18, 12, 3, '27324f')
    box(k*27, 5, 5, 14, 8, 3, '1d2640')
    box(k*4, 20, 0, 3, 18, 3, '1d2640')
prop('Swallow')
# Trophies, drawn as pack icons.
for i in range(7):
    box(i*3-9, 0, 6+i*8, 17-i*2, 17-i*2, 11, pick(['f3e8cf', 'e4d5ae']))
box(-10, 0, 0, 22, 22, 9, '6b4231')
prop('BoarTusk')
for k in (-1, 0, 1):
    for i in range(4):
        box(k*13, -26+i*18, 10+(k == 0)*12, 13, 18, 13, pick(['4a3032', '5b3a3c', '6b4547']))
    box(k*13, -10, 20+(k == 0)*12, 5, 5, 11, 'd9c79a')
prop('Briarwood')
for i in range(5):
    r = 30-i*5
    for k in range(9):
        t = math.tau*k/9
        box(math.cos(t)*r, math.sin(t)*r, 6+i*9, 21-i*2, 21-i*2, 11, pick(clay))
prop('CrabShell')
for i in range(8):
    t = math.pi*i/7
    box(math.cos(t)*26, 0, 8+math.sin(t)*34, 15, 15, 15, pick(glaze))
for k in (-1, 1):
    box(k*26, 0, 4, 19, 19, 8, 'ffc573')
prop('GlazedHandle')
for i, (x, z, w) in enumerate(((0,8,44), (-9,24,26), (12,23,20), (0,38,14))):
    box(x, 0, z, w, 26, 15, clay[i])
prop('FiredClay')
for x, z, w in ((0,10,30), (0,24,46), (0,38,38), (-12,50,15), (12,50,15)):
    box(x, 0, z, w, 24, 15, pick(['c9b483', 'bda676', 'b09a6c']))
box(0, -13, 28, 15, 5, 17, 'ffc573')
prop('GolemHeart')
for x, z, w in ((0,8,24), (0,22,36), (0,36,28), (4,49,16), (6,60,8)):
    box(x, 0, z, w, 22, 14, pick(fire))
box(0, -12, 20, 15, 4, 15, 'fff1b8')
prop('CinderHeart')
box(0, 0, 5, 54, 50, 9, 'e6ebee')
for x, y in ((-30,-24), (30,-24), (-30,24), (30,24)):
    box(x, y, 4, 19, 19, 7, 'd3dbe0')
box(0, 30, 5, 17, 17, 8, 'f5f8f9')
box(0, 0, 11, 13, 38, 4, 'aab6bd')
prop('WhitePelt')
box(0, 0, 36, 9, 9, 72, iron[0])
box(0, 0, 4, 15, 15, 10, oak[0])
box(0, -3, 74, 46, 9, 36, iron[1])
for k in (-1, 0, 1):
    box(k*12, -9, 74, 7, 5, 24, 'ffc754')
prop('KeeperBrand')
for o in goods:
    save(o, props)
print('Oven', len(floor), 'm2,', len(collision), 'barriers,', len(goods), 'props')

if '--preview' in sys.argv:
    bpy.context.preferences.filepaths.save_version = 0
    ink = bpy.data.worlds.new('Dark')
    ink.color = (.16, .13, .13)
    scene.world = ink
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 2.2
    sun.rotation_euler = (.55, -.4, -.3)
    scene.collection.objects.link(sun)
    for i, o in enumerate(goods):
        o.location = (-520+i*140, -900, 0)
    for o in interior:
        if o.name == 'Fire':
            o.location = (3200, 3790, 0)
    camera = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 9300
    camera.data.clip_end = 60000
    aim = Vector((0, 3500, 0))
    camera.location = aim+Vector((0, -9000*math.cos(math.radians(49)), 9000*math.sin(math.radians(49))))
    camera.rotation_euler = (math.radians(41), 0, 0)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.render.resolution_x, scene.render.resolution_y = 1500, 1180
    scene.render.filepath = str(here/'Oven.png')
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Oven.blend'), compress=True)
