pivots = dict(body=(0, 0, 83), neck=(0, -42, 91), head=(0, -71, 108),
              jaw=(0, -88, 102), tail=(0, 55, 87), tip=(0, 89, 61),
              earL=(-14, -74, 124), earR=(14, -74, 124))
front = [(18, -44, 84), (18, -33, 50), (18, -46, 14)]
rear = [(17, 43, 82), (17, 22, 51), (17, 52, 26), (17, 45, 12)]
legs = chains(front, rear)

ink, coal, smoke = '201e2b', '393945', '575866'
gray, frost, pearl = '80838f', 'afb2b7', 'd8d6ca'
cream, sand, tooth = 'f7e6c9', 'c5b39f', 'fff3d9'


def coat(profiles, bands):
    last = None
    n = 2*len(bands)
    for y, z, width, height in profiles:
        ring = [(width*sin(i*tau/n), y, z+height*cos(i*tau/n)) for i in range(n)]
        if last:
            for i in range(n):
                j = (i+1) % n
                poly([last[i], last[j], ring[j], ring[i]], bands[min(i, n-i-1)])
        else:
            poly(ring[::-1], bands[0])
        last = ring
    poly(last, bands[-1])


def tuft(root, end, width, depth, color, shadow):
    axis = Vector(end)-Vector(root)
    u = axis.cross(Vector((0, 0, 1))).normalized()
    v = axis.normalized().cross(u)
    center = Vector(root)
    base = [center+u*width, center+v*depth, center-u*width, center-v*depth]
    poly(base[::-1], shadow)
    for i in range(4):
        poly((base[i-1], base[i], end), color if i in (0, 3) else shadow)


coat([(-64, 81, 11, 16), (-49, 80, 24, 30), (-26, 79, 26, 31),
      (-4, 80, 23, 26), (21, 84, 18, 19), (43, 82, 22, 23),
      (56, 83, 16, 17), (63, 85, 8, 10)], [coal, smoke, gray, frost, sand, pearl])
for s in (-1, 1):
    for x, y, z, length in [(10, -37, 107, 30), (19, -32, 99, 32),
                             (24, -23, 91, 24), (15, 17, 96, 29)]:
        tuft((s*x, y, z), (s*(x-2), y+length, z-6), 4, 4, frost, gray)
    tuft((s*16, -45, 96), (s*28, -10, 70), 8, 9, gray, smoke)
part('body')

loft([(58, 10, 12, 0, -49), (76, 25, 23, 0, -47), (96, 27, 26, 0, -49),
      (112, 22, 23, 0, -57), (122, 15, 14, 0, -65)], [sand, gray, smoke, gray])
loft([(52, 2, 2, 0, -59), (73, 16, 13, 0, -59), (91, 20, 15, 0, -64),
      (108, 13, 13, 0, -69)], [sand, pearl, cream])
for s in (-1, 1):
    tuft((s*16, -64, 90), (s*21, -64, 64), 8, 8, pearl, sand)
    tuft((s*22, -58, 103), (s*33, -36, 76), 11, 10, frost, gray)
    tuft((s*19, -59, 110), (s*30, -27, 94), 9, 10, gray, smoke)
    tuft((s*12, -54, 114), (s*20, -23, 108), 7, 9, frost, smoke)
tuft((0, -57, 116), (0, -21, 114), 11, 6, smoke, coal)
part('neck')

coat([(-102, 110, 9, 8), (-95, 111, 16, 15), (-83, 111, 23, 20),
      (-70, 111, 21, 18), (-59, 109, 13, 12)], [smoke, gray, gray, frost, pearl, cream])
coat([(-121, 106, 7, 4), (-115, 107, 10, 6), (-100, 108, 12, 8),
      (-91, 108, 15, 10)], [gray, frost, cream, cream, sand, ink])
loft([(104, 5, 3, 0, -121), (109, 8, 5, 0, -120),
      (113, 6, 4, 0, -119)], [ink, coal], 8)
oval((0, -108, 101), (9, 14, 2.3), ink)
for s in (-1, 1):
    tuft((s*16, -83, 114), (s*34, -66, 104), 11, 10, frost, gray)
    tuft((s*15, -85, 107), (s*31, -71, 93), 10, 9, pearl, sand)
    tuft((s*13, -88, 104), (s*22, -75, 88), 9, 7, cream, sand)
    rod((s*7, -114, 103), (s*7.5, -113, 94), 2.3, .25, tooth)
    rod((s*9, -105, 102), (s*9, -105, 97), 1.7, .2, tooth)
    oval((s*4, -124, 109), (2, 1, 1.3), ink, 6)

    def marking(points, offset, color):
        plane = [(s*x, -98.8+.65*(x-12)-offset, z) for x, z in points]
        patch(plane, color)
        if offset == 0:
            bridge(plane, [(x, y+7, z) for x, y, z in plane], smoke)

    marking([(5, 116), (19, 122), (17, 114), (11, 110), (7, 109)], 0, coal)
    marking([(6, 115), (18, 119), (16, 114), (11, 112), (8, 112)], .45, ink)
    marking([(8, 115), (15.5, 117.6), (14, 114), (11, 113), (9, 113.5)], .8, 'ffb53d')
    marking([(10.4, 116), (13, 117), (12.6, 114), (11, 113.6)], 1, ink)
    marking([(12, 116), (13.5, 116.5), (13.4, 115.3), (12, 115)], 1.2, tooth)
    tuft((s*15, -95, 121), (s*5, -104, 115), 4, 3.2, frost, smoke)
part('head')

coat([(-119, 98, 6, 2), (-113, 97, 8, 3), (-95, 97, 11, 5),
      (-84, 99, 12, 6)], [ink, ink, sand, cream, cream])
oval((0, -106, 99), (6.8, 12, 1.5), '894853')
part('jaw')

for s, side in [(-1, 'L'), (1, 'R')]:
    loft([(120, 10, 8, s*14, -74), (129, 10, 7, s*15, -74),
          (145, 3, 3, s*20, -71), (149, 1, 1, s*21, -70)], [gray, smoke, coal], 6)
    patch([(s*8, -81, 129), (s*21, -78, 126), (s*21, -74, 145)], coal)
    patch([(s*10, -81.4, 129), (s*20, -79, 128), (s*20, -75.5, 142)], 'a97467')
    tuft((s*13, -78, 125), (s*16, -83, 134), 5, 3, pearl, frost)
    part('ear'+side)

coat([(49, 87, 8, 9), (61, 84, 11, 11), (74, 75, 13, 16),
      (89, 61, 15, 20), (95, 57, 12, 15)], [smoke, gray, frost, pearl, sand])
part('tail')
coat([(83, 66, 11, 14), (94, 57, 15, 19), (108, 47, 13, 16),
      (119, 41, 9, 11)], [gray, gray, frost, pearl, sand])
coat([(110, 47, 11, 13), (122, 40, 9, 10), (138, 37, 1, 1)], [smoke, coal, coal, smoke, smoke])
for s in (-1, 1):
    tuft((s*10, 95, 57), (s*13, 117, 36), 6, 7, frost, gray)
part('tip')

for key, joints in legs.items():
    hind = key.startswith('hind')
    a, b, c = joints[:3]
    s = 1 if a.x > 0 else -1
    oval(a, (13, 20, 22) if hind else (12, 16, 21), gray, 9)
    rod(a, b, 16 if hind else 13, 9, frost, 8)
    tuft((a.x+s*9, a.y, a.z+7), (b.x+s*7, b.y+6, b.z+3), 9, 6, gray, smoke)
    if hind:
        tuft((a.x, a.y+12, a.z), (b.x, b.y+22, b.z-8), 11, 10, frost, sand)
    part(key+'Upper')

    oval(b, (9, 10, 10), frost, 8)
    rod(b, c, 9 if hind else 8, 5.4, pearl, 8)
    tuft((b.x+s*4, b.y+3, b.z), (c.x+s*4, c.y+4, c.z+7), 5, 5, frost, sand)
    part(key+'Lower')
    if hind:
        oval(c, (6, 6, 7), sand, 8)
        rod(c, joints[-1], 5.5, 5, pearl, 8)
        part(key+'Hock')

    x, y, z = joints[-1]
    loft([(0, 8, 8, x, y-2), (5, 9, 9, x, y-3), (z, 6, 6, x, y),
          (z+4, 4, 4, x, y)], [sand, cream, pearl], 8)
    for i in (-1, 0, 1):
        tx, ty = x+5.4*i, y-12+abs(i)*2
        loft([(0, 3.2, 5, tx, ty), (4, 3.6, 6, tx, ty),
              (8, 2.4, 4, tx, ty+1)], [sand, cream], 7)
        rod((tx, ty-3, 3.5), (tx, ty-8, .7), 1.8, .3, coal)
    part(key+'Paw')


def accent(clip, t):
    a = tau*t
    if clip == 'Idle':
        twitch = (.5-.5*cos(a))**12
        return dict(earL=(14*twitch, -9*twitch, 13*twitch),
                    earR=(3*sin(a), 4*sin(a), -5*sin(a)),
                    head=(-3+2*cos(a), 2*sin(a), 5*sin(a)),
                    tip=(3*sin(a), 0, 8*sin(a-.8)))
    if clip == 'Run':
        return dict(earL=(-18+5*sin(a), -5, 0), earR=(-18+5*sin(a), 5, 0),
                    tip=(7*cos(a), 0, 4*sin(a)))
    if clip == 'Bite':
        tuck = sin(a/2)**2
        return dict(earL=(-40*tuck, -12*tuck, 0), earR=(-40*tuck, 12*tuck, 0),
                    head=(0, 8*tuck, 0))
    return {}
