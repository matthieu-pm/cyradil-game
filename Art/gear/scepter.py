# Scepters Weapon69..Weapon100: priest weapons, eight per rarity tier.
# Frame matches the Sun scepter (Weapon2): shaft on x=0, y=-5, grip at the origin,
# head focal point near z=110 where Sunstrike starts.

A = -5

walnut, ashwood, birch, ebony, redwood, oakwood = '5a3526', 'b08a5e', 'd3bf98', '2b2230', '7c3a2c', '7a4a33'
bronze, copper, pewter, silver, iron2 = '9c6b36', 'b8643a', '8d93a0', 'd5dde6', '5b6170'
ruby, sapphire, amethyst, emerald, amber = 'c42e3e', '3a62d0', 'a070e0', '2fa868', 'f09a2a'
pearl, sky, leafgreen = 'f3ece0', '6fa8dc', '6f8f4a'
sungold, whitehot, cyan, ember, violet, obsidian = 'ffd84a', 'fff6dc', '6ff0ff', 'ff6a2a', 'b48cff', '1c1622'


def P(x, z, d=0):
    return Vector((x, A+d, z))


def R(theta, s, z, d=0):
    # point in the radial plane at angle theta (degrees) around the shaft
    t = math.radians(theta)
    return Vector((s*math.cos(t), A+d+s*math.sin(t), z))


def opoly(points, color, inside):
    # polygon whose normal points away from `inside`
    pts = [Vector(p) for p in points]
    n = Vector((0, 0, 0))
    for i in range(len(pts)):
        a, b = pts[i-1], pts[i]
        n += Vector(((a.y-b.y)*(a.z+b.z), (a.z-b.z)*(a.x+b.x), (a.x-b.x)*(a.y+b.y)))
    centre = sum(pts, Vector())/len(pts)
    if n.dot(centre-Vector(inside)) > 0:
        pts = pts[::-1]
    poly([tuple(p) for p in pts], color)


def lathe(profile, palette, n=8, x=0, d=0):
    rings = [(z, max(r, .12), max(r, .12), x, A+d) for z, r in profile]
    pal = list(palette) if isinstance(palette, (list, tuple)) else [palette]
    pal += [pal[-1]]*(len(rings)-len(pal))
    loft(rings, pal, n)


def orb(x, z, r, palette, d=0, n=8, k=5, squash=1):
    lathe([(z-r*squash*math.cos(math.pi*i/k), r*math.sin(math.pi*i/k)) for i in range(k+1)],
          palette, n, x, d)


def band(z, r, color, h=2.5, sides=8):
    rod(P(0, z), P(0, z+h), r, r, color, sides)


def coin(x, z, r, thick, color, d=0, sides=12):
    rod(P(x, z, d-thick/2), P(x, z, d+thick/2), r, r, color, sides)


def chain(points, r0, r1, color, sides=6):
    n = len(points)-1
    for i in range(n):
        rod(points[i], points[i+1], r0+(r1-r0)*i/n, r0+(r1-r0)*(i+1)/n, color, sides)


def helix(z0, z1, r, turns, color, w=.45, phase=0, sides=4, seg=None):
    seg = seg or max(4, int(turns*7))
    pts = [(r*math.cos(phase+tau*turns*i/seg), A+r*math.sin(phase+tau*turns*i/seg), z0+(z1-z0)*i/seg)
           for i in range(seg+1)]
    for a, b in zip(pts, pts[1:]):
        rod(a, b, w, w, color, sides)


def wrap(z0, z1, r, c1, c2, step=2.2):
    z, k = z0, 0
    while z < z1-.1:
        rod(P(0, z), P(0, min(z+step, z1)), r+(.25 if k % 2 else 0), r+(.25 if k % 2 else 0), c2 if k % 2 else c1, 8)
        z += step
        k += 1


def torus(c, R0, r, color, U=(1, 0, 0), V=(0, 0, 1), n=14, m=4, a0=0, a1=None):
    a1 = a0+tau if a1 is None else a1
    c, U, V = Vector(c), Vector(U).normalized(), Vector(V).normalized()
    N = U.cross(V).normalized()
    full = abs(a1-a0-tau) < 1e-6
    rings = []
    for i in range(n if full else n+1):
        a = a0+(a1-a0)*i/n
        dv = U*math.cos(a)+V*math.sin(a)
        mid = c+dv*R0
        rings.append((mid, [mid+(dv*math.cos(b)+N*math.sin(b))*r for b in (tau*(j+.5)/m for j in range(m))]))
    for i in range(0 if full else 1, len(rings)):
        (m0, p), (m1, q) = rings[i-1], rings[i]
        for j in range(m):
            opoly((p[j-1], p[j], q[j], q[j-1]), color, (m0+m1)/2)
    if not full:
        opoly(rings[0][1], color, rings[1][0])
        opoly(rings[-1][1], color, rings[-2][0])


def gem(a, b, r, color, color2=None, n=6, t=.5):
    a, b = Vector(a), Vector(b)
    axis = (b-a).normalized()
    mid = a+(b-a)*t
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    ring = [mid+(u*math.cos(tau*i/n)+v*math.sin(tau*i/n))*r for i in range(n)]
    for i in range(n):
        col = color2 if color2 and i % 2 else color
        opoly((a, ring[i-1], ring[i]), col, mid)
        opoly((b, ring[i], ring[i-1]), col, mid)


def front_gem(x, z, r, color, color2=None, d=0, depth=None, n=6):
    # cabochon facing the camera (-y); mirrored on the back
    depth = depth or r*.9
    gem(P(x, z, d-depth), P(x, z, d+depth), r, color, color2, n)


def slab(points, color, thick=2, side=None, o=(0, A, 0), U=(1, 0, 0), V=(0, 0, 1), center=None):
    o, U, V = Vector(o), Vector(U), Vector(V)
    N = -(U.cross(V)).normalized()
    area = sum(points[i-1][0]*points[i][1]-points[i][0]*points[i-1][1] for i in range(len(points)))
    if area < 0:
        points = points[::-1]
    cx, cz = center or (sum(p[0] for p in points)/len(points), sum(p[1] for p in points)/len(points))
    f = [o+U*x+V*z-N*thick/2 for x, z in points]
    b = [o+U*x+V*z+N*thick/2 for x, z in points]
    cf, cb = o+U*cx+V*cz-N*thick/2, o+U*cx+V*cz+N*thick/2
    for i in range(len(points)):
        poly((cf, f[i-1], f[i]), color)
        poly((cb, b[i], b[i-1]), color)
        poly((f[i], f[i-1], b[i-1], b[i]), side or color)


def fin(theta, points, color, thick=1.2, side=None, center=None):
    t = math.radians(theta)
    slab(points, color, thick, side, (0, A, 0), (math.cos(t), math.sin(t), 0), (0, 0, 1), center)


def star(x, z, n, outer, inner, color, thick=2, side=None, d=0, spin=90, radii=None):
    pts = []
    for i in range(2*n):
        a = math.radians(spin+180*i/n)
        rr = (radii[i//2 % len(radii)] if radii else outer) if i % 2 == 0 else inner
        pts.append((x+rr*math.cos(a), z+rr*math.sin(a)))
    slab(pts, color, thick, side, (0, A+d, 0), center=(x, z))


def leaf(root, tip, w, color, thick=.8, d=0, side=None):
    (rx, rz), (tx, tz) = root, tip
    dx, dz = tx-rx, tz-rz
    L = math.hypot(dx, dz)
    px, pz = -dz/L, dx/L
    pts = [(rx, rz)]
    for f, s in ((.25, .7), (.6, 1), (.88, .5)):
        pts.append((rx+dx*f+px*w*s, rz+dz*f+pz*w*s))
    pts.append((tx, tz))
    for f, s in ((.88, .4), (.6, .8), (.25, .55)):
        pts.append((rx+dx*f-px*w*s, rz+dz*f-pz*w*s))
    slab(pts, color, thick, side, (0, A+d, 0), center=(rx+dx*.5, rz+dz*.5))


def pyramid(z0, z1, half, color, cx=0):
    base = [P(cx+half*sx, z0, half*sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top = P(cx, z1)
    inside = P(cx, (z0+z1)/2)
    for i in range(4):
        opoly((base[i-1], base[i], top), color, inside)
    opoly(base, color, inside)


def shaft(color, z1=96, r0=1.8, r1=2.3, sides=6, z0=-69):
    rod(P(0, z0), P(0, z1), r0, r1, color, sides)


def done(i):
    held = part('Weapon'+str(i), 89, 30, show=False)
    held.location.y -= 6


# ---------------------------------------------------------------- Common
def w69():  # Oak knob rod
    shaft(oakwood)
    for z in (-67, -14, 11, 90):
        band(z, 3, brass, 3)
    lathe([(-74, .6), (-72.5, 2.6), (-70, 3.2), (-67.5, 2.4)], brass)
    lathe([(92, 2.4), (96, 3.4), (99, 4.6), (101, 6.2), (104, 7.6), (108, 8), (112, 7.6),
           (115, 6.2), (117, 4), (118.4, .6)], [brass, brass, 'a5683a', brass, brass, 'cd8b4f', 'cd8b4f', brass, brass, 'cd8b4f'])


def w70():  # Bronze hoop
    shaft(ashwood, 101, 1.7, 2.1)
    for z in (-66, -13, 9):
        band(z, 2.8, bronze, 2.5)
    lathe([(-74, .4), (-71, 2.6), (-68, 2.4)], bronze)
    lathe([(95, 2.2), (98, 3.4), (101, 3.6), (102.5, 2.4)], bronze)
    torus(P(0, 111), 8.5, 1.5, bronze, n=18, m=6)
    orb(0, 121.2, 1.9, 'c08a4a')
    for s in (-1, 1):
        orb(8.5*s, 111, 1.9, 'c08a4a')


def w71():  # Pilgrim disc
    shaft(birch, 101, 1.8, 2.2)
    for z in (-67, -12, 9, 86):
        band(z, 2.9, copper, 2.5)
    lathe([(-73, 1.2), (-71, 3), (-68, 2.6)], copper)
    lathe([(95, 2.4), (99, 3.6), (101.5, 3.8), (103, 2.6)], copper)
    coin(0, 111.5, 9, 2.6, bronze, sides=16)
    torus(P(0, 111.5), 9, 1.1, copper, n=16, m=4)
    orb(0, 111.5, 2.6, copper, d=-1.4, squash=.8)
    orb(0, 111.5, 2.6, copper, d=1.4, squash=.8)


def w72():  # Tin handbell
    shaft(walnut, 100, 1.8, 2.2)
    for z in (-67, -13, 10, 88):
        band(z, 2.8, iron, 2.5)
    lathe([(-74, 2), (-72, 3), (-68, 2.2)], iron)
    orb(0, 97, 2.6, iron)
    lathe([(98.5, 6.6), (100, 7.2), (101.5, 6.6), (105, 5.4), (110, 4.7), (114.5, 4.3), (117.5, 3), (119, .6)],
          ['b7bcc6', 'b7bcc6', pewter, pewter, pewter, 'b7bcc6', pewter, pewter], n=10)
    torus(P(0, 121.3), 2.3, .75, iron, n=10)


def w73():  # Pewter spindle
    shaft(redwood, 98, 1.8, 2.2, 5)
    for z in (-67, -14, 10, 60, 92):
        band(z, 2.7, pewter, 2.2, 5)
    lathe([(-74.5, .3), (-71.5, 2.8), (-68, 2.2)], pewter, 5)
    lathe([(96, 2.4), (99, 3), (103, 5), (107.5, 6.6), (110, 6.6), (115, 4.5), (119.5, 2.2), (120.5, 1.6)],
          [pewter, iron2, pewter, iron2, pewter, iron2, pewter, pewter], 5)
    orb(0, 122.2, 2.2, iron2, n=8, k=4)
    band(103.5, 5.3, iron2, 1.2, 10)


def w74():  # Warden key
    shaft(steel, 99, 1.7, 1.9, 8)
    wrap(-12, 12, 2.3, hide, bark)
    for z in (-57, 30, 92):
        band(z, 2.6, iron2, 2)
    lathe([(-70, 2.2), (-68, 2.4), (-66, 2.1)], iron2)
    box(4.2, A, -63, 5.4, 2.4, 9, iron2)
    box(6, A, -61.5, 2, 2.6, 2.5, steel)
    box(6, A, -65.5, 2, 2.6, 2, steel)
    lathe([(97, 2.2), (99.5, 3.4), (102, 3.2), (103.5, 2.4)], iron2)
    torus(P(0, 111.5), 8, 1.6, iron2, n=4, m=4, a0=-math.pi/2)
    torus(P(0, 111.5), 4, 1, steel, n=4, m=4, a0=-math.pi/2)
    rod(P(0, 103.5), P(0, 107.5), 1.2, 1.2, iron2, 6)
    rod(P(0, 115.5), P(0, 119.5), 1.2, 1.2, iron2, 6)
    orb(0, 121.2, 1.8, steel)


def w75():  # Acorn rod
    shaft('a07a4c', 98, 1.8, 2.3)
    for z in (-66, -13, 10):
        band(z, 2.8, brass, 2.4)
    lathe([(-73, .8), (-71, 2.8), (-68, 2.4)], '5e3f2a')
    lathe([(96, 2.4), (98.5, 5), (100.5, 6.6), (102, 7), (103.5, 6.9), (104.5, 6.2)],
          ['5e3f2a', '6e4a30', '5e3f2a', '6e4a30', '5e3f2a', '5e3f2a'], 10)
    lathe([(104, 6), (107, 6.4), (111, 5.9), (115, 4.5), (118, 2.6), (120.5, .9), (121.5, .3)],
          ['b5793e', 'c88a4a', 'b5793e', 'c88a4a', 'b5793e', 'c88a4a', 'c88a4a'], 10)
    for z in (99, 101.5):
        band(z, 6.95 if z > 100 else 5.6, '6e4a30', .8, 10)


def w76():  # Horizon rod
    shaft(ebony, 103, 1.8, 2.2)
    for z in (-67, -13, 10, 70, 95):
        band(z, 2.8, bronze, 2.4)
    lathe([(-74, 1.5), (-71.5, 3), (-68, 2.4)], bronze)
    rod(P(-11, 103), P(11, 103), 1.6, 1.6, bronze, 6)
    for s in (-1, 1):
        orb(11.5*s, 103, 2, bronze)
    slab([(9*math.cos(a*math.pi/10), 104+9*math.sin(a*math.pi/10)) for a in range(11)], brass, 2.4, 'a5683a',
         center=(0, 107))
    orb(0, 108, 2, bronze, d=-1.4, squash=.9)


# ---------------------------------------------------------------- Rare
def w77():  # Vigil lantern
    shaft(walnut, 100, 1.8, 2.3)
    wrap(-14, 14, 2.3, hide, honey)
    for z in (40, 62, 84):
        band(z, 2.7, brass, 1.5)
    helix(14, 84, 2.1, 5, hide, .5)
    lathe([(-74, .5), (-72, 2.6), (-69, 3), (-67, 2.3)], brass)
    box(0, A, 100, 9.5, 9.5, 2.5, brass)
    box(0, A, 108.5, 6.4, 6.4, 13, 'ffc35a')
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(P(3.7*sx, 101, 3.7*sy), P(3.7*sx, 116, 3.7*sy), .7, .7, brass, 4)
    box(0, A, 116, 9, 9, 1.5, brass)
    pyramid(116.7, 123.5, 4.8, 'a5683a')
    torus(P(0, 125.5), 1.8, .55, brass, n=10)
    front_gem(0, 100, 1.6, amber, 'ffc35a', d=-4.9)


def w78():  # Chiming yoke
    shaft(birch, 113, 1.8, 2.1)
    for z in range(24, 92, 9):
        band(z, 2.45, 'b39a72', 2)
    wrap(-12, 12, 2.2, 'b39a72', birch)
    lathe([(-74, .5), (-71, 2.6), (-68, 2.4)], brass)
    rod(P(-11, 113), P(11, 113), 1.3, 1.3, brass, 6)
    for s in (-1, 1):
        rod(P(11*s, 113), P(12.5*s, 117.5), 1.3, .6, brass, 6)
        orb(12.6*s, 118, 1.1, brass)
        x = 8*s
        rod(P(x, 112.5), P(x, 110.2), .45, .45, iron, 4)
        lathe([(103, 3.6), (104, 3.7), (105, 3.1), (108, 2.5), (110, 2), (110.8, .5)],
              ['e6ebf0', 'e6ebf0', 'c9d0da', 'c9d0da', 'c9d0da', 'c9d0da'], 8, x)
        orb(x, 102.4, .9, iron, n=6, k=3)
    lathe([(112, 2.4), (114, 3.2), (115.5, 2.6)], brass)
    gem(P(0, 115), P(0, 125), 2.8, sapphire, '6a8ff0', 6, .35)


def w79():  # Dawn eye
    shaft(redwood, 102, 1.8, 2.2)
    wrap(-12, 12, 2.3, '9e2633', '7a1c28')
    wrap(84, 96, 2.4, '9e2633', '7a1c28')
    lathe([(-74, .6), (-71, 2.8), (-68, 2.4)], brass)
    lathe([(96, 2.5), (99, 3.6), (102, 3.8), (104, 2.6)], brass)
    almond = [(11*math.cos(a), 110+7*math.sin(a)*(1-.35*math.cos(a)**2)) for a in (math.pi*i/8 for i in range(16))]
    slab(almond, brass, 2.2, 'a5683a', center=(0, 110))
    slab([(x*.78, 110+(z-110)*.7) for x, z in almond], pearl, 2.8, center=(0, 110))
    coin(0, 110, 3.3, 3.2, '9e2633', sides=12)
    front_gem(0, 110, 1.9, ruby, 'ff5a5a', d=-1.6)
    front_gem(0, 110, 1.9, ruby, 'ff5a5a', d=1.6)
    for x, z, tx, tz in ((0, 116.5, 0, 124), (-5.5, 115.5, -8.5, 121.5), (5.5, 115.5, 8.5, 121.5)):
        rod(P(x, z), P(tx, tz), 1.1, .2, brass, 5)


def w80():  # Featherwing rod
    shaft(ashwood, 100, 1.8, 2.2)
    wrap(-12, 12, 2.3, sky, '4f86b8')
    wrap(84, 96, 2.4, sky, '4f86b8')
    lathe([(-74, .5), (-71.5, 2.8), (-68, 2.4)], bronze)
    lathe([(95, 2.4), (98, 3.4), (101, 3.8), (103, 3)], bronze)
    orb(0, 107.5, 4.4, pearl, n=10)
    front_gem(0, 107.5, 1.6, sky, '9fd0ff', d=-4)
    for s in (-1, 1):
        for k, (tx, tz, w, c) in enumerate(((11, 121, 2.2, 'dce6ee'), (13.5, 114, 2.2, lightsteel),
                                            (12.5, 106.5, 2, 'dce6ee'), (9.5, 100.5, 1.7, lightsteel))):
            leaf((3*s, 107.5), (tx*s, tz), w, c, .8, d=.4*k-.6)


def w81():  # Laurel rod
    shaft('c2a170', 113, 1.8, 2.0)
    for z, s in ((25, 1), (43, -1), (61, 1), (79, -1)):
        orb(1.9*s, z, 1.1, '9c7f55', n=6, k=3)
    for z in (-66, -12, 10, 90):
        band(z, 2.7, bronze, 2)
    lathe([(-74, .5), (-71, 2.6), (-68, 2.3)], bronze)
    lathe([(98, 2.3), (101, 3.6), (104, 3.2)], bronze)
    torus(P(0, 111), 7.5, .8, '6b4a2a', n=16, m=4)
    for k in range(14):
        a = tau*(k+.5)/14 - math.pi/2
        if abs(math.cos(a+math.pi/2)) > .97 and math.sin(a) < 0:
            continue
        cx, cz = 7.5*math.cos(a), 111+7.5*math.sin(a)
        tx, tz = -math.sin(a), math.cos(a)
        off = 1.6 if k % 2 else -1.6
        leaf((cx, cz), (cx+tx*4.5+math.cos(a)*off, cz+tz*4.5+math.sin(a)*off), 1.5,
             leafgreen if k % 2 else '4f6f3a', .7, d=-.3 if k % 2 else .3)
    rod(P(0, 104), P(0, 115), 1.4, .2, bronze, 6)
    front_gem(0, 111, 1.8, emerald, '5fd090', d=-1)
    front_gem(0, 111, 1.8, emerald, '5fd090', d=1)


def w82():  # Brazier rod
    shaft('4a2f26', 98, 1.8, 2.3)
    for z in (-67, -12, 10, 40, 70, 90):
        band(z, 2.8, iron, 2.2)
    helix(-10, 90, 2.15, 6, iron, .45)
    lathe([(-74, 1.4), (-71, 3.2), (-67, 2.4)], iron)
    lathe([(96, 2.4), (99, 3.2), (102, 5), (105, 6.8), (107.5, 7.6), (107.6, 6.6)],
          [iron, iron2, iron, iron2, iron, 'b84a1e'], 10)
    torus(P(0, 107.3), 7.4, .9, iron2, U=(1, 0, 0), V=(0, 1, 0), n=14)
    lathe([(106, 5.6), (109, 5.8), (112, 4.8), (116, 3.2), (120, 1.6), (124, .3)],
          [ember, 'ff8a2a', 'ffa53a', 'ffc04a', 'ffd36a', 'ffd36a'], 8)
    for s in (-1, 1):
        rod(P(3.5*s, 108), P(6.3*s, 118.5), 1.9, .2, 'ffa53a', 5)
    rod(P(0, 109, 3), P(-1, 119, 4.5), 1.8, .2, 'ff8a2a', 5)
    front_gem(0, 103.5, 1.5, ember, 'ffb070', d=-5.6, depth=1.2)


def w83():  # Dawn bud
    shaft('3d4a3a', 100, 1.8, 2.2)
    wrap(-12, 12, 2.3, '2c3a2c', '4d5c48')
    for z in (-67, 30, 60, 90):
        band(z, 2.7, silver, 1.6)
    lathe([(-74, .5), (-71, 2.6), (-68, 2.3)], silver)
    lathe([(99, 2.4), (103, 5), (107, 6.2), (111, 6), (115, 4.4), (119, 2.2), (122.5, .4)],
          ['aab3bf', 'c4ccd6', 'aab3bf', 'c4ccd6', 'aab3bf', 'c4ccd6', 'c4ccd6'], 10)
    for theta in (0, 120, 240, 60, 180, 300):
        big = theta in (0, 120, 240)
        pts = [R(theta, 2.3, 98.5), R(theta, 6.2, 103.5), R(theta, 7.2, 108.5),
               R(theta, 6.1, 114 if big else 111.5)]
        chain(pts, 1.3 if big else 1, .3, jade if big else '2a6e6a', 5)
    gem(P(0, 121.8), P(0, 128.5), 1.8, '4fc0b0', jade, 6, .3)


def w84():  # Armillary rod
    shaft(walnut, 102, 1.8, 2.2)
    for z in (-67, -12, 10, 60, 95):
        band(z, 2.7, brass, 2)
    helix(10, 95, 2.1, 7, 'cd8b4f', .45)
    lathe([(-75, .4), (-72, 2.6), (-68, 2.4)], brass)
    lathe([(96, 2.3), (100, 3.4), (102.5, 2.4)], brass)
    torus(P(0, 110), 7.5, .8, brass, n=16)
    torus(P(0, 110), 7.5, .8, brass, U=(0, 1, 0), V=(0, 0, 1), n=16)
    t = math.radians(22)
    torus(P(0, 110), 7.6, .7, 'd9a45a', U=(1, 0, 0), V=(0, math.cos(t), math.sin(t)), n=16)
    rod(P(0, 101), P(0, 121), .55, .55, brass, 5)
    orb(0, 110, 3.2, [amethyst, '7c4cc0', amethyst, '7c4cc0', amethyst, '7c4cc0'], n=8)
    orb(0, 122, 1.1, brass, n=6, k=3)


# ---------------------------------------------------------------- Epic
def w85():  # Sunflange
    shaft(steel, 98, 1.9, 2.3, 8)
    for z in (-67, -13, 10, 50, 90):
        band(z, 2.9, gilt, 2.4)
    helix(10, 90, 2.15, 6, lightsteel, .45)
    lathe([(-74.5, .4), (-71.5, 2.8), (-69, 3.4), (-67, 2.4)], gilt)
    lathe([(95, 2.4), (97, 6), (98.5, 6.2), (99.5, 3.8)], ['e0a040', gilt, 'e0a040', gilt])
    lathe([(99, 3.8), (104, 4.6), (114, 4.6), (118, 3.4), (120.5, 1.4)], [silver, lightsteel, silver, silver, silver])
    profile = [(4, 99.5), (6.5, 101), (8.4, 104.5), (12.6, 109.5), (8.4, 113.5), (6.4, 118), (4, 120)]
    for theta in range(0, 360, 60):
        fin(theta, profile, gilt, 1.3, 'e0a040', center=(6.5, 110))
    for theta in range(30, 360, 60):
        gem(R(theta, 6.8, 109.5), R(theta, 3.6, 109.5), 1.4, ruby, 'ff5a5a', 5, .45)
    gem(P(0, 119.5), P(0, 129.5), 2.4, sapphire, '6a8ff0', 6, .3)


def w86():  # Caged daybreak
    shaft('e8dcc0', 99, 1.9, 2.3)
    for z in (-67, -13, 10, 45, 80, 92):
        band(z, 2.8, silver if z in (45, 80) else gilt, 2.2)
    lathe([(-73, 1.2), (-71, 3), (-68.5, 2.4)], gilt)
    orb(0, -73.4, 1.3, silver, n=6, k=3)
    lathe([(95, 2.3), (98, 3.4), (101, 5), (103, 4.2)], [gilt, 'e0a040', gilt, gilt])
    for k in range(4):
        a = math.radians(45*k)
        torus(P(0, 111), 8, .7, silver, U=(math.cos(a), math.sin(a), 0), V=(0, 0, 1), n=14)
    torus(P(0, 111), 8.15, .9, gilt, U=(1, 0, 0), V=(0, 1, 0), n=16)
    rod(P(0, 102), P(0, 120), .8, .8, gilt, 6)
    orb(0, 111, 4.6, ['ffc573', 'ffe08a', 'ffc573', 'ffe08a', 'ffc573', 'ffe08a'], n=8)
    for k in range(4):
        a = math.radians(45+90*k)
        c = Vector((8.15*math.cos(a), A+8.15*math.sin(a), 111))
        out = Vector((math.cos(a), math.sin(a), 0))
        gem(c+out*1.6, c-out*.6, 1.2, ruby, 'ff5a5a', 5, .4)
    lathe([(118.5, 1.4), (120, 2.2), (121, 1.8)], gilt)
    gem(P(0, 120.5), P(0, 128), 2, sapphire, '6a8ff0', 6, .3)


def w87():  # Carillon gate
    shaft('2e2a3a', 100, 1.9, 2.2)
    helix(14, 92, 2.0, 6, silver, .5)
    for z in (-67, -13, 10, 92):
        band(z, 2.7, gilt, 2.4)
    lathe([(-75, .4), (-72, 2.6), (-68, 2.4)], gilt)
    lathe([(94, 2.3), (97, 3.4), (100, 3.2)], gilt)
    rod(P(-11, 100), P(11, 100), 1.2, 1.2, gilt, 6)
    for s in (-1, 1):
        rod(P(10*s, 99), P(10*s, 116.5), 1.1, 1.1, gilt, 6)
        front_gem(10*s, 100, 1.6, emerald, '5fd090')
    rod(P(-10, 116), P(10, 116), .9, .9, 'e0a040', 6)
    torus(P(0, 116), 10, 1.1, gilt, n=12, m=5, a0=0, a1=math.pi)
    front_gem(0, 126, 2, ruby, 'ff5a5a', n=6)
    for x in (-6, 0, 6):
        rod(P(x, 115.5), P(x, 113.4), .35, .35, iron, 4)
        lathe([(106.5, 2.7), (107.5, 2.8), (108.5, 2.3), (111, 1.9), (113, 1.5), (113.8, .4)],
              ['e6ebf0', 'e6ebf0', silver, silver, silver, silver], 8, x)
        orb(x, 105.8, .8, iron, n=6, k=3)


def w88():  # Dawnward crown
    shaft('c9d0da', 99, 1.8, 2.2, 8)
    for z in (-67, -13, 10, 40, 70, 92):
        band(z, 2.7, gilt, 2.2)
    lathe([(-74.5, .3), (-72, 2.4), (-69, 2.8), (-67, 2.2)], gilt)
    lathe([(95, 2.3), (100, 3.5), (103, 6), (104.2, 7)], [gilt, 'e0a040', gilt, gilt], 12)
    lathe([(104, 7.2), (105, 7.5), (107, 7.5), (108.2, 7.2)], ['e0a040', gilt, 'e0a040', gilt], 16)
    orb(0, 112, 4.6, [pearl, 'ffffff', pearl, 'ffffff', pearl, pearl], n=10)
    tilt = math.radians(14)
    for k in range(8):
        phi = math.radians(22.5+45*k)
        U = (-math.sin(phi), math.cos(phi), 0)
        V = (math.cos(phi)*math.sin(tilt), math.sin(phi)*math.sin(tilt), math.cos(tilt))
        o = (7.2*math.cos(phi), A+7.2*math.sin(phi), 107.6)
        slab([(-2.6, 0), (2.6, 0), (1.1, 3), (0, 8.2), (-1.1, 3)], gilt, .9, 'e0a040', o, U, V, (0, 2))
        tip = Vector(o)+Vector(V)*8.2
        orb(tip.x, tip.z, .8, pearl, d=tip.y-A, n=6, k=3)
        g = math.radians(45*k)
        c = Vector((7.5*math.cos(g), A+7.5*math.sin(g), 105.9))
        out = Vector((math.cos(g), math.sin(g), 0))
        gem(c+out*1.2, c-out*.4, 1.0, ruby if k % 2 else sapphire, 'ff5a5a' if k % 2 else '6a8ff0', 5, .4)
    rod(P(0, 116), P(0, 122.5), 1.2, .2, gilt, 6)


def w89():  # Sunwheel
    shaft(ebony, 101, 1.9, 2.3, 6)
    for z in (-67, -13, 10, 35, 60, 85, 96):
        band(z, 2.8, gilt, 2.2)
    lathe([(-75, .4), (-72, 2.8), (-68, 2.4)], gilt)
    c = 111
    torus(P(0, c), 8.5, 1.3, gilt, n=18, m=5)
    for k in range(6):
        a = math.radians(90+60*k)
        rod(P(2.6*math.cos(a), c+2.6*math.sin(a)), P(8*math.cos(a), c+8*math.sin(a)), .8, .8, silver, 5)
        front_gem(8.5*math.cos(a), c+8.5*math.sin(a), 1.1, sapphire, '6a8ff0', d=-1.3, depth=1)
    for k in range(12):
        a = math.radians(15+30*k)
        if math.sin(a) < -.9:
            continue
        ca, sa = math.cos(a), math.sin(a)
        L = 13.5 if k % 2 else 11.8
        slab([(9.4*ca-1.6*sa, c+9.4*sa+1.6*ca), (L*ca, c+L*sa), (9.4*ca+1.6*sa, c+9.4*sa-1.6*ca)],
             sungold if k % 2 else bronze, 1.2, 'e0a040')
    coin(0, c, 2.9, 3, gilt, sides=10)
    front_gem(0, c, 2, ruby, 'ff5a5a', d=-1.5)
    front_gem(0, c, 2, ruby, 'ff5a5a', d=1.5)


def w90():  # Amethyst spire
    shaft(night, 99, 1.8, 2.2, 6)
    for z in (-67, -13, 10, 50, 90):
        band(z, 2.7, silver, 2)
    helix(10, 90, 2.05, 5, '6a5aa0', .45)
    lathe([(-74.5, .3), (-71.5, 2.6), (-68, 2.3)], silver)
    lathe([(95, 2.3), (98, 3.2), (100.5, 5), (102.5, 5.4)], [silver, 'c9d0da', silver, gilt], 10)
    gem(P(0, 101), P(0, 131), 3.6, amethyst, 'c8a8ff', 6, .3)
    gem(P(-1.5, 102), P(-9, 121.5), 2.1, '8c52c8', 'c8a8ff', 5, .3)
    gem(P(1.5, 102), P(9.5, 118), 2.1, '8c52c8', 'c8a8ff', 5, .3)
    gem(P(0, 102, 1.5), P(2, 119, 8.5), 1.8, 'c8a8ff', amethyst, 5, .3)
    gem(P(0, 102.5, -2), P(-3, 114, -7), 1.4, ruby, 'ff5a5a', 5, .3)
    for theta in (45, 135, 225, 315):
        chain([R(theta, 5, 102), R(theta, 6.2, 107), R(theta, 5.2, 112), R(theta, 3.6, 115.5)], .9, .25, silver, 5)


def w91():  # Hanging thurible
    shaft(bark, 100, 1.9, 2.3)
    for z in (-67, -13, 10, 45, 80, 94):
        band(z, 2.8, gilt, 2.2)
    helix(10, 94, 2.15, 6, 'e0a040', .45)
    lathe([(-75, .4), (-72, 2.8), (-68, 2.4)], gilt)
    arm = [P(0, 99), P(0, 110), P(1.2, 116), P(4.5, 119.5), P(8.5, 119), P(10.8, 116), P(10.4, 114.3)]
    chain(arm, 1.6, .8, gilt, 6)
    for p in arm[1:-1]:
        orb(p.x, p.z, 1.45 - .1*arm.index(p), gilt, n=6, k=3)
    front_gem(3.2, 118.4, 1.6, jade, '5fd0c0', d=-1.2)
    lathe([(97, 2.4), (99.5, 3.6), (101.5, 2.6)], 'e0a040')
    front_gem(0, 99.5, 1.3, jade, '5fd0c0', d=-3.4, depth=1)
    for k in range(3):
        a = math.radians(90+120*k)
        rod(P(10.4, 114.3), P(10.4+2*math.cos(a), 107, 2*math.sin(a)), .3, .3, 'e0a040', 4)
    lathe([(96.5, 1.6), (97.5, 2), (98.5, 1.2), (99.5, 2.4), (101, 3.8), (103, 4.3), (105, 3.9),
           (106.5, 2.8), (108, 1.6), (109, .7)],
          [gilt, gilt, gilt, gilt, '3a2a20', gilt, '3a2a20', jade, gilt, gilt], 8, 10.4)


def w92():  # Twin halo
    shaft(teal, 98, 1.8, 2.3, 6)
    for z in (-67, -13, 10, 50, 92):
        band(z, 2.8, gilt, 2.2)
    helix(10, 92, 2.15, 5, '2f7a8a', .45)
    lathe([(-74.5, .3), (-71.5, 2.8), (-68, 2.4)], gilt)
    lathe([(95, 2.4), (100, 3.4), (104, 3.7), (112, 2.9), (122, 1.5), (132, .3)],
          [silver, lightsteel, silver, lightsteel, silver, silver], 8)
    t = math.radians(14)
    tilt = (0, math.cos(t), math.sin(t))
    torus(P(0, 106), 9, 1, gilt, U=(1, 0, 0), V=tilt, n=18, m=4)
    for k in range(4):
        a = math.radians(45+90*k)
        o = Vector((math.cos(a), math.sin(a)*math.cos(t), math.sin(a)*math.sin(t)))
        rod(P(0, 103.5), P(0, 106)+o*8.4, .5, .5, gilt, 4)
    for k in range(6):
        a = math.radians(30+60*k)
        o = Vector((math.cos(a), math.sin(a)*math.cos(t), math.sin(a)*math.sin(t)))
        cpos = P(0, 106)+o*9
        gem(cpos+Vector((0, 0, 1.6)), cpos-Vector((0, 0, .6)), 1, emerald, '5fd090', 5, .4)
    torus(P(0, 118), 6, .75, 'e6ebf0', U=(1, 0, 0), V=(0, math.cos(-t), math.sin(-t)), n=14)
    for k in range(3):
        a = math.radians(90+120*k)
        o = Vector((math.cos(a), math.sin(a)*math.cos(-t), math.sin(a)*math.sin(-t)))
        rod(P(0, 117), P(0, 118)+o*5.5, .4, .4, 'e6ebf0', 4)
    front_gem(0, 111.5, 2, emerald, '5fd090', d=-2.6)
    front_gem(0, 111.5, 2, whitehot, emerald, d=2.6)


# ---------------------------------------------------------------- Legendary
def w93():  # Noonblaze
    shaft('f3e6c8', 98, 1.9, 2.3)
    helix(-10, 92, 2.15, 7, sungold, .5)
    for z in (-67, -13, 10, 92):
        band(z, 2.8, sungold, 2.4)
    lathe([(-73, .3), (-71, 2.6), (-68, 2.4)], sungold)
    star(0, -70.5, 8, 3.8, 1.6, ember, 1)
    lathe([(94, 2.4), (98, 3.8), (102, 4.6), (104, 3)], [sungold, gilt, sungold, sungold])
    c = 112
    star(0, c, 16, 15, 7.5, ember, 1.4, 'e85a1a', d=1, radii=[15.4, 10.8])
    star(0, c, 8, 13, 5.5, sungold, 1.8, 'ffbd50', d=-.4)
    coin(0, c, 6, 3.6, whitehot, sides=14)
    torus(P(0, c), 6, 1, 'ffbd50', n=14)
    torus(P(0, c, -1.4), 7.5, .55, ember, n=16)
    front_gem(0, c, 3, 'ffffff', 'fff0b0', d=-1.8, n=8)
    front_gem(0, c, 3, 'ffffff', 'fff0b0', d=1.8, n=8)


def w94():  # Ilvane wings
    shaft(pearl, 99, 1.9, 2.3)
    for z in (-67, -13, 10, 40, 70, 93):
        band(z, 2.8, sungold, 2.2)
    for z in (25, 55, 82):
        band(z, 2.5, cyan, 1)
    lathe([(-71, .3), (-70, 2.4), (-68, 2.4)], sungold)
    gem(P(0, -70.5), P(0, -74.5), 1.6, cyan, 'b8fbff', 5, .3)
    lathe([(95, 2.4), (99, 3.4), (103, 4.6), (106, 4.2)], [sungold, gilt, sungold, sungold], 10)
    for s in (-1, 1):
        rod(P(3*s, 106), P(9*s, 117), 1.1, .9, sungold, 6)
        rod(P(9*s, 117), P(12.5*s, 129.5), .9, .3, sungold, 6)
        back = [((12.5, 130.5), 2.6), ((14.5, 124), 2.6), ((15.4, 117), 2.5), ((14.8, 110), 2.4), ((12.6, 104), 2.1)]
        for k, ((tx, tz), w) in enumerate(back):
            leaf((3.5*s, 107), (tx*s, tz), w+.6, sungold, .7, d=.9)
            leaf((3.5*s, 107), ((tx-.8)*s, tz-.8), w, 'ffffff' if k % 2 else 'eef4ff', .8, d=0)
        for k, (tx, tz) in enumerate(((9.5, 118), (10.5, 112), (9.5, 106.5))):
            leaf((3*s, 107), (tx*s, tz), 1.8, cyan if k != 1 else 'b8fbff', .8, d=-.9)
    gem(P(0, 103.5), P(0, 122), 3.4, cyan, 'b8fbff', 6, .4)
    orb(0, 122.6, 1.2, whitehot, n=6, k=3)


def w95():  # Duskwatch lamp
    shaft(night, 98, 1.9, 2.3)
    for z in (-67, -13, 10, 92):
        band(z, 2.8, gilt, 2.4)
    helix(10, 92, 2.15, 4, cyan, .4, seg=16)
    lathe([(-74.5, .3), (-71.5, 2.6), (-68, 2.4)], gilt)
    lathe([(94, 2.3), (97, 3.2), (99, 4.8), (100.5, 6.6), (102, 6.8), (102.8, 5)],
          [gilt, 'e0a040', gilt, 'e0a040', gilt, gilt], 12)
    lathe([(102.5, 2.2), (106, 3.8), (110, 3.6), (114, 2.2), (117.5, .4)],
          ['b8fbff', cyan, 'b8fbff', whitehot, whitehot], 8)
    for k in range(6):
        theta = 30+60*k
        chain([R(theta, 6, 102), R(theta, 7.2, 107), R(theta, 7, 112), R(theta, 5.2, 117), R(theta, 2.6, 120)],
              .7, .5, gilt, 5)
    lathe([(119, 3.3), (121, 3.4), (122.5, 2.6), (123.8, 1)], [gilt, sungold, gilt, gilt], 12)
    rod(P(0, 123.5), P(0, 126), .8, .6, gilt, 6)
    star(0, 129.2, 4, 4.6, 1.3, whitehot, 1.6, sungold)
    front_gem(0, 129.2, 1, cyan, 'b8fbff', d=-.9, n=5)
    for s in (-1, 1):
        a0 = math.pi*.75 if s > 0 else -math.pi*1.2
        torus(P(8.6*s, 102.6), 2.6, .6, gilt, n=8, m=4, a0=a0, a1=a0+math.pi*1.45)
        orb(8.6*s+2.6*math.cos(a0+math.pi*1.45), 102.6+2.6*math.sin(a0+math.pi*1.45), .9, cyan, n=6, k=3)


def w96():  # Heart of cinders
    shaft(obsidian, 98, 1.9, 2.4, 6)
    crack = [(0, -60), (40, -48), (-10, -36), (60, -20), (20, 14), (80, 30), (30, 48), (100, 62), (50, 80), (120, 94)]
    pts = [Vector(((r := 1.95+.5*(z+69)/167)*math.cos(math.radians(a)), A+r*math.sin(math.radians(a)), z))
           for a, z in crack]
    for a, b in zip(pts, pts[1:]):
        rod(a, b, .5, .5, ember, 4)
    for z in (-67, -13, 10):
        band(z, 2.9, '3a2a30', 2.4)
    lathe([(-74.5, .3), (-71.5, 3.2), (-68.5, 2.5)], ['3a2a30', ember, '3a2a30'])
    lathe([(94, 2.4), (97, 3.8), (100, 5), (101.5, 4)], ['3a2a30', sungold, '3a2a30', '3a2a30'], 10)
    outer = [(3, 99), (6.5, 102), (9, 107), (9.6, 112), (8.4, 118), (6.8, 123), (5.6, 130), (4.6, 122), (3, 114)]
    inner = [(2.5, 100), (5, 103), (7, 108), (7.4, 113), (6, 118), (4.4, 124.5), (3.6, 118), (2.6, 112)]
    for theta in range(0, 360, 60):
        fin(theta, outer, 'd8321e', 1.1, 'a02818', center=(6, 112))
        fin(theta+30, inner, 'ff9a2a', 1.0, ember, center=(5, 112))
    orb(0, 112, 4.6, ['ff4a1a', ember, 'ff4a1a', ember, 'ff4a1a', 'ff4a1a'], n=10)
    front_gem(0, 112, 2.4, whitehot, 'ffe08a', d=-4.2, depth=1.6)
    gem(P(0, 116), P(0, 127), 1.6, whitehot, sungold, 5, .35)


def w97():  # Polestar fork
    shaft('3a2a5c', 98, 1.9, 2.3, 6)
    for z in (-67, -13, 10, 50, 92):
        band(z, 2.8, silver, 2.2)
    helix(10, 92, 2.15, 6, violet, .45)
    lathe([(-74.5, .3), (-71.5, 2.6), (-68, 2.4)], silver)
    lathe([(94, 2.4), (97, 3.4), (100, 3.8), (101.5, 2.6)], silver, 10)
    for s in (-1, 1):
        prong = [P(0, 99.5), P(2.6*s, 101), P(6.8*s, 104.5), P(9*s, 111), P(8.6*s, 118), P(6*s, 124)]
        chain(prong, 1.4, .6, silver, 6)
        orb(6*s, 124, 1.1, cyan, n=6, k=3)
        gem(P(6*s, 125), P(5*s, 129.5), .9, violet, 'd8c8ff', 5, .3)
    c = 113
    star(0, c, 8, 0, 2.6, cyan, 1.2, '3fc0d0', d=.9, radii=[10.5, 6.2])
    star(0, c, 8, 0, 2.1, whitehot, 2.2, 'e8f6ff', d=-.4, radii=[8.8, 5])
    front_gem(0, c, 1.8, cyan, 'b8fbff', d=-1.6, n=8)
    front_gem(0, c, 1.8, cyan, 'b8fbff', d=1.6, n=8)


def w98():  # Dawngate key
    shaft('fff1d0', 99, 1.9, 2.2, 8)
    for z in (-58, -13, 10, 40, 70, 93):
        band(z, 2.7, sungold, 2.2)
    for z in (25, 55, 82):
        band(z, 2.45, ember, 1)
    lathe([(-74, 1.6), (-71, 2.6), (-69, 2.2)], sungold)
    box(4.6, A, -64, 5.6, 2.6, 10, sungold)
    box(7.6, A, -61, 2.4, 2.8, 3, 'ffbd50')
    box(7.6, A, -67, 2.4, 2.8, 2.6, 'ffbd50')
    front_gem(5, -64, 1, cyan, 'b8fbff', d=-1.4, n=5)
    lathe([(95, 2.3), (97.5, 3.6), (98.5, 5.4), (100, 5.4), (101, 3.2), (104, 2.6)],
          [sungold, 'ffbd50', sungold, 'ffbd50', sungold, sungold], 12)
    c = 111
    torus(P(0, c), 7, 1.6, sungold, n=18, m=5)
    star(0, c, 12, 5.9, 3.4, whitehot, 1.4, 'ffe08a')
    front_gem(0, c, 2.6, cyan, 'b8fbff', d=-.8, n=8)
    front_gem(0, c, 2.6, cyan, 'b8fbff', d=.8, n=8)
    for x, z in ((0, 121.6), (-10.6, c), (10.6, c)):
        torus(P(x, z), 3, .8, sungold, n=12, m=4)
        coin(x, z, 2.4, 1.2, ember, sides=10)
        front_gem(x, z, 1, 'ffd0a0', ember, d=-.7, n=5)


def w99():  # Umbral corona
    shaft('2a1f3a', 100, 1.9, 2.3, 6)
    for z in (-67, -13, 10, 50, 93):
        band(z, 2.8, sungold, 2.2)
    for z in (30, 70):
        band(z, 2.5, violet, 1)
    lathe([(-74.5, .3), (-71.5, 2.6), (-68, 2.4)], violet)
    lathe([(94, 2.4), (98, 3.6), (100.5, 3)], sungold)
    for s in (-1, 1):
        rod(P(0, 99.5), P(4.6*s, 106.5), .9, .7, sungold, 5)
    c = 112
    star(0, c, 14, 0, 8.5, ember, 1.2, 'e85a1a', d=1.1, radii=[15, 11.5, 13.5, 10.5, 14.2, 12, 11])
    star(0, c, 14, 0, 7.8, sungold, 1.6, 'ffbd50', d=.2, spin=90+180/14, radii=[11.5, 13, 9.8, 12.2, 10.6])
    coin(0, c, 7.2, 4, obsidian, sides=16)
    torus(P(0, c), 7.4, .7, violet, n=18)
    torus(P(0, c, -2.1), 4, .35, '4a3470', n=12)
    for k in range(5):
        a = math.radians(18+16*k)
        front_gem(7.6*math.cos(a), c+7.6*math.sin(a), .9 if k != 2 else 1.3, whitehot, 'ffffff', d=-.9, n=5)
    front_gem(0, c, 1.4, violet, '7c4cc0', d=-2, n=6)


def w100():  # Dayspring
    shaft('f3e6c8', 98, 1.9, 2.3)
    helix(15, 92, 2.15, 3, sungold, .5, sides=4, seg=13)
    helix(15, 92, 2.15, 3, cyan, .45, phase=math.pi, sides=4, seg=13)
    for z in (-67, -13, 10, 92):
        band(z, 2.8, sungold, 2.4)
    lathe([(-71, .3), (-70, 2.4), (-68, 2.4)], sungold)
    gem(P(0, -70.5), P(0, -74.5), 1.6, ember, 'ffb070', 5, .3)
    lathe([(94, 2.4), (97, 3.4), (100, 4.6), (101.8, 4.2)], [sungold, gilt, sungold, sungold], 10)
    rod(P(0, 100), P(0, 109), 1.2, .9, sungold, 6)
    for theta in (18, 90, 162, 234, 306):
        path = [R(theta, 4, 101), R(theta, 7.6, 104.5), R(theta, 10, 110), R(theta, 10.3, 115.5),
                R(theta, 8.6, 120), R(theta, 6.2, 121.6)]
        chain(path, 1.3, .45, sungold, 5)
        tip = R(theta, 5.6, 121.4)
        orb(tip.x, tip.z, 1, ember, d=tip.y-A, n=6, k=3)
    torus(P(0, 113), 10.3, .6, cyan, U=(1, 0, 0), V=(0, 1, 0), n=15)
    orb(0, 112, 4.6, [whitehot, 'ffffff', whitehot, 'ffffff', whitehot, whitehot], n=10)
    front_gem(0, 112, 2.3, cyan, 'b8fbff', d=-4, depth=1.6, n=6)


# Designs keep their original numbers; meshes shift past the legendary swords at Weapon5-11.
for i in range(69, 101):
    globals()['w'+str(i)]()
    done(i+7)
