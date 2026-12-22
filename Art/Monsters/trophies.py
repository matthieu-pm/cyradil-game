"""What the wide world's creatures leave behind, and what they throw: blender -b --factory-startup -P Art/Monsters/trophies.py [-- --preview]

Trophies are drawn as pack icons. Shots fly along Blender's +Y, which the game reads as straight ahead.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import *

props = here.parents[1]/'Content/Voxels/Props'
random.seed(907)
rand = random.uniform
goods = []
gold = ['e8b33f', 'ffd36a', 'c98f2c']


def prop(name):
    goods.append(mesh(name))


def tuft(n, r, h, tints, w=17):
    for i in range(n):
        a, d = i*2.4, r*math.sqrt((i+.5)/n)
        box(math.cos(a)*d, math.sin(a)*d*.8, h*(1-(d/r)**2)*.8+8, rand(w*.8, w*1.2), rand(w*.8, w*1.2), rand(w*.8, w*1.2), pick(tints))


def shard(x, z, w, h, tints, lean=0.):
    n = max(3, round(h/11))
    for i in range(n):
        k = 1-abs(i/(n-1)-.35)*1.15
        box(x+lean*i*11, 0, z+i*11+5, w*max(k, .28), w*.8*max(k, .28), 11.6, tints[i % len(tints)])


def disc(r, z, h, tints, y=0., thick=14):
    """A round plate standing to face the viewer."""
    n = round(r/7)
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            if i*i+j*j <= (n+.3)**2:
                box(i*7, y, z+j*7, 7.2, thick, 7.2, tints[(i+j) % len(tints)] if i*i+j*j < (n-.8)**2 else h)


tuft(26, 30, 34, ['bfb196', 'cfc3a8', 'aea088'])
for i in range(9):
    a = i*2.4
    box(math.cos(a)*22, math.sin(a)*17-4, 40-i*2, 5, 5, 17, ['8d949d', 'b9bec6'][i % 2])
prop('BarbedWool')
tuft(28, 34, 22, ['c4d3df', 'd6e2ea', 'f4f8fa'], 16)
for x, h in ((-17, 26), (0, 38), (16, 30)):
    shard(x, 18, 11, h, ['9fe3f5', 'c8f3fb'])
prop('FrostPelt')
for i in range(6):
    w = 58-i*8
    box(0, -i*4, 9+i*10, w, 15, 11, ['3f5a3a', '4d6d45', '35492f'][i % 3])
    box(0, -i*4-8, 9+i*10, 7, 4, 11, 'b9c86a')
prop('ChitinPlate')
for i, r in enumerate((13, 19, 22, 21, 16, 9)):
    ring(0, 0, 8+i*10, r, 11, ['f0a02c', 'ffc14d', 'd9851f'], 9, r*.8)
box(0, 0, 32, 26, 26, 50, 'ffb52e')
box(0, 0, 66, 15, 15, 12, '6b4231')
box(-9, -19, 40, 6, 6, 17, 'fff1b8')
prop('AmberVenom')
for k in sides:
    for i in range(4):
        box(k*(13+i*8), 0, 30+i*6, 14, 9, 38-i*6, ['f4e3c1', 'e8c9d8', 'c9a4c4', 'fff6e0'][i])
    box(k*24, -6, 40, 12, 4, 12, '7a4a7c')
for i in range(12):
    box(rand(-36, 36), rand(-20, 4), rand(2, 12), 6, 6, 6, pick(['ffe9a8', 'fff6d8']))
prop('MothDust')
for i in range(5):
    box(-24+i*12, i % 2*5, 24+i*5, 13, 13, 44, ['c9463d', 'e8a23c', '3f7f9a', 'e8d5a8', '7a4a7c'][i])
box(0, -6, 26, 66, 8, 7, 'f3ead4')
prop('KiteSilk')
for i in range(9):
    w = 25*math.sin(math.pi*(i+1.2)/10.5)
    box(-w*.4+i*2-8, 0, 15+i*8, w*.8, 7, 8.4, ['5f7fa6', '7fa0c4'][i % 2])
    box(w*.4+i*2-8, 0, 13+i*8, w*.8, 7, 8.4, ['3f5a80', '4d6d96'][i % 2])
    box(i*2-8, -4, 14+i*8, 4, 5, 8.6, 'f4f8fa')
box(-11, 0, 4, 4, 5, 16, 'f4f8fa')
prop('StormFeather')
for i in range(4):
    for j in range(5-i % 2):
        box((j-2+(i % 2)*.5)*15, -i*3, 10+i*14, 15.4, 12, 14.6, ['827c78', '6f6a68', '948d86', 'a57a4e'][(i*3+j) % 4])
prop('StoneHide')
for i in range(4):
    for j in range(4-i):
        x = (j-(3-i)/2)*17
        box(x, -i*5, 12+i*15, 16, 9, 20, ['3f8f8a', '4fa39b', '347a78'][(i+j) % 3])
        box(x, -i*5-5, 6+i*15, 8, 4, 8, 'e98a5a')
prop('DrakeScale')
for i, r in enumerate((26, 29, 27, 22)):
    ring(0, 0, 6+i*10, r, 11, ['3a3f48', '4a4f5a', '2f333b'], 11, 16)
box(0, 0, 42, 42, 42, 8, 'e8a24e')
for i, c in enumerate(('e0693a', '8fae4e', 'f4ead0', 'c9563a', 'ffd58a')):
    box(math.cos(i*2.4)*13, math.sin(i*2.4)*13, 49, 12, 12, 9, c)
prop('LivingBroth')
for x, h, w, l in ((-17, 44, 15, -.12), (15, 52, 16, .1), (0, 72, 19, 0)):
    shard(x, 0, w, h, ['8fd6dc', 'f7b7d8', 'c8f3fb'], l)
prop('SingingGlass')
box(0, 0, 22, 42, 32, 42, '29384a')
box(0, -14, 20, 32, 8, 24, '0f1722')
for i, (x, z) in enumerate(((0, 26), (-8, 18), (8, 14), (3, 20))):
    box(x, -19, z, 7, 4, 7, '58e0d0')
box(0, 0, 48, 24, 20, 12, '3d5168')
box(0, 0, 58, 15, 14, 12, 'c99a4a')
prop('LivingInk')
for i in range(-3, 4):
    for j in range(-4, 5):
        if (i/3.4)**2+(j/4.4)**2 < 1:
            if i == j-3 or (i, j) in ((-1, 1), (2, 1), (-2, 1), (1, 1)):
                box(i*9, 4, 38+j*9, 9.3, 5, 9.3, '2b2330')
            else:
                box(i*9, 0, 38+j*9, 9.3, 11, 9.3, 'c9463d' if j == 3 or (j == -2 and abs(i) < 2) else ['f4ead0', 'fff6e0'][(i+j) % 2])
prop('CrackedMask')
box(0, 0, 26, 46, 42, 50, '9fd3e8')
box(0, -2, 40, 38, 42, 20, 'dff4ff')
box(0, -23, 24, 24, 4, 32, 'f4ead0')
for z in (34, 27, 20):
    box(0, -26, z, 16, 3, 3, '3b4a63')
prop('ClerkIce')
for i in range(8):
    a = i*2.4
    box(math.cos(a)*13, math.sin(a)*9, 30+(i % 4)*8-12, 21, 21, 17, pick(['6b4a30', '7d5a3a', '573b27']))
for x, z, w in ((-17, 6, 9), (-23, 0, 8), (15, 6, 9), (22, 1, 8), (0, 0, 9)):
    box(x, 0, z+3, w, w, 15, '573b27')
box(0, -17, 32, 13, 8, 15, 'a9e06a')
box(4, 0, 58, 8, 8, 15, '6b4a30')
box(13, 0, 66, 17, 11, 9, '7fae58')
prop('Heartroot')
box(0, 0, 32, 19, 19, 32, 'a8f5d8')
box(0, 0, 32, 28, 28, 20, '6fe3c0')
for x in (-16, 16):
    for y in (-16, 16):
        box(x, y, 32, 5, 5, 50, '4a372a')
box(0, 0, 5, 42, 42, 9, '4a372a')
box(0, 0, 59, 42, 42, 8, '4a372a')
box(0, 0, 67, 21, 21, 9, '5b4634')
prop('MarshLight')
for i in range(7):
    a = math.pi*i/6
    for j in range(4):
        box(math.cos(a)*(9+j*9), 0, 8+math.sin(a)*(9+j*9)*1.25, 12, 17-j*2, 12, ['f08a78', 'ffb09a', 'fff0dc', 'e8705f'][(i+j) % 4])
prop('CoralShell')
for i in range(12):
    a = i*2.4
    box(math.cos(a)*17, math.sin(a)*15, 12+(i % 4)*11, 23, 23, 19, pick(['3b2f2e', '4a3a38', '2f2624']))
for x, z in ((-8, 22), (6, 34), (14, 17), (-14, 40), (0, 12)):
    box(x, -21, z, 9, 9, 9, pick(['ff7a2e', 'ffc14d']))
box(0, 0, 50, 17, 17, 9, 'ff9a3a')
prop('SlagCore')
for i in range(7):
    box(-24+i*8, 0, 12+i*7, 10, 11, 10, ['efe4c8', 'd9ccaa'][i % 2])
for e, q in ((-1, 1), (1, 1)):
    for k in sides:
        box(e*28+k*6*-e, 0, 33+e*23+k*8, 15, 15, 14, 'f7efd8')
prop('OldBone')
for i in range(9):
    box(-26+i*6.5, 0, 12+math.sin(i*.75)*9+i*3, 13-i*.9, 13-i*.9, 13-i*.9, ['c98a8f', 'b5757c'][i % 2])
box(-30, 0, 14, 17, 21, 19, '6b574a')
prop('RatTail')
disc(26, 32, '8a5a2a', gold)
box(0, -9, 32, 24, 8, 24, '7d3a32')
box(0, -13, 32, 11, 5, 11, 'ffe9a8')
box(0, -9, 32, 5, 9, 48, '8a5a2a')
prop('RealmBuckle')
for i in range(9):
    a = i*.44-.3
    box(math.cos(a)*(26-i), 0, 12+math.sin(a)*(30)+i*2, 21-i*1.8, 21-i*1.8, 14, ['6b5648', '8d7561', 'e8d5a8'][i % 3])
prop('ElderHorn')
for i, r in enumerate((15, 23, 27, 27, 23, 14)):
    ring(0, 0, 8+i*10, r, 11, ['f0a02c', 'ffc14d', 'ffd98a'], 11, 15)
box(0, 0, 33, 38, 38, 50, 'ffb52e')
box(0, -27, 34, 15, 7, 21, '4a2a1a')
for k in sides:
    box(k*13, -27, 40, 14, 4, 5, '6b4231')
for x in (-12, 0, 12):
    box(x, 0, 68, 9, 9, 15, gold[1])
prop('QueenAmber')
for i, r in enumerate((12, 21, 25, 21, 12)):
    ring(0, 0, 9+i*11, r, 12, ['3d5085', '4f6aa8', '2f3f6b'], 10, 14)
box(0, 0, 32, 32, 32, 42, '3d5085')
for x, z in ((4, 52), (-4, 44), (7, 36), (-2, 28), (5, 19)):
    box(x, -26, z, 13, 7, 10, 'ffe45a')
prop('StormCore')
for i in range(-3, 4):
    top = 3-abs(abs(i)-1.6)*1.1
    low = -4.2+abs(i)*1.35
    for j in range(-4, 4):
        if low <= j <= top:
            box(i*9.5, 0, 42+j*9, 9.8, 25-abs(i)*3, 9.3, pick(['c9333a', 'e0503f', 'a8262f']))
for x, z in ((-14, 58), (10, 62)):
    box(x, 0, z+8, 11, 11, 21, '7a1f2a')
box(-9, -14, 50, 9, 4, 14, 'ffb09a')
prop('DrakeHeart')
for i in range(7):
    box(0, 0, 9+i*9, 48, 6+(i in (0, 6))*10, 9.3, 'f4ead0' if i % 6 else 'd9c79a')
for i in range(3):
    box(-3, -5, 49-i*9, 32-i*6, 3, 3, '3b4a63')
disc(9, 20, 'a8262f', ['c9333a'], -7, 7)
prop('SealedPage')
for i in range(6):
    ring(0, 0, 7+i*11, 18-(i % 3)*2, 12, ['6b4a30', '7d5a3a', '573b27'], 9, 13)
box(0, 0, 35, 26, 26, 62, '4a3222')
for i in range(6):
    box((i % 2*2-1)*4, -21, 10+i*10, 7, 5, 11, 'a9e06a')
box(0, 0, 68, 23, 23, 7, 'e0c28a')
prop('LivingHeartwood')
for i, w in enumerate((46, 52, 50, 42, 30)):
    box(0, 0, 8+i*13, w, 30, 13.4, ['6f7680', '7f8791', '5d646e'][i % 3])
for x, z in ((0, 50), (0, 40), (0, 30), (0, 20), (-9, 40), (9, 30), (-9, 22), (9, 48)):
    box(x, -16, z, 7, 5, 9, '58e0f0')
prop('RuneStone')
for j in range(7):
    w = 50 if j > 2 else 14+j*13
    box(0, 0, 8+j*9, w, 11, 9.4, ['2f4f7a', '3a5f91'][j % 2])
    for k in sides:
        box(k*w/2, -2, 8+j*9, 7, 13, 9.4, gold[j % 3])
box(0, -7, 41, 11, 5, 36, gold[1])
box(0, -7, 44, 30, 5, 10, gold[1])
prop('CaptainCrest')
box(0, 0, 40, 42, 36, 32, 'efe4c8')
box(0, -3, 19, 28, 28, 13, 'd9ccaa')
for k in sides:
    box(k*10, -18, 38, 12, 5, 12, '2b2330')
    box(k*10, -20, 38, 5, 4, 5, 'ff6a4a')
box(0, -18, 27, 5, 4, 7, '2b2330')
box(0, 0, 57, 46, 40, 8, gold[0])
for x in (-17, 0, 17):
    box(x, -15, 67, 9, 9, 15, gold[1])
prop('RoyalBone')
for x, h, w in ((-19, 40, 14), (19, 34, 13), (0, 72, 22)):
    shard(x, 8, w, h, ['9df5ff', 'dff9ff', '5fc8e8'])
for i in range(12):
    a = math.tau*i/12
    box(math.cos(a)*31, math.sin(a)*21, 7, 14, 14, 12, gold[i % 3])
prop('NoonCrystal')
for i in range(9):
    box(-26+i*6.5, 0, 6+i*8, 11, 11, 9.5, ['7a573a', '6b4a30'][i % 2])
for i in range(5):
    box(-2+i*7, -5, 52-i*9+8, 26-i*4, 5, 11, ['c9463d', 'e8a23c', '3f7f9a', '7a4a7c', 'e8d5a8'][i])
box(-26, 0, 8, 19, 19, 15, '8d949d')
prop('KiteSpar')
for i, r in enumerate((14, 22, 25, 24, 19, 11)):
    ring(0, 0, 8+i*11, r, 12, ['d9e2ec', 'b9c6d6', 'eef3f8'], 11, 15)
box(0, 0, 36, 34, 34, 54, 'c9d4e0')
for x, z in ((-9, 58), (-2, 50), (-9, 42), (2, 36), (-4, 28), (6, 20)):
    box(x, -25, z, 11, 7, 10, 'ffe45a')
prop('ThunderEgg')
for k in sides:
    for i in range(3):
        box(k*(14+i*8), -i*2, 16+i*4, 28-i*4, 42-i*4, 6, ['7a3a5a', 'f4ead0', 'fff6e0'][i])
for x, z, w, h in ((0, 40, 7, 34), (0, 57, 30, 7), (-12, 48, 7, 22), (12, 48, 7, 22), (0, 40, 24, 7)):
    box(x, 0, z+6, w, 9, h, 'c9a4ff')
prop('LostWord')
tuft(15, 25, 38, ['2b1614', '3d211d', '4a2a24'], 21)
for i in range(9):
    a = i*2.4
    box(math.cos(a)*15, math.sin(a)*12-9, 24+(i % 4)*9, 12, 12, 14, pick(['ff6a2a', 'ffc754', 'fff1b8']))
for x, h in ((-9, 20), (7, 30), (0, 38)):
    shard(x, 46, 13, h, ['ff7a2e', 'ffc754', 'fff1b8'])
prop('EverburningCoal')

trophies = len(goods)
# Shots are centred on their own middle.
for i in range(8):
    box(0, -35+i*9, 0, 3.6, 9.4, 3.6, '9a6838')
for i, w in enumerate((10, 7, 3.5)):
    box(0, 38+i*6, 0, w, 6.4, 4, 'dfe5ea')
for i in range(3):
    box(0, -37+i*6, 0, 14-i*3, 6, 2.4, 'f3ead4')
    box(0, -37+i*6, 0, 2.4, 6, 14-i*3, 'c9463d')
prop('ShotArrow')
box(0, 0, 0, 10, 14, 10, '3a3f48')
box(0, 9, 0, 6, 7, 6, '8d949d')
for i in range(3):
    box(0, -12-i*9, 0, 7-i*2, 9, 7-i*2, ['ffc754', 'ffe9a8', 'd9d3c8'][i])
prop('ShotBullet')
for i, w in enumerate((4, 7, 9, 8, 6, 4, 2.5)):
    box(0, -24+i*8, 0, w, 8.4, w, ['c98f2c', 'ffd36a', '4a2a1a'][i % 3] if i < 4 else 'fff1b8')
prop('ShotNeedle')
for i, w in enumerate((5, 11, 17, 14, 9, 5)):
    box(0, -26+i*10, 0, w, 10.6, w, ['7ccfe8', 'c8f3fb', 'f4fbff'][i % 3])
prop('ShotFrost')
for i, w in enumerate((5, 9, 15, 21, 23, 15)):
    box((i % 2-.5)*3, -34+i*11, (i % 3-1)*2, w, 11.6, w, ['c9462a', 'ee5d26', 'ff7a2e', 'ffa43a', 'ffc754', 'fff1b8'][i])
prop('ShotFlame')
for i, w in enumerate((5, 9, 14, 19, 14)):
    box((i % 2-.5)*4, -26+i*11, (i % 3-1)*2, w, 11.6, w, ['1b2a3d', '29384a', '1b2a3d', '24506a', '58e0d0'][i])
prop('ShotInk')
for i in range(3):
    box((i-1)*4, -12+i*11, (i-1)*7, 27, 20, 2.6, ['f4ead0', 'fff6e0', 'e8dcc0'][i])
    box((i-1)*4, -12+i*11, (i-1)*7+1.8, 17, 3, 1.4, '3b4a63')
prop('ShotPaper')
box(0, 0, 0, 19, 19, 19, 'e6c8ff')
box(0, 0, 0, 11, 34, 11, 'c9a4ff')
box(0, 0, 0, 34, 11, 11, 'c9a4ff')
box(0, 0, 0, 11, 11, 34, 'c9a4ff')
for i in range(3):
    box(0, -21-i*11, 0, 11-i*3, 11, 11-i*3, 'a8f0e4')
prop('ShotStar')

for o in goods:
    save(o, props)
print(f'Trophies: {trophies}, shots: {len(goods)-trophies}')

if '--preview' in sys.argv:
    ink = bpy.data.worlds.new('Mist')
    ink.color = (.62, .68, .66)
    scene.world = ink
    for o in scene.objects:
        o.hide_render = o not in goods
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    scene.collection.objects.link(sun)
    camera = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 1000
    camera.data.clip_end = 60000
    tilt = math.radians(68)
    up = Vector((0, math.cos(tilt), math.sin(tilt)))
    camera.rotation_euler = (tilt, 0, 0)
    camera.location = Vector((0, -9000*math.sin(tilt), 9000*math.cos(tilt)))
    for i, o in enumerate(goods):
        o.rotation_euler = (0, 0, .5 if i < trophies else 1.2)
        o.location = Vector((-437+i % 8*125, 0, 0))+up*(300-i//8*125)
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'VERTEX'
    scene.display.shading.show_shadows = True
    scene.render.resolution_x, scene.render.resolution_y = 1600, 1250
    scene.render.filepath = str(here/'WorldTrophies.png')
    bpy.ops.render.render(write_still=True)
