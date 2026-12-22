"""Model and animate the creatures of the west: blender -b --python Art/Monsters/create.py [-- --preview]

Each creature is a set of rigid voxel parts on a small skeleton, facing -Y. Clips are Idle, Run, Attack, Hit and
Death at 30 fps, exported in the wolves' format. A blow lands on frame 16 of Attack.
"""
import math
import random
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from blocks import scene, box, mesh, pick, rand, verts, faces, colors
from export import save

folder = here.parents[1]/'Content/Voxels/Monsters'
folder.mkdir(parents=True, exist_ok=True)
sides = (-1, 1)
clips = {'Idle': 61, 'Run': 25, 'Attack': 37, 'Hit': 11, 'Death': 46}
clay = ['b5673f', 'c67a4a', 'a85a38', 'd08a58']
pale = ['c9b483', 'bda676', 'd2c194', 'b09a6c']
blue = ['7f9aa6', '8ca7b0', '738d9b']
moss = ['54813b', '799647', '6b943d']
coal = ['2b2627', '3a3231', '221e20', '463a37']
ember = ['f4a036', 'ee5d26', 'ffc754']
iron = ['3b3f48', '4a4f5a', '2f333b']
brick = ['8f4a35', 'a75337', '7c4232', '96523b']
wax = ['f0e6c8', 'fbf3d8', 'e4d5ae', 'd9c8a4']
vine = ['4a5a2c', '5f7a35', '3f4d28', '6e8a3c']
thorn = ['4a3032', '5b3a3c', '6b4547']


class Beast:
    def __init__(self, name):
        self.name, self.parts, self.order = name, {}, []

    def part(self, name, parent, pivot):
        """Close the boxes drawn so far, in world space, into one part that turns about pivot."""
        p = Vector(pivot)
        verts[:] = [tuple(Vector(v)-p) for v in verts]
        obj = mesh(f'{self.name}.{name}')
        self.parts[name] = (parent, p, obj)
        self.order.append(name)

    def matrices(self, pose):
        world = {}
        for name in self.order:
            parent, pivot, _ = self.parts[name]
            move = pose.get(name, {})
            local = Matrix.Translation(pivot-(self.parts[parent][1] if parent else Vector()))
            local = local @ Matrix.Translation(move.get('at', (0,0,0))) @ Euler([math.radians(a) for a in move.get('turn', (0,0,0))]).to_matrix().to_4x4()
            scale = move.get('scale', 1)
            local = local @ Matrix.Diagonal((*(scale if isinstance(scale, tuple) else (scale,)*3), 1))
            world[name] = (world[parent] if parent else Matrix()) @ local
        return world

    def export(self, animate):
        names = sorted(self.order)
        with (folder/f'{self.name}.txt').open('w') as out:
            print(30, *clips.values(), file=out)
            for name in names:
                print(f'{self.name}.{name}', file=out)
        with (folder/f'{self.name}.poses').open('wb') as out:
            for clip, count in clips.items():
                for k in range(count):
                    world = self.matrices(animate(clip, k/(count-1)))
                    for name in names:
                        p, q, s = world[name].decompose()
                        out.write(struct.pack('<10f', p.y, p.x, p.z, -q.y, -q.x, -q.z, q.w, s.y, s.x, s.z))
        for name in names:
            save(self.parts[name][2], folder)


def wave(t, turns=1, phase=0.):
    return math.sin(math.tau*(t*turns+phase))


def ease(t, a, b):
    t = min(1, max(0, (t-a)/(b-a)))
    return t*t*(3-2*t)


def strike(t, ready=.28, hit=.44, rest=.92):
    """Wind-up from 0 to -1, then through to 1 at the blow, and back."""
    if t < ready:
        return -ease(t, 0, ready)
    if t < hit:
        return -1+2*ease(t, ready, hit)
    return 1-ease(t, hit+.12, rest)


def lump(x, y, z, w, d, h, tints, rough=.12):
    """A block broken into worn slabs."""
    n = max(1, round(h/34))
    for i in range(n):
        s = 1-rough*abs((i+.5)/n-.45)*2
        box(x+random.uniform(-2,2), y+random.uniform(-2,2), z-h/2+(i+.5)*h/n, w*s, d*s, h/n+1, pick(tints))


def ring(x, y, z, r, h, tints, n=10, w=None, flat=1.):
    for i in range(n):
        t = math.tau*(i+.5)/n
        size = w or r*.66
        box(x+math.cos(t)*r, y+math.sin(t)*r*flat, z, size, size, h, pick(tints))


def crab(name, s, shell, band, legs, glaze=False):
    b = Beast(name)
    u = lambda *v: tuple(a*s for a in v)
    lump(0, 0, 40*s, 92*s, 74*s, 30*s, legs)
    box(*u(0,-34,36), *u(66,16,18), legs[0])
    for k in sides:
        box(*u(k*12,-43,30), *u(9,6,16), 'e9d9b8')
    b.part('body', None, u(0,0,40))
    profile = [(0,.62),(.16,.86),(.33,1.),(.5,1.),(.67,.86),(.82,.6),(.94,.46),(1.03,.58)]
    for k, (h, r) in enumerate(profile):
        for i in range(12):
            if not glaze and k > 3 and i in (8, 9, 10) or not glaze and k == 7 and i % 3 == 0:
                continue
            t = math.tau*(i+.5*(k % 2))/12
            q = r*46*s
            color = band if k in (2, 5) else pick(shell)
            box(math.cos(t)*q, 14*s+math.sin(t)*q-h*26*s, 58*s+h*88*s, r*25*s, r*25*s, 17*s, color)
    if glaze:
        for i in range(7):
            t = math.pi*i/6
            box((62+34*math.sin(t))*s, 6*s, (86+36*math.cos(t))*s, 15*s, 18*s, 17*s, 'ffc573')
        for i in range(9):
            box(random.uniform(-40,40)*s, (-30+rand(-6,6))*s, random.uniform(70,120)*s, 12*s, 9*s, 22*s, 'dff4ef')
    else:
        for _ in range(5):
            box(random.uniform(-34,34)*s, random.uniform(-24,30)*s, 62*s, 13*s, 13*s, 12*s, pick(moss))
    b.part('shell', 'body', u(0,8,52))
    for k, side in zip(sides, 'LR'):
        for i, y in enumerate((-18, 8, 32)):
            reach = [54, 60, 52][i]
            for j in range(3):
                box((40+j*14)*k*s, y*s, (44+j*7)*s, 19*s, 14*s, 14*s, legs[j % len(legs)])
            b.part(f'leg{side}{i}', 'body', u(k*36,y,42))
            for j in range(4):
                box((reach+18+j*5)*k*s, y*s, (52-j*15)*s, (13-j*2)*s, (12-j*2)*s, 17*s, legs[(j+1) % len(legs)] if j < 3 else '3a2522')
            b.part(f'shin{side}{i}', f'leg{side}{i}', u(k*(reach+16),y,56))
        for j in range(3):
            box((36+j*8)*k*s, (-36-j*13)*s, (42+j*4)*s, 20*s, 20*s, 17*s, legs[j % len(legs)])
        b.part(f'arm{side}', 'body', u(k*34,-32,42))
        big = 1.25 if k > 0 else 1
        for j in range(3):
            box(k*56*s, (-74-j*17)*s, 50*s, (34-j*4)*big*s, 18*s, (24-j*3)*big*s, pick(legs))
        for j in range(3):
            box((k*56-k*(9-j*2))*s, (-122-j*10)*s, 42*s, 9*s, 12*s, (13-j*3)*big*s, 'e9d9b8')
        b.part(f'claw{side}', f'arm{side}', u(k*54,-66,50))
        for j in range(3):
            box(k*62*s, (-116-j*13)*s, (62-j*3)*s, (22-j*4)*big*s, 15*s, (13-j*2)*s, pick(legs))
        b.part(f'pinch{side}', f'claw{side}', u(k*60,-104,58))
        box(k*15*s, -36*s, 66*s, 8*s, 8*s, 30*s, legs[0])
        box(k*15*s, -39*s, 84*s, 15*s, 14*s, 14*s, '1d1719')
        box(k*17*s, -46*s, 87*s, 5*s, 3*s, 5*s, 'fff3d0')
        b.part(f'eye{side}', 'body', u(k*15,-34,54))

    def animate(clip, t):
        p = {}
        hit = strike(t) if clip == 'Attack' else 0
        for side, k in zip('LR', sides):
            for i in range(3):
                beat = wave(t, 1, (i*.5+(k > 0)*.5) % 1) if clip == 'Run' else .06*wave(t, 1, i*.3)
                lift = max(0, wave(t, 1, (i*.5+(k > 0)*.5+.25) % 1)) if clip == 'Run' else 0
                p[f'leg{side}{i}'] = {'turn': (0, -k*lift*22, k*beat*24)}
                p[f'shin{side}{i}'] = {'turn': (0, k*lift*20, 0)}
            p[f'arm{side}'] = {'turn': (-6*wave(t)-30*max(0,-hit)+18*max(0,hit), 0, k*(-14*max(0,-hit)+22*max(0,hit)))}
            p[f'claw{side}'] = {'turn': (-26*max(0,-hit)+14*max(0,hit), 0, k*18*max(0,hit))}
            snap = abs(wave(t, 2, .1*k))*8 if clip == 'Idle' else 34*max(0,-hit) if hit < 0 else 0
            p[f'pinch{side}'] = {'turn': (-snap, 0, 0)}
            p[f'eye{side}'] = {'turn': (4*wave(t, 1, .2*k), 7*wave(t, 2, .3*k), 0)}
        bob = 2*wave(t, 1) if clip == 'Idle' else 5*abs(wave(t, 1)) if clip == 'Run' else 0
        p['body'] = {'at': (0, -26*s*hit if hit > 0 else -12*s*hit, bob*s), 'turn': (-9*hit, 4*wave(t, 1) if clip == 'Run' else 0, 0)}
        p['shell'] = {'turn': (3*wave(t, 1, .1), 3*wave(t, 1, .3), 0)}
        if clip == 'Hit':
            shock = math.sin(math.pi*t)
            p['body'] = {'at': (0, 16*s*shock, -8*s*shock), 'turn': (12*shock, 0, 0)}
            p['shell'] = {'turn': (-14*shock, 8*shock, 0)}
        if clip == 'Death':
            u1, u2 = ease(t, 0, .35), ease(t, .3, .62)
            p['body'] = {'at': (0, 20*s*u1, (44*math.sin(math.pi*ease(t,0,.6))+28*u2)*s), 'turn': (0, 178*ease(t,.06,.6), 0)}
            for side, k in zip('LR', sides):
                for i in range(3):
                    p[f'leg{side}{i}'] = {'turn': (0, k*34*u2, 0)}
                    p[f'shin{side}{i}'] = {'turn': (0, k*70*u2, 0)}
        return p
    b.animate = animate
    b.export(animate)
    return b


def humanoid(b, s, stride=30, swing=150, both=False, float_z=0, sway=1.):
    """Shared walking, striking and falling for creatures with hips, torso, head, arms and legs."""
    def animate(clip, t):
        p = {}
        hit = strike(t) if clip == 'Attack' else 0
        run = clip == 'Run'
        lift, press = max(0, -hit), max(0, hit)
        for side, k in zip('LR', sides):
            step = wave(t, 1, 0 if k > 0 else .5) if run else 0
            p[f'leg{side}'] = {'turn': (step*stride+(10*k*press), 0, 0)}
            p[f'shin{side}'] = {'turn': (max(0, wave(t, 1, .25 if k > 0 else .75))*stride*1.2 if run else 0, 0, 0)}
            arm = -step*stride*.9 if run else 4*wave(t, 1, .1*k)
            if clip == 'Attack' and (both or k > 0):
                arm = -swing*lift if hit < 0 else -swing*(1-ease(t,.28,.44))-46*press
                if t > .44:
                    arm = -46*press
            p[f'arm{side}'] = {'turn': (arm, k*(6+3*wave(t, 1)), 0)}
            p[f'hand{side}'] = {'turn': (-18-26*lift+8*press-(12*abs(step) if run else 0), 0, 0)}
        p['hips'] = {'at': (0, -20*s*press, (abs(wave(t, 1))*7 if run else 1.6*wave(t, 1))*s-8*s*press+float_z*wave(t, 1)), 'turn': (0, 3*wave(t, 1)*sway if run else 0, 0)}
        p['torso'] = {'turn': (-(9 if run else 0)+14*lift-26*press+1.5*wave(t, 1), 0, (18*lift-22*press)*(0 if both else 1))}
        p['head'] = {'turn': (-4*wave(t, 1, .15)+8*press, 0, 6*wave(t, .5) if clip == 'Idle' else 0)}
        if clip == 'Hit':
            shock = math.sin(math.pi*t)
            p['torso'] = {'turn': (20*shock, 0, 10*shock)}
            p['head'] = {'turn': (18*shock, 0, 0)}
            p['hips'] = {'at': (0, 12*s*shock, -5*s*shock)}
        if clip == 'Death':
            fall = ease(t, .1, .62)
            base = b.parts['hips'][1].z
            p['hips'] = {'at': (0, base*.4*fall, -(base-24*s)*fall+9*s*math.sin(math.pi*ease(t,.6,.86))), 'turn': (84*fall, 0, 7*fall)}
            p['torso'] = {'turn': (6*fall, 0, 0)}
            for side, k in zip('LR', sides):
                p[f'arm{side}'] = {'turn': (-50*math.sin(math.pi*ease(t,0,.7)), k*46*fall, 0)}
                p[f'leg{side}'] = {'turn': (-24*math.sin(math.pi*ease(t,0,.8))-(8 if k > 0 else 0)*fall, 0, 0)}
                p[f'shin{side}'] = {'turn': (18*fall, 0, 0)}
        return p
    return animate


def claykin():
    b, s = Beast('Claykin'), 1.
    lump(0, 0, 44, 36, 26, 22, clay)
    b.part('hips', None, (0,0,44))
    for k, r in enumerate([20,25,28,27,22,16]):
        ring(0, 0, 58+k*8, r*.62, 9, clay if k != 3 else ['e2c08a'], 8, r*.72, .86)
    for x, z in [(-7,74),(5,70),(0,80)]:
        box(x, -26, z, 7, 4, 7, '7d3f29')
    b.part('torso', 'hips', (0,0,54))
    for k, r in enumerate([17,24,28,28,24,17]):
        ring(0, -2, 106+k*9, r*.62, 10, clay, 8, r*.74, .94)
    ring(0, -2, 160, 15, 7, ['d9a070'], 8, 12)
    box(0, -2, 158, 20, 20, 4, '2b1a18')
    for k in sides:
        box(k*11, -28, 128, 13, 6, 15, '1f1416')
        box(k*11, -31, 127, 7, 3, 8, 'ffb347')
        box(k*11, -30, 139, 15, 5, 5, '8f4a2e')
    box(0, -30, 113, 17, 5, 6, '1f1416')
    box(-2, -30, 113, 5, 6, 6, 'd9a070')
    # A seed took root in the wet clay.
    box(2, -2, 172, 5, 5, 26, '6d904e')
    box(12, -2, 184, 20, 12, 5, '829a51')
    box(-8, -2, 180, 18, 11, 5, '799647')
    b.part('head', 'torso', (0,0,100))
    for k, side in zip(sides, 'LR'):
        lump(k*30, 0, 84, 15, 15, 32, clay)
        b.part(f'arm{side}', 'torso', (k*27,0,96))
        lump(k*32, -4, 58, 18, 18, 24, clay)
        for i in range(3):
            box(k*32+(i-1)*7, -12, 43, 6, 10, 11, 'a85a38')
        b.part(f'hand{side}', f'arm{side}', (k*31,0,70))
        lump(k*12, 0, 32, 17, 18, 22, clay)
        b.part(f'leg{side}', 'hips', (k*12,0,42))
        lump(k*12, -3, 12, 20, 26, 22, clay)
        b.part(f'shin{side}', f'leg{side}', (k*12,0,22))
    b.export(humanoid(b, s, 38, 150))
    return b


def golem():
    b, s = Beast('PitGolem'), 2.
    lump(0, 0, 92, 96, 74, 50, pale)
    b.part('hips', None, (0,0,92))
    lump(0, 4, 176, 164, 112, 128, pale)
    box(0, 0, 158, 170, 118, 13, blue[0])
    box(0, 0, 202, 166, 116, 9, blue[1])
    lump(0, 14, 250, 118, 92, 34, pale)
    for x, z in [(-46,190),(-10,216),(38,178),(52,222),(-58,142),(18,150)]:
        box(x, -56, z, 20, 10, 19, '33261f')
        box(x, -60, z-11, 26, 9, 6, '9c8259')
    for _ in range(16):
        box(random.uniform(-70,70), random.uniform(-20,54), random.uniform(258,272), rand(20,40), rand(20,40), rand(12,24), pick(moss))
    b.part('torso', 'hips', (0,0,116))
    lump(0, -44, 236, 60, 52, 48, pale)
    box(0, -72, 247, 58, 8, 12, '9c8259')
    for k in sides:
        box(k*15, -72, 236, 14, 6, 11, '1c1a20')
        box(k*15, -75, 236, 8, 3, 7, '7de0ff')
    box(0, -71, 220, 34, 5, 6, '33261f')
    b.part('head', 'torso', (0,-26,232))
    for k, side in zip(sides, 'LR'):
        lump(k*104, 0, 208, 56, 58, 70, pale)
        for _ in range(4):
            box(k*104+rand(-16,16), rand(-16,16), 246, rand(18,32), rand(18,32), 14, pick(moss))
        b.part(f'arm{side}', 'torso', (k*92,0,226))
        lump(k*110, -6, 128, 64, 66, 78, pale)
        box(k*110, -6, 138, 68, 70, 11, blue[2])
        for i in range(3):
            box(k*110+(i-1)*20, -28, 84, 18, 34, 28, pick(pale))
        b.part(f'hand{side}', f'arm{side}', (k*106,0,170))
        lump(k*38, 0, 64, 52, 54, 46, pale)
        b.part(f'leg{side}', 'hips', (k*36,0,84))
        lump(k*40, -6, 22, 62, 72, 42, pale)
        b.part(f'shin{side}', f'leg{side}', (k*38,0,44))
    b.export(humanoid(b, s, 22, 158, True, sway=1.6))
    return b


def cinderling():
    b, s = Beast('Cinderling'), 1.1
    lump(0, 0, 50, 34, 26, 22, coal)
    b.part('hips', None, (0,0,50))
    lump(0, -4, 82, 46, 34, 44, coal)
    for x, z, w, h in [(-9,88,5,24),(-3,78,14,5),(8,92,5,18),(12,74,5,16),(2,98,12,5)]:
        box(x, -22, z, w, 4, h, pick(ember))
    b.part('torso', 'hips', (0,0,60))
    lump(0, -10, 124, 44, 40, 36, coal)
    for k in sides:
        box(k*10, -31, 126, 12, 4, 10, 'ffdf7a')
        box(k*10, -33, 126, 5, 3, 6, 'fff7d8')
        box(k*24, -4, 140, 9, 9, 20, coal[2])
    for i in range(5):
        box((i-2)*7, -31, 111+(i % 2)*4, 6, 4, 8, pick(ember))
    b.part('head', 'torso', (0,-4,106))
    for i in range(11):
        t = i*2.4
        r = 4*math.sqrt(i)
        box(math.cos(t)*r, -6+math.sin(t)*r, 152+(11-i)*3.4, 13, 13, 22, pick(ember if i > 2 else ['ffe9a0']))
    b.part('flame', 'head', (0,-6,142))
    for k, side in zip(sides, 'LR'):
        lump(k*32, -2, 82, 14, 14, 40, coal)
        box(k*32, -10, 80, 5, 4, 18, pick(ember))
        b.part(f'arm{side}', 'torso', (k*28,0,98))
        lump(k*34, -8, 46, 17, 17, 36, coal)
        for i in range(3):
            box(k*34+(i-1)*7, -14, 24, 5, 9, 14, pick(ember))
        b.part(f'hand{side}', f'arm{side}', (k*33,0,64))
        lump(k*11, 0, 36, 14, 15, 24, coal)
        b.part(f'leg{side}', 'hips', (k*11,0,46))
        lump(k*11, -4, 12, 16, 24, 24, coal)
        box(k*11, -17, 6, 14, 5, 6, pick(ember))
        b.part(f'shin{side}', f'leg{side}', (k*11,0,24))
    walk = humanoid(b, s, 42, 162, True)

    def animate(clip, t):
        p = walk(clip, t)
        f = 1+.16*wave(t, 6 if clip == 'Idle' else 3)
        dead = ease(t, .3, .9) if clip == 'Death' else 0
        p['flame'] = {'scale': (1-.98*dead, 1-.98*dead, max(.02, f*(1-dead))), 'turn': (14 if clip == 'Run' else 5*wave(t, 2), 0, 0)}
        return p
    b.export(animate)
    return b


def keeper():
    b, s = Beast('OvenKeeper'), 2.6
    lump(0, 0, 108, 116, 92, 44, iron)
    for i in range(-3, 4):
        box(i*19, -52, 84, 18, 8, 66-abs(i)*7, pick(['5b3a2a', '6b4531', '4d3125']))
    b.part('hips', None, (0,0,108))
    # The chest is a working oven with its door burst open.
    for k in range(7):
        for i in range(-4, 5):
            for y in (-66, 66):
                if y < 0 and abs(i) < 2 and 0 < k < 5:
                    continue
                box(i*23+(k % 2)*8, y, 146+k*25, 22, 26, 24, pick(brick))
        for j in range(-2, 3):
            for k2 in sides:
                box(k2*106, j*26, 146+k*25, 26, 25, 24, pick(brick))
    box(0, 0, 220, 184, 108, 170, coal[0])
    box(0, -54, 208, 66, 14, 92, 'ee5d26')
    for _ in range(26):
        box(random.uniform(-28,28), -62, random.uniform(168,246), rand(10,20), 10, rand(14,34), pick(ember))
    for z in (138, 322):
        for y in (-80, 80):
            box(0, y, z, 236, 12, 18, pick(iron))
        for k in sides:
            box(k*118, 0, z, 12, 168, 18, pick(iron))
    for k in sides:
        box(k*40, -84, 208, 12, 10, 112, iron[1])
        box(k*66, -92, 208, 46, 8, 92, iron[2])
        box(k*66, -97, 238, 40, 4, 8, 'b97743')
    box(0, -84, 262, 92, 10, 14, iron[1])
    for k in range(6):
        ring(58, 48, 340+k*20, 26-k, 21, brick if k < 5 else coal, 8, 20)
    b.part('torso', 'hips', (0,0,130))
    lump(0, -36, 362, 76, 70, 58, iron)
    box(0, -36, 396, 60, 56, 14, iron[1])
    box(0, -36, 408, 16, 60, 14, 'b97743')
    box(0, -73, 364, 62, 6, 14, '140d0e')
    for k in sides:
        box(k*15, -76, 364, 17, 4, 9, 'ffc754')
    for i in range(5):
        box((i-2)*13, -73, 343, 7, 6, 18, '140d0e')
    b.part('head', 'torso', (0,-20,336))
    for k, side in zip(sides, 'LR'):
        lump(k*148, 0, 296, 66, 70, 74, brick)
        box(k*148, 0, 338, 78, 82, 14, iron[1])
        for i in range(4):
            box(k*(126+i*15), 0, 352, 9, 9, 18, 'b97743')
        b.part(f'arm{side}', 'torso', (k*126,0,312))
        lump(k*158, -8, 206, 54, 56, 92, brick)
        box(k*158, -8, 226, 62, 64, 14, iron[0])
        lump(k*158, -14, 146, 66, 70, 42, iron)
        if k > 0:
            # A long fire iron, white at the tip.
            box(158, -40, 146, 15, 260, 15, iron[1])
            box(158, -180, 146, 19, 40, 19, 'ee5d26')
            box(158, -206, 146, 17, 24, 17, 'ffe9a0')
            box(158, -186, 128, 15, 15, 34, 'f4a036')
        else:
            for i in range(3):
                box(-158+(i-1)*20, -44, 132, 17, 24, 30, 'f4a036' if i == 1 else pick(iron))
        b.part(f'hand{side}', f'arm{side}', (k*154,0,254))
        lump(k*42, 0, 70, 56, 58, 52, iron)
        b.part(f'leg{side}', 'hips', (k*42,0,96))
        lump(k*44, -8, 23, 70, 86, 46, brick)
        box(k*44, -8, 40, 76, 92, 12, iron[1])
        b.part(f'shin{side}', f'leg{side}', (k*42,0,48))
    for i in range(9):
        t = i*2.4
        r = 5*math.sqrt(i)
        box(58+math.cos(t)*r, 48+math.sin(t)*r, 466+(9-i)*6, 19, 19, 32, pick(ember+['5a504a']))
    b.part('smoke', 'torso', (58,48,452))
    walk = humanoid(b, s, 20, 150, False, sway=2)

    def animate(clip, t):
        p = walk(clip, t)
        dead = ease(t, .3, .95) if clip == 'Death' else 0
        p['smoke'] = {'scale': (1-.98*dead, 1-.98*dead, max(.02, (1+.22*wave(t, 4))*(1-dead))), 'turn': (6*wave(t, 1), 8*wave(t, 1, .3), 0)}
        return p
    b.export(animate)
    return b


def wick():
    b, s = Beast('Wick'), 1.
    for k in range(6):
        ring(0, 0, 66+k*13, [10,17,21,22,21,18][k]*.62, 14, wax, 8, [10,17,21,22,21,18][k]*.8)
    for _ in range(12):
        t = random.uniform(0, math.tau)
        box(math.cos(t)*22, math.sin(t)*20, random.uniform(72,128), 8, 8, rand(18,46), wax[1])
    for k in sides:
        box(k*9, -24, 118, 11, 5, 17, '2a2030')
        box(k*9, -27, 120, 5, 3, 8, '8ff0ff')
    box(0, -24, 98, 11, 5, 13, '2a2030')
    b.part('hips', None, (0,0,100))
    box(0, 0, 148, 6, 6, 18, '3a2f2d')
    for i in range(12):
        t = i*2.4
        r = 3.6*math.sqrt(i)
        box(math.cos(t)*r, math.sin(t)*r, 158+(12-i)*4, 14, 14, 22, pick(['8ff0ff', '58c4e8', 'c8fbff', 'ffe9a0'] if i > 2 else ['ffffff']))
    b.part('flame', 'hips', (0,0,146))
    for j in range(4):
        for i in range(5):
            t = i*math.tau/5+j*.5
            r = 15-j*3
            box(math.cos(t)*r, math.sin(t)*r, 58-j*12, 12-j*2, 12-j*2, 15, pick(['5a5470', '6d6788', '474260']))
    b.part('trail', 'hips', (0,0,64))
    for k, side in zip(sides, 'LR'):
        box(k*46, -10, 92, 14, 14, 24, pick(wax))
        for i in range(3):
            box(k*46+(i-1)*7, -16, 78, 5, 8, 12, wax[1])
        box(k*46, -10, 108, 5, 5, 9, 'ffb64a')
        b.part(f'hand{side}', 'hips', (k*46,-6,92))

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        lean = -20 if clip == 'Run' else 0
        p = {'hips': {'at': (3*wave(t, 1, .2), -26*press+10*lift, 14+8*wave(t, 1)), 'turn': (lean+16*lift-26*press, 3*wave(t, 1), 0)},
             'flame': {'scale': (1+.1*wave(t, 5), 1+.1*wave(t, 4, .3), 1+.2*wave(t, 6)+.7*lift), 'turn': (-lean*1.2, 6*wave(t, 2), 0)},
             'trail': {'turn': (-lean*1.6+8*wave(t, 2), 8*wave(t, 2, .25), 24*wave(t, 1)), 'scale': 1+.06*wave(t, 3)}}
        for side, k in zip('LR', sides):
            p[f'hand{side}'] = {'at': (-k*14*press, -40*press+18*lift, 10*wave(t, 1, .25*k)+44*lift-6*press), 'turn': (-70*lift+40*press, 0, 0)}
        if clip == 'Hit':
            shock = math.sin(math.pi*t)
            p['hips'] = {'at': (0, 24*shock, 14), 'turn': (28*shock, 0, 14*shock)}
        if clip == 'Death':
            u = ease(t, .1, .8)
            p['hips'] = {'at': (0, 0, 14-88*u), 'turn': (10*u, 0, 70*u), 'scale': (1+.35*u, 1+.35*u, max(.16, 1-.84*u))}
            p['flame'] = {'scale': max(.02, 1-1.3*u)}
            p['trail'] = {'scale': max(.02, 1-u)}
            for side, k in zip('LR', sides):
                p[f'hand{side}'] = {'at': (k*20*u, -10*u, -10*u)}
        return p
    b.export(animate)
    return b


def quadruped(b, s, pairs=('fore', 'hind'), stride=30, toss=34):
    def animate(clip, t):
        p = {}
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        for i, pair in enumerate(pairs):
            for side, k in zip('LR', sides):
                phase = (i*.5+(k > 0)*.5) % 1
                step = wave(t, 1, phase) if clip == 'Run' else 0
                up = max(0, wave(t, 1, phase+.25)) if clip == 'Run' else 0
                p[f'{pair}{side}'] = {'turn': (step*stride+(12 if i else -16)*press, 0, 0)}
                p[f'{pair}{side}Foot'] = {'turn': (up*stride*(1.1 if i else -1.1)+0, 0, 0)}
        bounce = abs(wave(t, 1))*7 if clip == 'Run' else 1.5*wave(t, 1)
        p['body'] = {'at': (0, (16*lift-40*press)*s, bounce*s), 'turn': (4*wave(t, 1) if clip == 'Run' else 6*lift-7*press, 0, 0)}
        p['head'] = {'turn': (3*wave(t, 1, .2)+toss*lift*.7-toss*press, 0, 7*wave(t, .5) if clip == 'Idle' else 0)}
        if clip == 'Hit':
            shock = math.sin(math.pi*t)
            p['body'] = {'at': (0, 15*s*shock, -5*s*shock), 'turn': (6*shock, 7*shock, 0)}
            p['head'] = {'turn': (-22*shock, 0, 18*shock)}
        if clip == 'Death':
            u = ease(t, .08, .6)
            z = b.parts['body'][1].z
            p['body'] = {'at': (z*.35*u, 0, -(z-27*s)*u+7*s*math.sin(math.pi*ease(t,.6,.84))), 'turn': (0, 88*u, 0)}
            p['head'] = {'turn': (-14*u, 0, 12*u)}
            for i, pair in enumerate(pairs):
                for side in 'LR':
                    p[f'{pair}{side}'] = {'turn': ((-1 if i else 1)*18*u, 0, 0)}
        return p
    return animate


def boar():
    b, s = Beast('Thornboar'), 1.
    fur = ['5b4636', '6b5340', '4c3a2e', '77604a']
    lump(0, -22, 70, 58, 50, 58, fur)
    lump(0, 24, 64, 50, 58, 48, fur)
    for i in range(9):
        y = -44+i*12
        h = 30-abs(i-3)*3
        for x in (-10, 0, 10):
            box(x+rand(-3,3), y, 98-abs(i-2)*2+h/3-abs(x)*.5, 6, 6, h, pick(thorn))
        if i % 2:
            box(rand(-16,16), y, 98, 20, 18, 12, pick(vine))
            box(rand(-16,16), y, 108, 8, 8, 8, 'c4566f')
    b.part('body', None, (0,0,62))
    lump(0, -62, 68, 42, 36, 44, fur)
    box(0, -88, 58, 26, 26, 26, fur[1])
    box(0, -103, 58, 24, 8, 20, 'c98f7d')
    for k in sides:
        box(k*6, -108, 60, 5, 3, 6, '2b1f1f')
        box(k*16, -78, 80, 8, 6, 8, '1d1719')
        box(k*16, -81, 82, 3, 3, 4, 'ffb347')
        box(k*17, -58, 98, 12, 8, 20, fur[2])
        box(k*17, -98, 52, 8, 9, 10, 'efe4c8')
        box(k*22, -102, 62, 7, 8, 18, 'efe4c8')
        box(k*24, -102, 75, 5, 6, 10, 'fff7e0')
    b.part('head', 'body', (0,-46,70))
    box(0, 58, 72, 7, 14, 7, fur[0])
    box(3, 68, 68, 9, 8, 14, thorn[0])
    b.part('tail', 'body', (0,52,72))
    for pair, y in (('fore', -28), ('hind', 34)):
        for k, side in zip(sides, 'LR'):
            lump(k*18, y, 38, 17, 21, 30, fur)
            b.part(f'{pair}{side}', 'body', (k*18,y,50))
            box(k*18, y, 14, 13, 14, 24, fur[2])
            box(k*18, y-2, 4, 15, 18, 9, '2b2324')
            b.part(f'{pair}{side}Foot', f'{pair}{side}', (k*18,y,26))
    b.export(quadruped(b, s))
    return b


def briarling():
    b, s = Beast('Briarling'), .9
    for i in range(34):
        z = 1-2*(i+.5)/34
        r = math.sqrt(1-z*z)
        t = i*2.4
        x, y, h = 27*r*math.cos(t), 27*r*math.sin(t), 58+25*z
        box(x, y, h, 19, 19, 17, pick(vine+thorn[:1]))
        if i % 3 == 0:
            box(x*1.42, y*1.42, h+z*9, 6, 6, 13, 'd9c79a')
        if i % 7 == 2:
            box(x*1.3, y*1.3, h+5, 11, 11, 11, pick(['c4566f', '8b2f4a']))
    for k in sides:
        box(k*10, -37, 62, 10, 5, 12, '1d1719')
        box(k*10, -40, 63, 5, 3, 7, 'ffe36b')
    for i in range(5):
        box((i-2)*7, -37, 47+(i % 2)*4, 5, 6, 8, 'efe4c8')
    b.part('body', None, (0,0,56))
    for i in range(6):
        t = i*math.tau/6
        box(math.cos(t)*18, -2+math.sin(t)*18, 92, 17, 17, 9, pick(['c4566f', 'd9718a', 'a33b56']))
        box(math.cos(t+.5)*10, -2+math.sin(t+.5)*10, 98, 13, 13, 9, 'e994a4')
    box(0, -2, 102, 12, 12, 10, 'ffda63')
    b.part('head', 'body', (0,0,84))
    for pair, y in (('fore', -18), ('hind', 20)):
        for k, side in zip(sides, 'LR'):
            for j in range(3):
                box(k*(24+j*7), y*(1+.18*j), 42-j*7, 12, 12, 15, pick(thorn))
            b.part(f'{pair}{side}', 'body', (k*20,y,46))
            for j in range(3):
                box(k*(42+j*2), y*1.5, 22-j*8, 10-j*2, 10-j*2, 12, pick(thorn))
            b.part(f'{pair}{side}Foot', f'{pair}{side}', (k*40,y*1.45,27))
    for k, side in zip(sides, 'LR'):
        for j in range(6):
            box(k*(30+j*4), -20-j*13, 66+18*math.sin(j*.6), 11-j, 15, 11-j, pick(vine))
            if j % 2:
                box(k*(30+j*4), -20-j*13, 76+18*math.sin(j*.6), 5, 5, 8, 'd9c79a')
        b.part(f'whip{side}', 'body', (k*28,-18,66))
    walk = quadruped(b, s, stride=26, toss=16)

    def animate(clip, t):
        p = walk(clip, t)
        hit = strike(t) if clip == 'Attack' else 0
        for side, k in zip('LR', sides):
            p[f'whip{side}'] = {'turn': (8*wave(t, 1, .2*k)-74*max(0,-hit)+26*max(0,hit), 0, k*(8*wave(t, 1)+24*max(0,-hit)-14*max(0,hit)))}
        return p
    b.export(animate)
    return b


def white_muzzle():
    """The brindle wolf's frame, grown and gone white about the face."""
    source = folder.parent/'Wolves'
    lines = (source/'Brindle.txt').read_text().split('\n')
    (folder/'WhiteMuzzle.txt').write_text('\n'.join(l.replace('Brindle', 'WhiteMuzzle') for l in lines))
    data = (source/'Brindle.poses').read_bytes()
    (folder/'WhiteMuzzle.poses').write_bytes(data)
    for path in source.glob('Brindle.*.vxm'):
        raw = bytearray(path.read_bytes())
        part = path.name.split('.')[1]
        for at in range(4, len(raw), 40):
            r, g, b = raw[at+36:at+39]
            light = (r*3+g*5+b*2)/2550
            frost = .94 if part in ('head', 'jaw', 'earL', 'earR') else .86 if part in ('neck', 'tip') else .74
            if part == 'head' and r > g*1.9 and light > .2:
                continue
            tone = min(1, .3+light*1.7)
            for i, c in enumerate((232, 236, 240)):
                raw[at+36+i] = round(raw[at+36+i]*(1-frost)*.85+c*tone*frost+c*.05)
        (folder/path.name.replace('Brindle', 'WhiteMuzzle')).write_bytes(raw)


if __name__ == '__main__':
    random.seed(611)
    herd = [
        crab('KilnCrab', 1., clay, '4d6f78', ['8f4a35', 'b5673f', '6d3a2e']),
        crab('Glazeback', 1.75, ['2f7f86', '3a929a', '27707a', '49a7a8'], 'ffc573', ['5b6f8a', '6f86a3', '465a72'], True),
        claykin(), golem(), wick(), boar(), briarling(), cinderling(), keeper(),
    ]
    white_muzzle()
    print('Creatures:', *(f'{b.name} {len(b.order)}' for b in herd))

    if '--preview' in sys.argv:
        from blocks import rgba
        ink = bpy.data.worlds.new('Grey')
        ink.color = (.42, .46, .5)
        scene.world = ink
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
        sun.data.energy = 3.2
        sun.rotation_euler = (.6, -.5, -.3)
        scene.collection.objects.link(sun)
        row = 0
        animations = {}
        for index, b in enumerate(herd):
            # Rest pose in front, the blow behind it.
            for obj_name in b.order:
                parent, pivot, obj = b.parts[obj_name]
                total = Vector(pivot)
                obj.location = total+Vector((row+150, 0, 0))
            row += 210+(170 if b.name in ('PitGolem', 'OvenKeeper', 'Glazeback') else 0)
        camera = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
        scene.collection.objects.link(camera)
        scene.camera = camera
        camera.data.type = 'ORTHO'
        camera.data.ortho_scale = row+260
        camera.data.clip_end = 9000
        aim = Vector((row/2+20, 0, 170))
        camera.location = aim+Vector((700, -2600, 1100))
        camera.rotation_euler = (aim-camera.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.engine = 'CYCLES'
        scene.cycles.samples = 12
        scene.render.resolution_x, scene.render.resolution_y = 2000, 620
        scene.render.filepath = str(here/'Lineup.png')
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(here/'Monsters.blend'), compress=True)
