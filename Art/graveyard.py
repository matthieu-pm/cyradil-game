"""The guild's graveyard on Briarwell's east bank: the yard, and a stone for every calling. Stones and gate marks face south.

blender -b --factory-startup --python-exit-code 1 -P Art/graveyard.py [-- sheet.png]
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from blocks import scene, box, mesh, block, pick, rand, verts, iron, brass, gold, teal, wine, dark
from export import save

rock = ['737375','8d897d','999182','817d76']
stone = ['998f7d','bfb399','b6a387','918982','ada18d']
pale = ['c4bfb4','d0cabd','b9b4aa','c9c2b2']
slate = ['5b6070','676c7d','565a69','70758a']
leaf = ['54813b','799647','95aa4c','6b943d']
yew = ['2f5a3d','38684a','274d36','437552']
turf = ['6b8f3f','7a9d48','61853a','86a552']
soil = ['7d5c3d','8a6746','715236']
oak = ['7a5234','87603d','6c472d']
petals = ['f3e7c2','e8b34b','d9727f','b9a2dd','f0f0e6']
OUT = here.parent/'Content/Voxels/Graves'
models = []


def part(name):
    models.append(mesh(name, hidden=True))
    return models[-1]


def turn(start, x, y, yaw=0., pitch=0., roll=0.):
    """Leans everything drawn since start about a point on the ground."""
    from mathutils import Euler
    m = Euler((math.radians(pitch), math.radians(roll), math.radians(yaw))).to_matrix()
    for i in range(start, len(verts)):
        v = m @ (Vector(verts[i])-Vector((x,y,0)))
        verts[i] = (v.x+x, v.y+y, v.z)


def slab(rows, unit, depth, shades, z=0, y=0, ink=None, x=0):
    """A stone cut to the shape of the rows, top row first. Digits and letters pick from ink and stand proud of the face."""
    tall = len(rows)
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c in '. ':
                continue
            px, pz = x+(i-(len(row)-1)/2)*unit, z+(tall-1-j+.5)*unit
            box(px, y, pz, unit, depth, unit, pick(shades))
            if ink and c in ink:
                box(px, y-depth/2-1.2, pz, unit*.92, 3, unit*.92, ink[c])


def footing(w, d, shades, h=9):
    for k in (-1, 0, 1):
        box(k*w/3, 0, h/2, w/3+.4, d, h-rand(0,2), pick(shades))


def tufts(n, w, d):
    for _ in range(n):
        x, y = rand(-w,w), -rand(4,d)
        box(x, y, 5, 4, 4, rand(7,13), pick(leaf))


# Each calling has an old form and a newer one.
SWORD = ['..aaa..','.aagaa.','aaagaaa','aaagaaa','aaagaaa','aaagaaa','aagggaa','aaabaaa','aaabaaa','aaaaaaa','aaaaaaa']
STAR = ['...a...','..aga..','.agaga.','..aga..','.aagaa.','aaaaaaa','aagagaa','aaagaaa','aaaaaaa','aaaaaaa','aaaaaaa']
SUN = ['.aaaaa.','aagagaa','agaaaga','aaagaaa','agaaaga','aagagaa','aaaaaaa','aagggaa','aaaaaaa','aagggaa','aaaaaaa']
MOON = ['.aaaaa.','aaaggaa','aaggaaa','aaggaaa','aaaggaa','aaaaaaa','aaagaaa','aaagaaa','aagggaa','aaabaaa','aaaaaaa']
ARROW = ['.aaaaa.','aaagaaa','aagggaa','agagaga','aaagaaa','aaagaaa','aaagaaa','aagagaa','aagagaa','aaaaaaa','aaaaaaa']


def stones():
    ink = {'g': gold, 'b': brass}
    # Mage: a pointed slate with a star, and an open book on a lectern.
    footing(78, 26, rock)
    slab(STAR, 9, 14, slate, 6, 0, {'g': 'c9b6ff'})
    tufts(7, 36, 22)
    part('Stone0_0')
    footing(80, 34, rock)
    slab(['aaa','aaa','aaa','aaa'], 13, 24, stone, 6)
    for s in (-1, 1):
        for i in range(5):
            for j in range(5):
                box(s*(5+i*8), -8+j*7, 66+j*4-(i-2)**2*.5, 8.2, 7.2, 8, pick(pale))
                if 0 < i < 4 and j % 2:
                    box(s*(5+i*8), -9+j*7, 71+j*4-(i-2)**2*.5, 6, 2, 2, '6d5fae')
    box(0, 6, 76, 3, 36, 4, wine)
    part('Stone0_1')

    # Warrior: a sword cut into a broad stone, and a blade left standing in a cairn.
    footing(86, 28, rock)
    slab(SWORD, 9.5, 17, stone, 6, 0, {'g': 'e6e2d8', 'b': brass})
    tufts(6, 38, 22)
    part('Stone1_0')
    for z, r, n in ((8,40,9),(22,29,7),(35,17,5)):
        for k in range(n):
            t = k*2*math.pi/n+z
            box(r*math.cos(t), r*.62*math.sin(t), z, rand(20,27), rand(17,23), rand(15,19), pick(rock))
    box(0, 0, 20, 34, 24, 38, pick(rock))
    box(0, 0, 78, 10, 5, 84, 'bfc4cc')
    box(0, -2.6, 78, 3, 2, 80, 'e8ecf0')
    box(0, 0, 121, 40, 9, 7, brass)
    for s in (-1, 1):
        box(s*21, 0, 123, 6, 10, 10, gold)
    box(0, 0, 135, 8, 8, 22, '5a3527')
    box(0, 0, 149, 13, 12, 10, gold)
    box(9, -5, 104, 14, 3, 30, wine)
    box(13, -5, 84, 9, 3, 16, wine)
    part('Stone1_1')

    # Priest: a ringed cross, and a lantern pillar that is always lit.
    footing(74, 32, rock, 12)
    box(0, 0, 18, 46, 25, 13, pick(pale))
    for k in range(9):
        box(0, 0, 29+k*10, 16, 14, 10, pick(pale))
    for k in (-3, -2, -1, 1, 2, 3):
        box(k*10, 0, 88, 10, 14, 15, pick(pale))
    for k in range(16):
        t = (k+.5)*math.pi/8
        box(24*math.cos(t), 0, 88+24*math.sin(t), 9, 9, 9, pick(stone))
    box(0, -8, 88, 11, 4, 11, gold)
    part('Stone2_0')
    footing(66, 36, rock, 11)
    for k in range(5):
        box(0, 0, 18+k*13, 32-k*2, 24-k, 13, pick(stone))
    box(0, 0, 86, 38, 34, 7, pick(stone))
    for a in (-1, 1):
        for b in (-1, 1):
            box(a*14, b*12, 101, 6, 6, 24, iron)
    box(0, 0, 100, 14, 14, 18, 'ffd98a')
    box(0, 0, 116, 40, 35, 7, teal)
    box(0, 0, 123, 26, 22, 8, teal)
    box(0, 0, 130, 10, 9, 8, brass)
    slab(['g.g','.g.','g.g'], 5, 3, [gold], 32, -14)
    part('Stone2_1')

    # Assassin: a low dark slab leaning back, and a plain post with a hood over it.
    footing(68, 24, rock)
    n = len(verts)
    slab(MOON, 8, 12, ['4b4a5c','545366','434252'], 4, 0, {'g': 'c9ccdd', 'b': brass})
    turn(n, 0, 0, 0, -9, 4)
    tufts(9, 32, 20)
    part('Stone3_0')
    footing(52, 30, rock)
    for k in range(8):
        box(0, 0, 14+k*11, 17-(k%2)*2, 14, 11, pick(oak))
    box(0, 0, 80, 58, 9, 9, oak[2])
    for k, (w, d, z) in enumerate(((44,24,104),(48,27,95),(40,24,113),(24,19,121))):
        box(0, 3, z, w, d, 10, pick(['3d3a55','474362','35324a']))
    for s in (-1, 1):
        for k in range(4):
            box(s*(21-k), 5, 87-k*10, 8, 20-k*2, 11, pick(['3d3a55','474362','35324a']))
    box(0, -10, 99, 23, 4, 19, '1c1a29')
    box(17, -7, 60, 5, 4, 34, 'bfc4cc')
    box(17, -7, 79, 13, 5, 4, brass)
    part('Stone3_1')

    # Archer: an arrow on a rounded stone, and a bow hung on a wooden marker.
    footing(76, 26, rock)
    n = len(verts)
    slab(ARROW, 8.6, 15, stone, 5, 0, {'g': 'dfe8c8'})
    turn(n, 0, 0, 3, 4, -3)
    for k in range(12):
        box(-32+rand(0,14), -9, 8+k*6, 8, 5, 7, pick(leaf))
    part('Stone4_0')
    footing(56, 28, rock)
    for k in range(9):
        box(0, 4, 14+k*11, 15, 13, 11, pick(oak))
    slab(['aaaaaaa','aaaaaaa'], 9, 8, oak, 72, 1)
    for k in range(-6, 7):
        t = k/6
        box(20*(1-t*t)-8, -9, 62+t*47, 6, 6, 9.5, pick(['8c4f2c','a0602f']))
    box(-8, -9, 62, 1.6, 1.6, 94, 'efe8d2')
    for k in range(3):
        box(-24+k*6, 2, 40+k*3, 3, 3, 56, 'c9a06a')
        box(-24+k*6, 2, 68+k*3, 6, 6, 13, [wine,'f0e6cd',teal][k])
    part('Stone4_1')

    # A name the whole vale knew.
    footing(104, 46, rock, 12)
    box(0, 0, 18, 78, 36, 13, pick(pale))
    slab(['..aaaaa..','.aaaaaaa.','aaaaaaaaa','aagggggaa','aaaaaaaaa','aagggggaa','aaaaaaaaa','aagggggaa','aaaaaaaaa','aaaaaaaaa'], 8.5, 21,
        pale, 24, 0, {'g': brass})
    for s in (-1, 1):
        box(s*45, 0, 62, 11, 27, 78, pick(stone))
        box(s*45, 0, 104, 16, 31, 9, brass)
        for k in range(5):
            box(s*(9+k*8), 0, 121+k*5-(k == 4)*4, 9, 9-k, 7, gold)
    box(0, 0, 116, 13, 13, 13, gold)
    box(0, -5, 126, 8, 11, 8, gold)
    box(0, -12, 126, 4, 6, 3, wine)
    part('StoneNamed')


def mounds():
    for v in range(3):
        for i in range(-3, 4):
            for j in range(9):
                edge = abs(i) == 3 or j in (0, 8)
                h = (6 if edge else 12)+rand(0,3)
                box(i*11, -26-j*16, h/2, 11.2, 16.2, h, pick(turf if v or rand(0,2) else soil))
        for _ in range((5, 12, 8)[v]):
            x, y = rand(-26,26), -rand(34,140)
            box(x, y, 17, 2.5, 2.5, 12, pick(leaf))
            box(x, y, 25, 7, 7, 5, pick(petals))
            box(x, y, 28, 3, 3, 3, gold)
        if v == 2:
            for k in range(12):
                t = k*math.pi/6
                box(15*math.cos(t), -44+15*math.sin(t), 18, 8, 8, 7, pick(leaf+petals[2:3]))
        if v == 0:
            for x, h in ((-16,11),(-7,16),(2,9)):
                box(x, -28, 13+h/2, 5, 5, h, 'efe6cc')
                box(x, -28, 15+h, 2.4, 2.4, 5, 'ffc35e')
        part(f'Mound{v}')


# The yard, in centimetres from its middle. Its gate is north, on the lane.
W, D = 800, 610


def wall(x, y, along, length):
    """Dry stone with a coping, a little uneven everywhere."""
    n = round(length/46)
    for i in range(n):
        t = (i+.5)*length/n-length/2
        for z, h, d in ((13,27,50),(38,25,44)):
            j = rand(-5,5)
            a, b = (t+j, rand(-2,2)) if along else (rand(-2,2), t+j)
            box(x+a, y+b, z, *((length/n+3, d) if along else (d, length/n+3)), h, pick(rock))
        if rand(0,14):
            box(x+(t if along else 0), y+(0 if along else t), 57+rand(-1,2), *((length/n-1, 53) if along else (53, length/n-1)), 13, pick(stone))
        if rand(0,4) == 0:
            box(x+(t if along else rand(-9,9)), y+(rand(-9,9) if along else t), 65, rand(20,38), rand(20,38), 6, pick(leaf))
    block(x, y, *((length, 50) if along else (50, length)), 130)


def yard():
    wall(0, -D, True, 2*W+50)
    for s in (-1, 1):
        wall(s*W, 0, False, 2*D-50)
        wall(s*(W/2+75), D, True, W-150+50)
    # Flagged path from the gate round the memorial.
    for j in range(16):
        y = D+20-j*38
        for i in range(-2, 3):
            if y < 150 and abs(i) < 2 and y > -10:
                continue
            if rand(0,9):
                box(i*35+rand(-2,2), y, 2, 33, 36, 5+rand(0,2), pick(stone))
    for j in (-1, 0, 1):
        for i in (-3, 3):
            box(i*35, 70+j*38, 2, 33, 36, 6, pick(stone))
    # Flowers against the wall, and grass the scythe missed.
    for _ in range(90):
        side = rand(0,2)
        x, y = (rand(-W+40,W-40), -D+rand(34,60)) if side == 0 else ((1 if side == 1 else -1)*(W-rand(34,60)), rand(-D+40,D-40))
        box(x, y, 8, 5, 5, 16, pick(leaf))
        if rand(0,1):
            box(x, y, 18, 8, 8, 6, pick(petals))
    for _ in range(150):
        x, y = rand(-W+40,W-40), rand(-D+40,D-60)
        if abs(x) > 130:
            box(x, y, 4, 4, 4, rand(8,15), pick(leaf))
    # A bench under the yew.
    for i in range(4):
        box(-560, D-125-i*11, 42, 150, 10, 6, pick(oak))
    for s in (-1, 1):
        box(-560+s*62, D-141, 20, 13, 38, 40, pick(stone))
    block(-560, D-141, 150, 44, 60)
    part('Yard')

    for z, r in ((30,26),(80,22),(130,19),(175,15)):
        for k in range(5):
            t = k*1.257+z
            box(-660+r*.5*math.cos(t), D-95+r*.5*math.sin(t), z, r, r, 56, pick(oak))
    for z, r, n in ((170,120,15),(215,142,19),(262,132,18),(308,106,14),(350,72,10),(386,38,6)):
        for k in range(n):
            t = k*2*math.pi/n+z
            q = r*(.55+.45*(k%2))
            box(-660+q*math.cos(t), D-95+q*.8*math.sin(t), z+rand(-14,14), rand(58,84), rand(52,74), rand(40,58), pick(yew))
        box(-660, D-95, z, r*1.1, r, 46, pick(yew))
    for _ in range(26):
        t = rand(0,628)/100
        z = rand(180,350)
        q = (150-abs(z-235)*.55)
        box(-660+q*math.cos(t), D-95+q*.8*math.sin(t), z, 8, 8, 8, 'c8434a')
    block(-660, D-95, 60, 60, 200)
    part('Yew')

    # A roofed gate where a bier can rest out of the rain.
    for a in (-1, 1):
        for b in (-1, 1):
            box(a*96, D+b*58, 16, 34, 34, 32, pick(rock))
            for k in range(6):
                box(a*96, D+b*58, 46+k*32, 20, 20, 32, pick(oak))
            box(a*78, D+b*58, 212, 40, 12, 12, oak[2])
        box(a*96, D, 236, 18, 170, 17, oak[2])
        box(a*96, D, 52, 16, 100, 12, pick(oak))
        block(a*96, D, 36, 150, 220)
    for b in (-1, 1):
        box(0, D+b*58, 226, 232, 16, 16, oak[2])
    for k in range(7):
        z = 247+k*13
        half = 128-k*18
        for s in (-1, 1):
            for i in range(6):
                box(s*half, D-100+i*40+(k%2)*9, z, 25, 39, 11, pick(['5b6070','676c7d','565a69','4f6b5c']))
    box(0, D, 338, 20, 232, 13, oak[2])
    for b in (-1, 1):
        box(0, D+b*114, 300, 13, 13, 74, oak[2])
    slab(['g.....g','gg...gg','.ggggg.','..ggg..','...g...'], 9, 5, [gold], 268, D-122)
    for s in (-1, 1):
        box(s*62, D-60, 196, 14, 14, 20, 'ffd98a')
        box(s*62, D-60, 208, 19, 19, 5, iron)
        box(s*62, D-60, 184, 17, 17, 5, iron)
    part('Lychgate')

    # The memorial: every name, cut in slate round a column with the vale's swallow on top.
    for w, z, h in ((190,9,18),(150,26,17),(112,42,15)):
        for i in range(5):
            for j in range(5):
                if i in (0, 4) or j in (0, 4) or w < 120:
                    box((i-2)*w/5, 70+(j-2)*w/5, z, w/5+.5, w/5+.5, h-rand(0,1), pick(pale if w < 160 else stone))
    for z in range(8):
        box(0, 70, 57+z*17, 74-z*2.2, 66-z*2, 17, pick(pale))
    for z in range(6):
        w = 50-z*2
        box(0, 70-33+z*.9, 71+z*15, w, 5, 11, pick(slate))
        for i in range(3):
            box((i-1)*13+rand(-2,2), 70-36+z*.9, 71+z*15, rand(7,11), 2, 2.4, 'd9c891')
    box(0, 70, 196, 78, 70, 12, brass)
    box(0, 70, 207, 54, 48, 10, pick(pale))
    for s in (-1, 1):
        for k in range(6):
            box(s*(8+k*10), 70-k*2, 226+k*8-(k == 5)*7, 11, 16-k*2, 8, gold)
        box(s*7, 92, 219, 6, 22, 5, gold)
        for k in range(8):
            box(s*(60+rand(-9,9)), 20+rand(-8,8), 24, 5, 5, 12, pick(leaf))
            box(s*(60+rand(-9,9)), 20+rand(-8,8), 33, 9, 9, 7, pick(petals))
    box(0, 66, 224, 16, 34, 14, gold)
    box(0, 44, 232, 11, 11, 11, gold)
    block(0, 70, 150, 150, 220)
    part('Memorial')


def sheet(path):
    """Everything made, laid out as the game's camera sees it."""
    for o in models:
        o.hide_render = False
        o.hide_set(False)
    rows = [m for m in models if m.name.startswith('Stone')]
    for i, o in enumerate(rows):
        o.location = (-760+i*152, -1150, 0)
    for i, o in enumerate(m for m in models if m.name.startswith('Mound')):
        o.location = (-760+i*152, -1150, 0)
    ground = bpy.data.meshes.new('Lawn')
    ground.from_pydata([(-2000,-2000,0),(2000,-2000,0),(2000,2000,0),(-2000,2000,0)], [], [(0,1,2,3)])
    ground.color_attributes.new(name='Pigment', type='BYTE_COLOR', domain='CORNER').data.foreach_set('color', [.18,.3,.07,1]*4)
    lawn = bpy.data.objects.new('Lawn', ground)
    scene.collection.objects.link(lawn)
    copies = 0
    for r, y in enumerate((330,60,-210,-480)):
        for x in (-620,-480,-340,-200,200,340,480,620):
            if copies < 19 and not (r == 0 and x < -400):
                for src in (bpy.data.objects[f'Stone{copies%5}_{copies//5%2}'], bpy.data.objects[f'Mound{copies%3}']):
                    dup = src.copy()
                    dup.location = (x, y, 0)
                    scene.collection.objects.link(dup)
                copies += 1
    camera = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.angle = math.radians(54)
    camera.data.clip_end = 20000
    scene.render.engine = 'BLENDER_WORKBENCH'
    shade = scene.display.shading
    shade.light, shade.color_type = 'STUDIO', 'VERTEX'
    shade.show_shadows = shade.show_cavity = True
    scene.display.shadow_focus = .4
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x, scene.render.resolution_y = 1500, 950
    for n, (target, gap) in enumerate((((0,-60,0),2050),((0,-1150,50),1250))):
        camera.location = Vector(target)+Vector((0,-math.cos(math.radians(49)),math.sin(math.radians(49))))*gap
        camera.rotation_euler = (math.radians(41),0,0)
        scene.render.filepath = str(Path(path).with_suffix(''))+f'{n}.png'
        bpy.ops.render.render(write_still=True)


stones()
mounds()
yard()
OUT.mkdir(parents=True, exist_ok=True)
for o in models:
    save(o, OUT)
with (OUT/'collision.txt').open('w') as f:
    for o in scene.objects:
        if o.name.startswith('Barrier'):
            (x, y, z), (a, b, c) = o.location, o.scale
            print(round(y,1), round(x,1), round(z,1), round(b,1), round(a,1), round(abs(c),1), file=f)
if '--' in sys.argv:
    sheet(sys.argv[sys.argv.index('--')+1])
