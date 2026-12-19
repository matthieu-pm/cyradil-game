import bpy
import retarget
from mathutils import Matrix, Vector
from blocks import mesh, scene, dark, wine, gold, teal, jade, brass
from kit import (
    box,
    ball,
    bark,
    beam,
    bone,
    borrow,
    coal,
    cream,
    disc,
    gem,
    honey,
    hoop,
    ice,
    lake,
    place,
    red,
    rod,
    sides,
    silver,
    steel,
    white,
    wood,
)
from armory import weapon

# Coat, hood, cape, footwear, hair, held item, complexion, hair dye.
costumes = {
    'CharArcherLongbow': (0, 0, 0, 0, 0, 'Bows', 'edb67a', honey),
    'CharCourtWizard': (32, 1, 1, 1, 1, 'Staff', 'cd855c', white),
    'CharCrossbowman': (12, 7, 9, 0, 3, 'Crossbows', 'b4714e', bark),
    'CharExecutioner': (19, 2, 10, 2, 3, 'Axes', '9f5b3e', coal),
    'CharKingSovereign': (27, 28, 20, 2, 0, 'Blades', 'f2ac72', honey),
    'CharKnightPaladin': (21, 16, 15, 2, 3, 'Blades', 'ae6543', coal),
    'CharQueenRegent': (31, 30, 29, 1, 1, 'Scepter', 'd08759', white),
    'CharRoyalGuard': (13, 22, 26, 2, 3, 'Lances', 'f3bf85', bark),
    'CharSquireSpearman': (6, 18, None, 0, 0, 'Polearms', 'ec9864', wood),
    'NpcBlacksmith': (7, None, None, 0, 3, 'Hammer', '955234', coal),
    'NpcInnkeeper': (18, None, 4, 0, 2, 'Mug', 'f6b777', red),
    'NpcJester': (11, None, 7, 1, 0, 'Bells', 'db925f', bark),
    'NpcMonkCleric': (22, 11, 17, 1, 3, 'Scepter', 'b57450', bone),
    'NpcSiegeEngineer': (5, 8, 13, 0, 2, 'Pick', 'c67b4c', dark),
}
T = Matrix.Translation


def person(name, part):
    coat, hat, cape, boot, hair, item, skin, dye = costumes[name]
    sex = int('Queen' in name or 'Innkeeper' in name or 'Engineer' in name)
    borrow(f'Tunic{coat}{sex}')
    if coat < 3:
        borrow(f'Belt{sex}')
    if cape is not None:
        borrow(f'Cape{cape}')
    precious = item in ('Scepter', 'Staff', 'Blades', 'Bells', 'Lances')
    metal = gold if precious else silver
    stone_color = ice if precious else wine if item in ('Hammer', 'Axes', 'Pick') else jade
    if item in ('Bows', 'Crossbows'):
        with place(-16, 14, 118, ry=-23):
            disc(0, 0, 0, 8, 56, bark, 8)
            for z in (-24, 24):
                disc(0, 0, z, 9, 5, brass, 8)
            for x in (-5, 0, 5):
                rod((x, 0, 24), (x, 0, 44 + x), 1, 1, honey, 5)
                box(x, 0, 41 + x, 4, 3, 10, cream if x else wine)
    elif item in ('Hammer', 'Mug', 'Pick'):
        with place(-17, -9, 100, rz=-34):
            box(0, 0, 0, 14, 8, 16, bark)
            box(0, -4, 4, 15, 4, 8, wood)
            box(0, -7, 2, 4, 3, 5, brass)
    else:
        for s in sides:
            beam((0, -15, 125), (s * 12, -8, 140), 2.3, metal)
        gem(0, -15, 125, 5.5, metal)
        gem(0, -18, 125, 3.8, stone_color)
    part('Body', (0, 0, 100))
    if cape is not None:
        with place(0, 14, 113):
            borrow(f'Train{cape}')
        part('Cape', (0, 14, 113))
    borrow('Face', skin)
    borrow('Eyes')
    borrow(f'Hair{hair}', dye)
    if 'Archer' in name or sex:
        borrow('Ears', skin)
    if any(v in name for v in ('King', 'Wizard', 'Monk', 'Blacksmith')):
        borrow('Beard', dye)
    if hat is not None:
        borrow(f'Hood{hat}')
    if 'Jester' in name:
        for i in (-1, 0, 1):
            p = (i * 27, 1, 197 - abs(i) * 9)
            rod((i * 8, 0, 178), p, 12, 4, [wine, lake, teal][i + 1])
            rod(p, (i * 31, -2, p[2] - 14), 5, 1, gold)
            ball(i * 31, -2, p[2] - 14, 4, 4, 4, gold)
    part('Head', (0, 0, 148))
    for i, s in enumerate(sides):
        for key, source, pivot in [
            ('Panel', f'Panel{coat}{i}', (0, -10, 104)),
            ('Leg', 'Thigh', (11 * s, 0, 101)),
            ('Shin', f'Boot{boot}', (11 * s, 0, 53)),
            ('Foot', f'Foot{boot}', (11 * s, 0, 11)),
            ('Arm', f'Sleeve{coat}', ((18 - sex) * s, 0, 140)),
            ('Hand', f'Glove{boot}', ((23 - sex) * s, -2, 111)),
        ]:
            with place(*pivot):
                borrow(source, mirror=s < 0 and key != 'Panel')
                if key == 'Hand':
                    disc(s * 3, -3, -9, 8.35, 4, brass if precious else steel, 8)
                    box(s * 4, -11, -9, 4, 3, 4, metal)
            part(key + str(i), pivot)
    grip = (30 - sex, -11, 91)
    with place(*grip):
        if item in ('Staff', 'Scepter'):
            borrow('Weapon0' if item == 'Staff' else 'Weapon2')
        elif item == 'Mug':
            disc(4, 0, 6, 9, 19, wood)
            disc(4, 0, 16, 10, 4, cream)
            for z in (-1, 12):
                disc(4, 0, z, 10, 3, brass)
            with place(-4, 0, 6, rx=90):
                hoop(0, 0, 0, 7, 2, 3, steel, 8)
        elif item == 'Bells':
            disc(0, 0, 11, 2, 48, brass)
            for x in (-9, 0, 9):
                beam((0, 0, 22), (x, 0, 36), 3, wine)
                gem(x, 0, 39, 4, gold)
        elif item == 'Pick':
            disc(0, 0, 10, 3, 72, wood)
            for s in sides:
                rod((0, 0, 43), (23 * s, 0, 35), 6, 0.4, silver)
        else:
            weapon(item, strung=False)
    part('Held', grip)
    if item == 'Bows':
        rod((0, 0, 0), (0, -64, 0), 1, 1, honey, 5)
        rod((0, -63, 0), (0, -73, 0), 3.7, 0.1, silver, 4)
        for s in sides:
            box(0, -6, 2 * s, 2, 10, 3, cream)
        part('Arrow', (0, 0, 0))
        for i in range(2):
            disc(0, 0, 0.5, 0.5, 1, cream, 4)
            part('String' + str(i), (0, 0, 0))


def build(group, name, origin, clips):
    actor = bpy.data.collections.new(name)
    actor['origin'] = origin
    group.children.link(actor)
    parts, pivots = {}, {}

    def part(key, pivot):
        obj = mesh(name + '.' + key)
        scene.collection.objects.unlink(obj)
        actor.objects.link(obj)
        obj.data.transform(T(-Vector(pivot)))
        obj.rotation_mode = 'QUATERNION'
        parts[key] = obj
        pivots[key] = Vector(pivot)

    person(name, part)

    item = costumes[name][5]
    actions = retarget.actions(name, item)
    for key, seq in actions.items():
        actor['UAL ' + key] = ' + '.join(
            'UAL' + str(retarget.library[action]['volume']) + ' / ' + action for action in seq
        )
    bounds = {
        key: [Vector(v) for v in {tuple(point.co) for point in obj.data.vertices}]
        for key, obj in parts.items()
    }
    frame = 1
    for clip, count in clips:
        for i in range(count):
            matrices, clearance = retarget.motion(actions, item, pivots, clip, i / (count - 1))
            if clip == 'Run':
                retarget.gather_hem(matrices, bounds)
            low = min((m @ v).z for k, m in matrices.items() for v in bounds[k])
            for mat in matrices.values():
                mat[2][3] += clearance - low
            for key, obj in parts.items():
                pos, q, s = matrices[key].decompose()
                q.make_compatible(obj.rotation_quaternion)
                obj.location = pos + origin
                obj.rotation_quaternion = q
                obj.keyframe_insert(data_path='location', frame=frame)
                obj.keyframe_insert(data_path='rotation_quaternion', frame=frame)
                if key.startswith(('Arrow', 'String', 'Panel')):
                    obj.scale = s
                    obj.keyframe_insert(data_path='scale', frame=frame)
            frame += 1
