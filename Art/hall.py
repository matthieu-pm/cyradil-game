from math import cos, radians, sin
from mathutils import Euler, Vector

from blocks import (box, block, verts, pick, rand, crest, light, oak, iron, dark,
                    wine, teal, jade, gold, brass, moss)

timber = ['91533b', 'ae6842', '99593c', '814535', 'a36143']
pages = 'edd199'
sides = (-1, 1)


def place(start, x, y, z=0, pitch=0, roll=0, yaw=0):
    rotation = Euler(tuple(map(radians, (pitch, roll, yaw)))).to_matrix()
    origin = Vector((x, y, z))
    verts[start:] = [rotation @ Vector(v) + origin for v in verts[start:]]


def ivy(x, y, z, lengths):
    for i, length in enumerate(lengths):
        for j in range(length):
            box(x+i*13+rand(-4, 4), y, z-j*12, 16, 10, 15, pick(moss))


def candles(x, y, z):
    for i, h in enumerate([20, 33, 14]):
        a, b = x+i*12-12, y+5*(i%2)
        box(a, b, z+h/2, 9, 9, h, 'edc89b')
        box(a, b, z+h+5, 6, 6, 10, 'fff190')
    light((x, y-15, z+55), 'ffac52', 120, 25)


def mission_board(x, y, restored=False):
    block(x, y, 254, 67, 236)
    for s in sides:
        box(x+s*112, y, 109, 20, 22, 218, dark)
        box(x+s*112, y, 10, 34, 79, 20, oak[0])
        box(x+s*112, y, 28, 24, 25, 16, iron)
    panel = len(verts)
    for i in range(-5, 6):
        h = 146 if restored or i not in (-4, -3, 5) else rand(105, 132)
        box(i*19, 0, 148-h/2, 18, 12, h, pick(['573534', '643c32', '603735']))
    for s in sides:
        box(s*112, -5, 73, 21, 21, 153, oak[2])
        for z in [8, 134]:
            box(s*112, -17, z, 23, 5, 21, iron)
            box(s*112, -21, z, 7, 4, 7, brass)
    box(12, -6, 0, 193, 26, 13, timber[1])
    box(0, -4, 159, 262, 28, 49, dark)
    box(0, -19, 159, 241, 5, 40, teal)
    box(-9, -5, 188, 260, 37, 10, oak[2])
    letters = {
        'M': (17, 27, 21, 17, 17), 'I': (7, 2, 2, 2, 7),
        'S': (15, 16, 14, 1, 30), 'O': (14, 17, 17, 17, 14),
        'N': (17, 25, 21, 19, 17),
    }
    left = -105
    for letter in 'MISSIONS':
        width = 3 if letter == 'I' else 5
        for row, bits in enumerate(letters[letter]):
            for i in range(width):
                if bits & (1 << (width-1-i)):
                    box(left+i*5, -23, 169-row*5, 5, 4, 5, gold)
        left += (width+1)*5
    for a, b in [(-76, 110), (18, 98), (83, 106), (61, 43), (-29, 59)]:
        box(a, -8, b, 5, 5, 5, brass)
    if restored:
        for a, b in [(-52, 77), (46, 70)]:
            box(a, -10, b, 75, 4, 101, pages)
            box(a, -13, b+43, 6, 4, 6, brass)
            box(a, -13, b+24, 50, 3, 7, wine)
            for i in range(4):
                box(a, -13, b+9-i*9, 47-i*3, 3, 4, oak[0])
            box(a+17, -14, b-34, 13, 4, 13, wine)
        place(panel, x, y-28, 61, pitch=-13)
        return
    ivy(-136, -27, 189, [4, 8, 2])
    ivy(119, -26, 189, [3, 6])
    place(panel, x, y-28, 61, pitch=-13)
    splinter = len(verts)
    box(0, 0, 0, 85, 16, 12, timber[1])
    place(splinter, x-76, y-44, 27, roll=-31)


def counter(x, y, count, broken):
    width = count*30
    block(x, y, width, 90, 105)
    box(x, y, 48, width-26, 62, 92, dark)
    for i in range(count):
        a = x+(i-(count-1)/2)*30
        h = broken.get(i, 86)
        if h:
            box(a, y-34, 97-h/2, 28, 11, h, pick(oak))
        if h != 86:
            piece = len(verts)
            box(0, 0, 0, 76-h, 25, 8, pick(timber))
            place(piece, a, y-65, 5, yaw=rand(22, 63))
    for s in sides:
        box(x+s*(width/2-14), y, 48, 23, 83, 96, dark)
        box(x+s*(width/2-14), y-42, 69, 19, 5, 28, brass)
        box(x+s*(width/2-14), y-46, 69, 8, 5, 8, iron)
    for z in [11, 86]:
        box(x, y-40, z, width-4, 12, 12, oak[0])
    for i, loss in enumerate([53, 17, 0, 6] if broken else [0]*4):
        box(x-loss/2, y-36+i*24, 100, width+13-loss, 23, 12, pick(timber))
    box(x+width/2-24, y-34, 92, 48, 15, 6, brass)


def reception(x, y, restored=False):
    counter(x, y, 11, {} if restored else {1: 30, 2: 0, 8: 59})
    for i, length in enumerate([52, 60, 68, 68, 60, 52] if restored else [52, 69, 65, 48, 54, 35]):
        a = x-45+i*18
        box(a, y, 108, 18, 100, 4, teal)
        box(a, y-50, 110-length/2, 18, 5, length, teal)
        box(a, y-53, 113-length, 18, 3, 6, brass)
    crest(x, y-55, 81, 5)
    book = len(verts)
    box(0, 0, 0, 75, 53, 6, wine)
    for s in sides:
        box(s*17, 0, 5, 32, 47, 7, pages)
        for j in range(5):
            box(s*16, j*7-13, 9, rand(12, 24), 2, 1, oak[1])
    box(5, -19, 10, 4, 26, 2, wine)
    place(book, x, y-3, 113, yaw=-9)
    box(x+55, y+19, 115, 18, 18, 18, iron)
    quill = len(verts)
    box(0, 0, 23, 3, 3, 46, gold)
    box(0, 0, 36, 12, 4, 26, pages)
    place(quill, x+55, y+19, 121, roll=27)
    for z, w, h, tint in [(109, 35, 6, dark), (114, 31, 5, brass),
                          (121, 24, 10, gold), (129, 16, 6, brass), (135, 7, 7, gold)]:
        box(x+102, y-10, z, w, w, h, tint)
    candles(x-105, y, 106)
    for i in range(4):
        box(x-68, y+27, 111+i*10, 35, 41, 10, pick([wine, teal, brass]))

    block(x, y+285, 242, 57, 175)
    box(x, y+300, 85, 235, 16, 170, dark)
    for i in range(5):
        box(x, y+282, i*42+5, 246, 52, 10, pick(oak))
    for i in range(6):
        h = 86 if not restored and i == 4 else 168
        box(x+i*46-115, y+282, h/2, 8, 48, h, oak[0])
    for i, j in [(0, 1), (2, 2), (3, 0), (1, 3), (4, 1)]:
        for k in range(rand(1, 3)):
            box(x+i*46-92, y+270, j*42+14+k*8, 32, 34, 7, pick([wine, teal, pages]))
    if restored:
        for i in range(5):
            for k in range(4):
                box(x+i*46-106+k*9, y+269, 148, 8, 24, 29, pick([teal, jade, wine, brass]))
        return
    ivy(x+71, y+251, 175, [2, 5, 4, 8])


def bottle(x, y, z):
    tint = pick([jade, '597641', 'a54839', '428776', 'bc662a'])
    h = rand(19, 30)
    box(x, y, z+h/2, 16, 16, h, tint)
    box(x, y, z+h+7, 8, 8, 14, tint)
    box(x, y, z+h+15, 11, 11, 5, brass)
    box(x, y-8, z+11, 12, 2, 10, pages)


def mug(x, y, z):
    box(x, y, z+12, 19, 19, 24, brass)
    box(x, y, z+24, 21, 21, 4, 'c2b9a2')
    box(x, y, z+26, 15, 15, 2, dark)
    for h in [6, 19]:
        box(x+14, y, z+h, 10, 5, 4, 'c2b9a2')
    box(x+18, y, z+12, 4, 5, 16, 'c2b9a2')


def bar(x, y, restored=False):
    counter(x, y, 17, {} if restored else {3: 16, 4: 0, 5: 43, 13: 0, 14: 66})
    candles(x+154, y, 106)
    mug(x-149, y-15, 106)
    mug(x+40, y-8, 106)
    for a in [-205, -71, -47]:
        bottle(x+a, y+22, 106)
    if restored:
        bottle(x+193, y+18, 106)
    if not restored:
        fallen = len(verts)
        bottle(0, 0, 0)
        place(fallen, x+193, y+18, 114, roll=90, yaw=-23)
    for a in ([-160, 34, 169] if restored else [-160, 34]):
        block(x+a, y-108, 54, 54, 71)
        for i, j in [(-16, 16), (16, 16), (-16, -16)]:
            box(x+a+i, y-108+j, 31, 10, 10, 62, dark)
        box(x+a, y-108, 62, 53, 53, 12, oak[2])
        box(x+a, y-108, 70, 47, 46, 8, wine)
    if not restored:
        stool = len(verts)
        for a in [-16, 16]:
            box(a, -16, 31, 10, 10, 62, dark)
        box(0, 0, 62, 53, 53, 12, oak[2])
        box(0, 0, 70, 47, 46, 8, wine)
        place(stool, x+133, y-127, 27, roll=90, yaw=14)
        block(x+169, y-118, 74, 54, 53)
    back = y+255
    block(x, back, 506, 107, 178)
    for a in [-177, -56]:
        box(x+a, back, 16, 111, 93, 32, dark)
        for w, h in [(79, 109), (100, 86), (112, 54)]:
            box(x+a, back, 83, w, 94, h, pick(timber))
            box(x+a, back-47, 83, w-15, 8, h-15, oak[0])
            for b in [-36, 35]:
                box(x+a, back+b, 83, w+5, 12, h+5, iron)
        for i in range(-2, 3):
            box(x+a+i*16, back-52, 83, 15, 4, 87-abs(i)*15, timber[i])
        box(x+a, back-63, 71, 16, 31, 14, brass)
        box(x+a, back-77, 65, 12, 13, 23, gold)
    for a in [18, 241]:
        box(x+a, back, 92, 16, 74, 184, dark)
    for j in range(3):
        h = j*71+31
        w = 151 if j == 1 else 235
        box(x+10+w/2, back, h, w, 70, 13, oak[2])
        for i in range(41, w-15, 25):
            if rand(0, 2):
                bottle(x+i, back-12, h+7)
    if not restored:
        ivy(x+204, back-39, 183, [3, 7, 4, 9])


def chair(x, y, angle, tipped=False):
    start = len(verts)
    for s in sides:
        h = 104 if s < 0 or tipped else 69
        box(s*23, 24, h/2, 10, 10, h, oak[0])
        if s < 0 or not tipped:
            box(s*23, -22, 23, 10, 10, 46, oak[0])
    for i in [-1, 0, 1]:
        if i or not tipped:
            box(i*19, 0, 48, 18, 54, 10, pick(timber))
    box(0, 24, 64, 49, 8, 10, timber[1])
    rail = len(verts)
    box(0, 0, 0, 56, 10, 16, oak[2])
    place(rail, -2, 24, 96 if tipped else 84, roll=0 if tipped else 26)
    if tipped:
        place(start, x, y, 29, roll=90, yaw=angle)
        block(x+round(50*cos(radians(angle))), y+round(50*sin(radians(angle))), 98, 56, 57)
    else:
        place(start, x, y, yaw=angle)
        block(x, y, 56, 56, 99)


def broken_table(x, y, angle, collapse, drink=mug):
    start = len(verts)
    for s in sides:
        half = len(verts)
        for t in sides:
            h = 18 if collapse and s > 0 else 78
            box(97*s, t*38, 78-h/2, 18, 18, h, dark)
            box(97*s, t*38, 82-h, 21, 21, 8, brass)
        box(97*s, 0, 66, 22, 107, 16, oak[0])
        for i in range(-2, 3):
            if s > 0 and i == -1:
                continue
            edge = rand(7, 57)
            length = 137-edge
            box(s*(137-length/2), 24*i, 81, length, 23, 12, pick(timber))
            box(s*(edge-6), 24*i+5, 81, 13, 11, 12, brass)
            box(s*97, 24*i, 87, 5, 5, 2, iron)
        if collapse and s > 0:
            place(half, -37, -5, 6, roll=31, yaw=-6)
    if collapse:
        box(-48, 0, 37, 19, 62, 74, oak[0])
        box(-36, 0, 61, 93, 15, 18, oak[0])
    else:
        box(0, 0, 65, 216, 18, 19, oak[0])
        for i, length in enumerate([20, 33, 22, 12]):
            a = 70+i*14
            box(a, 27, 89, 14, 67, 4, wine)
            box(a, 60, 89-length/2, 14, 4, length, wine)
    for i in range(3):
        shard = len(verts)
        box(0, 0, 0, rand(48, 106), 16, 8, pick(timber))
        place(shard, -6+i*22, -85+i*33, 5+i*4, yaw=rand(29, 66))
    drink(-87, 8, 87)
    place(start, x, y, yaw=angle)
    block(x, y, 270, 120, 87)


def furnish():
    mission_board(-400, 540)
    reception(-732, 316)
    bar(660, 341)
    broken_table(-420, -418, -6, True)
    chair(-525, -314, 16)
    chair(-219, -432, -79)
    chair(-441, -541, -16, tipped=True)
    broken_table(412, -317, 6, False)
    chair(352, -426, 164)
    chair(453, -189, 23, tipped=True)
    broken_table(781, -78, -8, True, bottle)
    chair(728, 41, -21)
    chair(841, -202, 189)


def restored_furniture():
    mission_board(-400, 540, True)
    reception(-732, 316, True)
    bar(660, 341, True)
    for x, y in [(-441, -410), (405, -355)]:
        block(x, y, 270, 120, 91)
        for side in sides:
            for t in sides:
                box(x+side*104, y+t*39, 43, 22, 21, 86, dark)
                box(x+side*104, y+t*39, 9, 28, 26, 13, brass)
            chair(x+side*62, y-112, 180)
            chair(x+side*62, y+112, 0)
            mug(x+side*81, y+17, 90)
            box(x, y+side*50, 72, 254, 15, 20, dark)
        for i in range(-2, 3):
            box(x, y+i*24, 84, 270, 23, 12, timber[i])
        box(x, y, 92, 82, 126, 4, teal)
        box(x, y-61, 70, 82, 5, 47, teal)
        crest(x, y-65, 70, 5)
        candles(x, y, 94)
    for side in sides:
        for y in range(-680, 681, 80):
            box(960*side, y, 72, 30, 79, 144, pick(oak))
        for z in [18, 143]:
            box(955*side, 0, z, 46, 1480, 14, brass)
        for x in [220, 612]:
            for y in range(-670, 671, 60):
                box(x*side, y, 1, 7, 57, 2, brass)


def staircase():
    for i in range(14):
        y, z = i*32, (i+1)*14
        box(0, y, z/2, 214, 32, z, dark)
        box(0, y, z-6, 222, 34, 12, pick(timber))
        box(0, y, z+1, 127, 32, 2, wine)
        for side in sides:
            box(side*56, y, z+2, 6, 32, 2, gold)
            box(side*101, y, z+38, 12, 12, 76, oak[1])
            box(side*101, y, z+77, 18, 34, 11, brass)
            if i in (0, 13):
                box(side*101, y, z+49, 25, 25, 99, dark)
                box(side*101, y, z+101, 29, 29, 14, brass)
                box(side*101, y, z+119, 19, 19, 22, gold)
    box(0, 435, 140, 214, 12, 280, dark)
    crest(0, 426, 240, 8)


def writing_desk():
    for side in sides:
        box(side*97, 0, 45, 54, 91, 90, dark)
        for z in [22, 53]:
            box(side*97, -48, z, 45, 8, 24, oak[2])
            box(side*97, -55, z, 10, 7, 7, brass)
        box(side*97, 0, 6, 62, 97, 12, brass)
    for i in range(-2, 3):
        box(0, i*20, 91, 274, 19, 12, timber[i])
    box(0, 0, 99, 114, 106, 4, teal)
    box(0, -53, 78, 114, 4, 47, teal)
    crest(0, -56, 76, 5)
    box(0, -8, 104, 79, 58, 7, wine)
    for side in sides:
        box(side*18, -8, 110, 35, 54, 6, pages)
        for i in range(5):
            box(side*18, -25+i*8, 114, 24, 2, 2, dark)
    for i in range(5):
        box(-92, 12, 104+i*12, 43, 61, 11, pick([wine, teal, brass]))
    candles(97, 0, 97)
    box(49, 24, 107, 17, 17, 18, iron)
    pen = len(verts)
    box(0, 0, 21, 4, 4, 44, gold)
    box(0, 0, 40, 13, 4, 28, pages)
    place(pen, 49, 24, 111, roll=29)
