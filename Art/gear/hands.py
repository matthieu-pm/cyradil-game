# Hands slot: Glove3 .. Glove34 (8 per tier: Common, Rare, Epic, Legendary).
# Forearm-local frame shared with hero.py's Glove loft: fist around z=-56..-47 centred
# near (12,-9), elbow cuff at z=-27 centred near (5,-2). Angle 0 faces front (-y),
# 90 faces the outer side (+x), 180 the back, 270 the body.
import math
from mathutils import Vector

AXIS = [(-60, 12.5, -9.5), (-53, 12, -9), (-47, 10, -8), (-43, 9, -7),
        (-36, 7, -4), (-31, 6, -3), (-29, 5, -2), (-20, 5, -2)]


def ax(z):
    if z <= AXIS[0][0]:
        return AXIS[0][1:]
    for (z0, x0, y0), (z1, x1, y1) in zip(AXIS, AXIS[1:]):
        if z <= z1:
            t = (z-z0)/(z1-z0)
            return x0+(x1-x0)*t, y0+(y1-y0)*t
    return AXIS[-1][1:]


def at(z, a, w, d=None):
    """Point at height z, angle a (degrees) on an ellipse w x d around the forearm axis."""
    d = w if d is None else d
    x, y = ax(z)
    t = math.radians(a)
    return Vector((x+w*math.sin(t), y-d*math.cos(t), z))


def out(z, a):
    t = math.radians(a)
    return Vector((math.sin(t), -math.cos(t), 0))


def tube(rings, palette, n=8):
    """loft() whose rings follow the forearm axis; ring = (z, w, d[, dx, dy])."""
    full = []
    for r in rings:
        z, w, d, *o = r
        dx, dy = o or (0, 0)
        x, y = ax(z)
        full.append((z, w, d, x+dx, y+dy))
    loft(full, palette, n)


def ringpts(z, w, d, n, tilt=0, phase=0, start=0):
    pts = []
    for i in range(n):
        t = tau*i/n + math.radians(start)
        zz = z + tilt*math.sin(t-math.radians(phase))
        x, y = ax(zz)
        pts.append(Vector((x+w*math.sin(t), y-d*math.cos(t), zz)))
    return pts


def band(z, w, h, color, n=8, d=None, tilt=0, phase=0, inset=1.2, start=0, side=None):
    """A thick hoop around the forearm, optionally tilted (spiral wraps)."""
    d = w if d is None else d
    lo_in = ringpts(z-h/2, w-inset, d-inset, n, tilt, phase, start)
    lo = ringpts(z-h/2, w, d, n, tilt, phase, start)
    hi = ringpts(z+h/2, w, d, n, tilt, phase, start)
    hi_in = ringpts(z+h/2, w-inset, d-inset, n, tilt, phase, start)
    bridge(lo_in, lo, side or color)
    bridge(lo, hi, color)
    bridge(hi, hi_in, side or color)


def shell(z0, z1, a0, a1, r0, r1, color, k=3, th=.8, edge=None, top=None):
    """Curved armour plate between heights z0<z1 and angles a0<a1, with thickness.
    top=(b0, b1) narrows or shifts the angles at z1 (pointed or tapered plates)."""
    b0, b1 = top or (a0, a1)
    o0 = [at(z0, a0+(a1-a0)*i/k, r0) for i in range(k+1)]
    o1 = [at(z1, b0+(b1-b0)*i/k, r1) for i in range(k+1)]
    i0 = [at(z0, a0+(a1-a0)*i/k, r0-th) for i in range(k+1)]
    i1 = [at(z1, b0+(b1-b0)*i/k, r1-th) for i in range(k+1)]
    e = edge or color
    for i in range(k):
        poly((o0[i], o0[i+1], o1[i+1], o1[i]), color)
        poly((i0[i+1], i0[i], i1[i], i1[i+1]), e)
        poly((i0[i], i0[i+1], o0[i+1], o0[i]), e)
        poly((o1[i], o1[i+1], i1[i+1], i1[i]), e)
    poly((i0[0], o0[0], o1[0], i1[0]), e)
    poly((o0[k], i0[k], i1[k], o1[k]), e)


def spike(z, a, r, length, width, color, rise=0, sides=4, lean=0):
    base = at(z, a, r-.6)
    tip = base + out(z, a+lean)*length + Vector((0, 0, rise))
    rod(base, tip, width, .08, color, sides)


def gem(c, normal, s, color, rim=None, sides=6, h=None):
    """A cut gem sitting on a surface: girdle, crown and flat table."""
    n = Vector(normal).normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)
    h = s*.7 if h is None else h
    ring = lambda r, lift: [Vector(c)+n*lift+(u*math.cos(tau*i/sides)+v*math.sin(tau*i/sides))*r for i in range(sides)]
    base = ring(s*.8, -.3)
    girdle = ring(s, h*.35)
    crown = ring(s*.55, h)
    if rim:
        setting = ring(s*1.3, -.3)
        lip = ring(s*1.3, h*.25)
        bridge(setting, lip, rim)
        bridge(lip, girdle, rim)
        poly(setting[::-1], rim)
    else:
        bridge(base, girdle, color)
        poly(base[::-1], color)
    bridge(girdle, crown, color)
    poly(crown, color)


def stud(z, a, r, s, color, sides=4):
    p = at(z, a, r-.3)
    rod(p, p+out(z, a)*s*.9, s, s*.45, color, sides)


def thumb(color, r0=2, r1=1.5, tip=None):
    rod((9, -13, -48), (8, -13, -53), r0, r1, color)
    if tip:
        rod((8, -13, -52.5), (7.8, -13, -55), r1*1.02, r1*.7, tip)


def knuckles(color, r=5.1, a=55, size=1.3, z0=-55.2, step=2.2, count=4, sides=4):
    for i in range(count):
        stud(z0+i*step, a, r, size, color, sides)


FIST = [(-56.5, 3.4, 3.8), (-55, 4.8, 4.9), (-50.5, 5.1, 5.3), (-47, 4.1, 4.9)]


def fist(scale=1, top=-47):
    return [(z, w*scale, d*scale) for z, w, d in FIST if z <= top]


# ---------------------------------------------------------------- Common
def glove3():  # Hide mitts: big rounded mitten, fur-rolled cuff, plain hide forearm
    fur, furdark = 'd8c3a0', 'b29a78'
    tube([(-57, 3.6, 4), (-55.5, 5.6, 5.7), (-50, 5.9, 6), (-46.5, 4.6, 5.2), (-44, 4.4, 4.8),
          (-36, 5.2, 5.6), (-30, 5.6, 5.9), (-28, 5.6, 5.9)],
         [hide, hide, hide, bark, hide, hide, bark], 8)
    rod((9, -14, -47), (7.5, -14.2, -53), 2.4, 1.9, hide)
    band(-30.5, 6.9, 4.2, fur, 9, inset=1.6, side=furdark)
    for i in range(9):
        a = i*40+20
        z = -28.5 + (i % 2)*.6
        p, q = at(z, a-14, 6.8), at(z, a+14, 6.8)
        patch((p, q, at(z+2.6, a, 6.4)), fur if i % 2 else furdark)
    band(-44.8, 5.1, 1.4, bark, 8, inset=.8)


def glove4():  # Linen wraps: spiral cloth bands over the whole forearm, loose tail
    cloth, shade, tie = 'd6ccb0', 'aa9d80', '7d5a3f'
    tube(fist(.95) + [(-44, 4, 4.4), (-30, 5.1, 5.4), (-27.5, 5, 5.3)], [shade]*6, 8)
    for j, z in enumerate(range(-54, -27, 3)):
        r = 5.3 if z < -47 else 4.5 + (z+44)*.07 if z < -44 else 4.6+(z+44)*.045
        band(z, r+.35, 2.4, cloth if j % 2 else shade, 8, tilt=1.3, phase=30, inset=1.0)
    thumb(cloth, 2.1, 1.7)
    p = at(-31, 150, 5.6)
    patch((p, p+Vector((0, 1.5, 0)), p+Vector((1.2, 4, -10)), p+Vector((-.4, 2.5, -9))), shade)
    band(-31, 5.7, 1.2, tie, 8, inset=.7)


def glove5():  # Iron cuffs: fingerless dark glove, thick riveted iron wrist band
    leather = '3c3440'
    tube([(-56.5, 3.3, 3.6), (-55, 4.6, 4.7), (-52.5, 4.9, 5.1), (-52, 5.2, 5.4), (-47, 4.3, 5),
          (-44, 4.2, 4.6), (-30, 5.3, 5.6), (-28, 5.2, 5.5)],
         [skin, skin, leather, leather, leather, leather, leather], 8)
    thumb(skin, 2, 1.5)
    rod((9, -13, -48), (8.8, -13, -50), 2.25, 2.1, leather)
    band(-41, 5.6, 6.5, iron, 8, inset=1.5, side=steel)
    for a in range(0, 360, 45):
        stud(-38.8, a+22.5, 5.6, .55, lightsteel)
        stud(-43.2, a+22.5, 5.6, .55, lightsteel)
    band(-29, 5.9, 2, iron, 8, inset=1)


def glove6():  # Laced bracers: tapered leather bracer laced across the front
    glove, bracer, lace = sage, bark, 'd9b98a'
    tube(fist() + [(-44, 4.1, 4.6), (-43, 4.4, 4.8)], [glove]*4 + [bark], 8)
    thumb(glove)
    tube([(-44.5, 4.4, 4.8), (-43, 5.2, 5.4), (-30, 6.4, 6.6), (-27.5, 6.9, 7)],
         [bracer, bracer, hide], 8)
    for k in range(4):
        z = -42 + k*3.4
        for s in (-1, 1):
            p = at(z, s*24, 5.5+(z+43)*.09)
            q = at(z+3.4, -s*24, 5.5+(z+46.4)*.09)
            rod(p, q, .45, .45, lace, 4)
    for z in (-42, -31.8):
        for s in (-1, 1):
            stud(z, s*30, 5.3+(z+43)*.09, .5, lace)


def glove7():  # Quilted gloves: padded ribbed gauntlet in mustard cloth
    pad, seam, palm = 'a48b4e', '6f5f37', ink
    tube(fist(), [palm]*4, 8)
    thumb(palm)
    rings = [(-47.5, 4.6, 5.0)]
    for k in range(6):
        z = -46 + k*3
        r = 5.3 + k*.25
        rings += [(z, r, r+.2), (z+1.5, r-.6, r-.4)]
    rings += [(-28, 5.9, 6.1)]
    tube(rings, [pad if i % 2 == 0 else seam for i in range(len(rings)-1)], 10)


def glove8():  # Studded gloves: dark leather, rows of studs, wrist strap with buckle
    leather, strap = '5a3a2e', hide
    tube(fist() + [(-44, 4.2, 4.7), (-30, 5.5, 5.8), (-28, 5.4, 5.7)],
         [leather]*4 + [leather, leather, bark], 8)
    thumb(leather)
    knuckles(steel, 5.2, 50, 1.1)
    for z in range(-41, -29, 3):
        for a in (65, 95, 125):
            stud(z, a, 4.6+(z+44)*.08+.3, .6, lightsteel)
    band(-45.5, 5, 1.8, strap, 8, inset=.9)
    p = at(-45.5, 95, 5.05)
    box(p.x+.4, p.y, p.z, 1.2, 2.4, 2.6, steel)
    band(-28.7, 6, 1.6, strap, 8, inset=.9)


def glove9():  # Thornproof gloves: canvas glove with a stiff funnel gauntlet cuff
    canvas, cuff, stitch = fern, '6d7a4c', honey
    tube(fist() + [(-44, 4.2, 4.6), (-40, 4.6, 4.9)], [canvas]*5, 8)
    thumb(canvas)
    tube([(-41, 4.7, 5), (-40.5, 5.4, 5.6), (-28.5, 8.6, 8.4), (-27.5, 8.9, 8.7), (-27.6, 7.6, 7.4), (-31, 5.4, 5.6)],
         [cuff, cuff, stitch, cuff, sage], 9)
    for a in (40, 120, 200, 280):
        p, q = at(-40, a, 5.6), at(-29, a+8, 8.4)
        rod(p, q, .35, .35, stitch, 3)


def glove10():  # Mail mitts: checker-shaded chain mail with leather cuff band
    a, b = '6d7685', '4c5464'
    rings = [(-56.5, 3.4, 3.8)]
    zs = [-55, -52.5, -50, -47.5, -45, -42.5, -40, -37.5, -35, -32.5, -30.5]
    for z in zs:
        r = 5.1 if z > -51 and z < -49 else 5 if z < -47 else 4.5 + (z+45)*.08
        rings.append((z, r, r+.2))
    tube(rings, [a if i % 2 else b for i in range(len(rings))], 10)
    thumb(b, 2, 1.5, a)
    tube([(-31, 5.4, 5.6), (-30.5, 6.1, 6.3), (-27.5, 6.1, 6.3), (-27, 5.4, 5.6)], [hide, hide, bark], 8)
    band(-46.4, 5.4, 1.4, hide, 8, inset=1)




# ---------------------------------------------------------------- more helpers
def sweep(rings, palette, n=8, start=0, check=None):
    """Like tube() but with a rotated start angle and optional checkered faces."""
    s = math.radians(start)
    pts = []
    for r in rings:
        z, w, d, *o = r
        dx, dy = o or (0, 0)
        x, y = ax(z)
        pts.append([Vector((x+dx+w*math.sin(tau*i/n+s), y+dy-d*math.cos(tau*i/n+s), z)) for i in range(n)])
    poly(pts[0][::-1], palette[0])
    for j in range(1, len(pts)):
        a, b = pts[j-1], pts[j]
        for i in range(n):
            c = check if check and (i+j) % 2 else palette[j-1]
            poly((a[i-1], a[i], b[i], b[i-1]), c)
    poly(pts[-1], palette[-1])


def fin(origin, U, V, shape, color, th=.6, edge=None):
    """Flat extruded plate: shape is a list of (u, v) in the plane spanned by U and V."""
    U, V = Vector(U).normalized(), Vector(V).normalized()
    T = U.cross(V).normalized()*th/2
    pts = [Vector(origin)+U*u+V*v for u, v in shape]
    front = [p+T for p in pts]
    back = [p-T for p in pts]
    poly(front, color)
    poly(back[::-1], color)
    for i in range(len(pts)):
        poly((front[i], front[i-1], back[i-1], back[i]), edge or color)


def radial(z, a, r, shape, color, th=.6, edge=None, lean=0, tip=0):
    """fin() standing out of the surface at angle a; lean turns the plane about z, tip tilts it back."""
    V = Vector((0, 0, 1)) + out(z, a+90)*tip
    fin(at(z, a, r), out(z, a+lean), V, shape, color, th, edge)


def scales(z0, z1, rows, per, r0, r1, colors, a0=0, a1=360, lift=.9, length=1.7):
    """Overlapping scales; lower rows are drawn last so they sit on top of the row above."""
    span = (a1-a0)/per
    full = abs(a1-a0) >= 359
    for row in range(rows-1, -1, -1):
        z = z0 + (z1-z0)*row/max(1, rows-1)
        r = r0 + (r1-r0)*(z-z0)/max(1e-6, z1-z0)
        shift = span/2 if row % 2 else 0
        h = (z1-z0)/max(1, rows-1)*length
        for k in range(per + (0 if full or not row % 2 else -1)):
            a = a0 + span*(k+.5) + shift
            c = colors[(row+k) % len(colors)] if len(colors) > 2 else colors[row % len(colors)]
            tl, tr = at(z+h*.45, a-span*.62, r), at(z+h*.45, a+span*.62, r)
            ml, mr = at(z-h*.15, a-span*.55, r+lift*.6), at(z-h*.15, a+span*.55, r+lift*.6)
            tip = at(z-h*.55, a, r+lift)
            patch((tl, ml, tip, mr, tr), c)


def zigzag(z, r, amp, count, h, color, lift=.25):
    top = [at(z+h/2+amp*(1 if i % 2 else -1), i*360/(2*count), r+lift) for i in range(2*count)]
    bot = [at(z-h/2+amp*(1 if i % 2 else -1), i*360/(2*count), r+lift) for i in range(2*count)]
    for i in range(2*count):
        patch((bot[i-1], bot[i], top[i], top[i-1]), color)


def leaf(c, U, V, length, width, color, vein=None, th=.4):
    fin(c, U, V, [(0, 0), (width*.5, length*.35), (0, length), (-width*.5, length*.35)], color, th)
    if vein:
        fin(c+(U.cross(V)).normalized()*th*.6, U, V, [(.12, .4), (.12, length*.8), (-.12, length*.8), (-.12, .4)], vein, .1)


def helix(z0, z1, a0, turns, r0, r1, radius, color, steps=14, sides=5):
    pts = []
    for k in range(steps+1):
        t = k/steps
        pts.append(at(z0+(z1-z0)*t, a0+360*turns*t, r0+(r1-r0)*t))
    for p, q in zip(pts, pts[1:]):
        rod(p, q, radius, radius, color, sides)
    return pts


def claw(z, a, r, length, base, color, tip=None, curl=-2.5):
    p = at(z, a, r-.5)
    q = p + out(z, a)*length*.55 + Vector((0, 0, -length*.2))
    e = q + out(z, a)*length*.3 + Vector((0, 0, curl))
    rod(p, q, base, base*.6, color, 4)
    rod(q, e, base*.6, .06, tip or color, 4)


def R(z):
    """Radius of a plain forearm sleeve at height z (wrist -44 to elbow -28)."""
    return 4.4 + (z+44)*.075


def plain(color, cuff=None, scale=1, top=-28, palette=None, n=8):
    tube(fist(scale) + [(-44, 4.2*scale, 4.6*scale), (top, R(top), R(top)+.3)],
         palette or [color]*5 + [cuff or color], n)
    thumb(color, 2*scale, 1.5*scale)


# ---------------------------------------------------------------- Rare
def glove11():  # Falconer gauntlet: thick hawking glove, padded outer patch, brass ring and jess
    tube(fist(1.1) + [(-44, 4.7, 5.0), (-41, 5.4, 5.6), (-28.5, 7.6, 7.6), (-27.3, 7.9, 7.9), (-27.4, 6.8, 6.8), (-31, 5.4, 5.6)],
         [hide, hide, hide, bark, hide, hide, honey, honey, bark], 9)
    rod((9, -14.4, -47.5), (7.8, -14.4, -53.5), 2.3, 1.8, hide)
    shell(-39, -30.5, 60, 135, 5.9, 7.6, honey, 3, 1.2, bark)
    for z, rr in ((-38, 6.2), (-31.5, 7.6)):
        for a in (66, 129):
            stud(z, a, rr, .6, brass)
    c = at(-45, 100, 5.4)
    ring = [c + out(-45, 100)*(1+math.cos(tau*i/8))*1.1 + Vector((0, 0, math.sin(tau*i/8)*1.3-1.3)) for i in range(8)]
    for p, q in zip(ring, ring[1:]+ring[:1]):
        rod(p, q, .35, .35, brass, 4)
    low = ring[4] + Vector((0, 0, -.4))
    patch((low+out(-45, 190)*.5, low-out(-45, 190)*.5, low+out(-45, 100)*1.2+Vector((0, 0, -7))-out(-45, 190)*.6,
           low+out(-45, 100)*1.2+Vector((0, 0, -7))+out(-45, 190)*.6), wine)
    band(-44.6, 5.2, 1.6, honey, 9, inset=.8)


def glove12():  # Archer bracers: long guard plate on the inner forearm with a leaf motif
    plain(pine, palette=[pine]*6, top=-28)
    shell(-43.5, -29.5, 215, 395, 5.3, 6.6, honey, 6, 1.1, bark)
    for z in (-41.5, -31.5):
        rp = 5.3 + (z+43.5)*1.3/14
        band(z, R(z)+.45, 1.3, bark, 8, inset=.8)
        shell(z-.75, z+.75, 210, 400, rp+.35, rp+.35, bark, 6, 1.2)
        stud(z, 330, rp+.35, .55, brass)
    base = at(-39.5, 330, R(-39.5)+1.25)
    up = Vector((0, 0, 1))
    leaf(base, out(-39, 330+90), up, 7, 3.4, jade, '9fd9a8')
    leaf(base+Vector((0, 0, 2.5)), out(-38, 330+90)*.6+up*.8, up*.6-out(-38, 330+90)*.8, 4, 2, '2a6e5c')
    knuckles(honey, 5.1, 45, 1, count=2, z0=-54.5, step=3)


def glove13():  # Tidewoven gloves: blue cloth with foam wave bands and a scalloped cuff
    foam = 'dfe8e2'
    tube(fist() + [(-44, 4.2, 4.6), (-28, 5.6, 5.9)], [night]*4 + [lake, lake], 10)
    thumb(night)
    zigzag(-41, R(-41), .9, 6, 1.1, foam)
    zigzag(-36, R(-36), .9, 6, 1.1, teal)
    zigzag(-52, 5.1, .7, 6, .9, lake)
    for i in range(9):
        a = i*40
        r = 6.2
        patch((at(-27.5, a-21, r), at(-27.5, a+21, r), at(-30.5, a+16, r+.5), at(-32.3, a, r+.6), at(-30.5, a-16, r+.5)),
              blue if i % 2 else teal)
    band(-27.8, 6.3, 1.2, foam, 9, inset=1.2)


def glove14():  # Smith gauntlets: bucket cuff, steel knuckle guard, glowing forge band
    scorch = 'e2702e'
    tube(fist(1.05) + [(-44, 4.4, 4.8), (-41, 4.9, 5.1)], [bark]*5, 8)
    thumb(bark, 2.1, 1.6)
    sweep([(-41.5, 4.9, 5.1), (-41, 7.3, 7.3), (-28, 7.6, 7.6), (-27.5, 6.4, 6.4), (-31, 5.3, 5.5)],
          [ink, hide, ink, ink], 6, 30)
    band(-28.6, 7.9, 1.4, ink, 6, inset=1.4, start=30)
    band(-39.8, 7.6, 1.2, scorch, 6, inset=1.4, start=30)
    for a in (90, 150, 210, 270, 330, 30):
        stud(-34, a, 7.45 if a % 60 == 30 else 6.8, .7, brass, 6)
    shell(-56, -48.5, 10, 95, 5.6, 5.5, steel, 3, 1, iron)


def glove15():  # Wolfpelt bracers: shaggy grey fur rows, ivory claws, leather strap
    furs = ['6b6a72', '9a99a3', '807f88']
    plain(bark, palette=[bark]*6)
    for row, z in enumerate((-29, -33.5, -38, -42.5)):
        r = R(z)+.4
        for k in range(9):
            a = k*40 + row*20
            c = furs[(k+row) % 3]
            p, q = at(z, a-24, r), at(z, a+24, r)
            tip = at(z-6, a+6, r+1.6)
            patch((p, q, tip), c)
            patch((at(z, a-14, r-.3), at(z, a+14, r-.3), at(z+2.2, a, r+.6)), c)
    for i in range(4):
        claw(-55.3+i*2.2, 58, 5.2, 3.4, .55, ivory)
    band(-45.6, 5, 1.6, hide, 8, inset=.9)


def glove16():  # Duelist gloves: slim black glove, tall pointed cuff tongue with a red diamond
    trim = 'c9c3d4'
    tube(fist(.95) + [(-44, 4, 4.4), (-33, 5, 5.3), (-28, 6.4, 6.4), (-27.6, 5.4, 5.6)],
         [ink]*5 + ['4a3f55', wine, wine], 8)
    thumb(ink, 1.9, 1.4)
    o = 90
    shell(-34, -19.5, o-42, o+42, 5.6, 7.8, '6a5d80', 4, .9, wine, top=(o-2, o+2))
    patch([at(-30, o, 7.0), at(-27, o-10, 7.25), at(-24, o, 7.5), at(-27, o+10, 7.25)], wine)
    patch([at(-29, o, 7.15), at(-27, o-4.5, 7.35), at(-25, o, 7.55), at(-27, o+4.5, 7.35)], trim)
    stud(-45, 100, 4.6, .6, trim, 6)
    band(-44.5, 4.6, .9, wine, 8, inset=.5)


def glove17():  # Scale bracers: overlapping bronze scales on a dark glove
    plain(ink, palette=[ink]*5 + [hide])
    scales(-43.5, -30, 6, 9, R(-43.5)+.2, R(-30)+.2, [brass, '8a5a32'], lift=1.1, length=1.6)
    band(-29, R(-29)+1.5, 2, hide, 9, inset=1.4)
    band(-45, 4.9, 1.3, brass, 8, inset=.8)


def glove18():  # Runner gloves: light low-cut glove with swept-back feathers at the cuff
    tip_c = 'c45a3c'
    tube(fist(.97) + [(-44, 4.1, 4.5), (-40, 4.6, 4.9), (-28, 5.6, 5.9)], [pine, pine, pine, lime, pine, pine], 8)
    thumb(pine, 2, 1.5, lime)
    zigzag(-40.5, 4.65, .8, 5, 1.2, pine, .3)
    band(-29, 6.1, 1.8, lime, 8, inset=1)
    for k, (z, a, ln) in enumerate(((-42, 105, 11), (-41, 130, 10), (-40, 80, 8.5))):
        o = at(z, a, R(z)-.2)
        U = (out(z, a)*.35 + Vector((0, 0, 1))).normalized()
        V = out(z, a+90)
        shape = [(0, -.6), (ln*.75, -1.4), (ln, 0), (ln*.75, 1.2), (0, .6)]
        fin(o, U, V, shape, ivory if k != 1 else 'e6dcc6', .35)
        fin(o+U*ln*.62, U, V, [(0, -1.45), (ln*.38, 0), (0, 1.3), (ln*.12, 0)], tip_c, .55)
    knuckles(lime, 5.1, 50, 1, count=4)


# ---------------------------------------------------------------- Epic
def glove19():  # Breaker fists: stepped steel lames and a spiked knuckle plate, ruby at the wrist
    tube(fist(1.08) + [(-44, 4.4, 4.8), (-28, 5.4, 5.6)], [ink]*6, 8)
    thumb(steel, 2.2, 1.7, lightsteel)
    for k, z in enumerate((-44, -39, -34)):
        tube([(z, R(z)+.2, R(z)+.4), (z+.4, R(z)+.9, R(z)+1.1), (z+5.6, R(z+5.6)+2, R(z+5.6)+2.2),
              (z+5.8, R(z+5.6)+.3, R(z+5.6)+.5)], [steel, steel, lightsteel], 8)
    shell(-56.5, -47.5, 10, 100, 6.2, 5.9, lightsteel, 4, 1.4, steel)
    for i in range(4):
        spike(-55.5+i*2.5, 55, 6.4, 3.2, .9, lightsteel, sides=4)
    for z in (-51.5, -49.5):
        shell(z, z+2.2, 110, 200, 5.6, 5.4, steel, 3, .8)
    gem(at(-45.5, 95, 4.8), out(-45, 95), 1.3, wine, gilt)
    band(-28.3, 7.6, 1.6, gilt, 8, inset=1.8)


def glove20():  # Sunplate gauntlets: white enamel with a gilt sunburst cuff and sun disc
    enamel, flare = 'fff1d6', 'ff9a2a'
    tube(fist() + [(-44, 4.2, 4.6), (-29, 5.6, 5.9), (-28, 6.6, 6.6), (-27.5, 5.6, 5.9)],
         [enamel, enamel, enamel, gilt, enamel, gilt, gilt], 10)
    thumb(gilt, 2, 1.5, enamel)
    shell(-55.5, -48, 15, 100, 5.6, 5.6, gilt, 4, 1)
    for i in range(12):
        a = i*30
        ln = 4.6 if i % 2 else 3
        rise = Vector((0, 0, ln))
        p, q = at(-28.5, a-11, 6.4), at(-28.5, a+11, 6.4)
        tip = at(-28.5, a, 6.4+ln*.55) + rise
        patch((p, q, tip), gilt if i % 2 else flare)
    band(-44.6, 5, 1.6, gilt, 10, inset=.8)
    shell(-42, -33, 55, 125, R(-42)+.2, R(-33)+.2, gilt, 3, .9)
    gem(at(-37.5, 90, R(-37.5)+.6), out(-37.5, 90), 1.8, flare, gilt, 8)


def glove21():  # Frostbound bracers: silver bracer with jutting ice crystals and a cyan gem
    ice, deep, glow = 'cdeefc', '86c6ea', '6fe8ff'
    plain(night, palette=[night]*6)
    tube([(-43.5, 4.7, 4.9), (-43, 5.3, 5.5), (-30.5, 6.3, 6.5), (-29.5, 5.5, 5.7)], [lightsteel, lightsteel, steel], 6)
    shell(-42, -32, 70, 110, 5.6, 6.4, steel, 2, .9)
    for z, a, ln, rise, c in ((-30, 60, 6, 4, ice), (-30.5, 100, 7.5, 3, deep), (-29.5, 140, 5, 4.5, ice),
                              (-31, 20, 4.5, 3.5, deep), (-30, 200, 4.5, 4, ice), (-42, 110, 4, -1.5, deep)):
        base = at(z, a, R(z)+.8)
        rod(base, base+out(z, a)*ln*.6+Vector((0, 0, rise)), 1.2, .08, c, 4)
    gem(at(-37, 90, 6.3), out(-37, 90), 1.5, glow, lightsteel, 4)
    band(-45.2, 5.1, 1.6, lightsteel, 8, inset=.8)
    stud(-52, 70, 5.2, .8, ice, 4)


def glove22():  # Thornguard: green gauntlet wound with a thorned vine, rose on the back of the hand
    plate, vine, rose = '3e6b3a', '5f7f34', 'c2384a'
    tube(fist() + [(-44, 4.3, 4.7), (-29, 5.7, 5.9)], [pine]*5 + [plate], 8)
    thumb(pine)
    shell(-43.5, -30, 40, 140, R(-43.5)+.5, R(-30)+.5, plate, 4, 1, pine)
    pts = helix(-46, -29, 200, 1.6, 5.1, 6.6, .45, vine, 16)
    for k, p in enumerate(pts[1:-1]):
        if k % 2 == 0:
            d = (p - Vector((*ax(p.z), p.z))).normalized()
            rod(p, p+d*1.8+Vector((0, 0, .7)), .32, .05, ivory if k % 4 else rose, 4)
    c = at(-51, 120, 5.5)
    n = out(-51, 120)
    u = n.orthogonal().normalized()
    v = n.cross(u)
    for i in range(5):
        t = tau*i/5
        d = u*math.cos(t) + v*math.sin(t)
        patch((c+n*.3+d*.8, c+n*1.1+d*3.2+(u*math.cos(t+.7)+v*math.sin(t+.7))*1.3, c+n*.7+d*3.3), rose)
    gem(c+n*.4, n, 1.3, 'e0596b', None, 5)
    band(-28.8, 7.2, 1.8, gilt, 8, inset=1.6)
    band(-45.3, 5, 1.4, gilt, 8, inset=.8)


def glove23():  # Warden vambraces: teal enamel lames, silver ridge and an elbow cop with a jade gem
    plain(ink, palette=[ink]*6)
    for z in (-44, -40, -36, -32):
        tube([(z, R(z)+.3, R(z)+.5), (z+.4, R(z)+.9, R(z)+1.1), (z+4.4, R(z+4.4)+1.6, R(z+4.4)+1.8),
              (z+4.5, R(z+4.4)+.5, R(z+4.4)+.7)], [teal, teal, lightsteel], 8)
    p, q = at(-44, 90, R(-44)+1.1), at(-27.5, 90, R(-27.5)+2)
    rod(p, q, .7, .7, lightsteel, 4)
    shell(-33, -26, 50, 130, 7.6, 7.4, lightsteel, 4, 1.1, steel, top=(68, 112))
    gem(at(-30, 90, 7.6), out(-30, 90), 1.7, jade, gilt, 6)
    shell(-55.5, -48, 20, 95, 5.5, 5.4, teal, 3, 1, lightsteel)
    band(-45.4, 5.1, 1.4, lightsteel, 8, inset=.8)


def glove24():  # Viper gauntlets: violet scale weave, long curved talons, venom gems along the ridge
    a, b, venom = '3a2448', '5a3470', 'b7e04a'
    rings = [(-56.5, 3.4, 3.8), (-55, 4.8, 4.9), (-52.5, 5.2, 5.4), (-50, 5.1, 5.3), (-47, 4.1, 4.9)]
    rings += [(z, R(z)+.1, R(z)+.4) for z in range(-44, -28, 3)] + [(-28, 5.8, 6)]
    sweep(rings, [a]*(len(rings)-1), 8, 0, b)
    thumb(a, 2, 1.5, b)
    for i in range(4):
        claw(-55.2+i*2.2, 50, 5.2, 4.6, .6, 'e7f0c8', venom, -3)
    for i in range(9):
        aa = i*40
        p, q = at(-28, aa-17, 6.3), at(-28, aa+17, 6.3)
        patch((p, q, at(-33, aa, 6.6)), b if i % 2 else a)
        patch((at(-28.2, aa-6, 6.45), at(-28.2, aa+6, 6.45), at(-31.8, aa, 6.75)), venom)
    band(-27.8, 6.4, 1, a, 9, inset=1)
    for z in (-42, -38, -34):
        gem(at(z, 90, R(z)+.3), out(z, 90), .95, venom, a, 4)


def glove25():  # Mooncrest bracers: midnight cloth, silver bracer and a great crescent fin
    silver, pearl = 'd8dde6', 'f4f0ff'
    plain(night, palette=[night]*6)
    tube([(-43, 4.6, 4.8), (-42.5, 5.4, 5.6), (-30.5, 6.2, 6.4), (-29.5, 5.5, 5.7)], [silver, silver, lake], 8)
    band(-29.5, 6.3, 1.4, lake, 8, inset=1.2)
    band(-42.6, 5.6, 1.2, lake, 8, inset=1.2)
    outer = [(7.6*math.cos(math.radians(d))+.4, 7.6*math.sin(math.radians(d))) for d in range(-80, 81, 16)]
    inner = [(-2.6+6.6*math.cos(math.radians(d))+.4, 6.6*math.sin(math.radians(d))) for d in range(66, -67, -22)]
    radial(-36, 90, 5.6, outer+inner, silver, 1.1, lake)
    gem(at(-51, 120, 5.4), out(-51, 120), 1.3, pearl, silver, 8)
    shell(-55.5, -48, 25, 95, 5.5, 5.4, silver, 3, .9)


def glove26():  # Bulwark fists: oversized square gauntlet, gilt rivets, amber gem
    amber = 'ffae3a'
    sweep([(-57, 4.4, 4.6), (-55.5, 6.8, 6.8), (-48.5, 7, 7), (-47, 5.6, 5.6), (-44, 5.4, 5.4)],
          [iron, iron, iron, steel, steel], 4, 45)
    rod((8.5, -15.5, -47), (7.5, -15.5, -54), 2.5, 2, iron, 4)
    sweep([(-44.5, 5.4, 5.4), (-44, 7, 7), (-29, 8.2, 8.2), (-27.5, 8.4, 8.4), (-27.4, 6.6, 6.6), (-31, 5.3, 5.5)],
          [steel, '5d6a80', gilt, gilt, steel], 4, 45)
    for k in range(4):
        a = 45 + 90*k
        rod(at(-44, a, 7.1), at(-29, a, 8.3), .7, .8, gilt, 4)
    for k in range(4):
        a = 45 + 90*k
        for z, rr in ((-41.5, 7.6), (-31.5, 8.5)):
            stud(z, a, rr*.72, .75, gilt, 6)
    band(-46.6, 7.6, 1.3, gilt, 4, inset=1.8, start=45)
    gem(at(-36, 90, 6.1), out(-36, 90), 2, amber, gilt, 6)
    for z in (-54, -51):
        stud(z, 0, 4.9, .8, gilt, 6)


# ---------------------------------------------------------------- Legendary
def flame(z, a, r, h, w, colors):
    shape = [(-w, 0), (w, 0), (w*.75, h*.35), (w*1.05, h*.7), (w*.3, h*.5), (w*.1, h), (-w*.35, h*.45),
             (-w*.95, h*.62), (-w*.7, h*.25)]
    o = at(z, a, r)
    T = out(z, a+90)
    V = (Vector((0, 0, 1))+out(z, a)*.35).normalized()
    fin(o, T, V, shape, colors[0], .7)
    fin(o+out(z, a)*.5, T, V, [(u*.55, v*.6) for u, v in shape], colors[1], .5)


def glove27():  # Emberheart gauntlets: black iron cracked with ember light, flame cuff, molten core
    blk, ember, hot, core = '241b24', 'ff6a1c', 'ffc642', 'fff0a0'
    tube(fist(1.05) + [(-44, 4.5, 4.8), (-29, 6, 6.2), (-28, 6.3, 6.4)], [blk]*4 + [blk, '3a2a2e', ember], 8)
    thumb(blk, 2.1, 1.6, '3a2a2e')
    for z0, a0 in ((-43, 40), (-41, 120), (-38, 250), (-42, 330)):
        pts = [at(z0+k*3, a0+(14 if k % 2 else -14), R(z0+k*3)+.35) for k in range(5)]
        for p, q in zip(pts, pts[1:]):
            rod(p, q, .38, .38, ember if k % 2 else hot, 4)
    for i in range(7):
        flame(-30.5, i*360/7, 6.1, 6.5 if i % 2 else 8.5, 2.6, [ember, hot])
    shell(-56, -48, 15, 100, 5.8, 5.7, '3a2a2e', 4, 1.2, blk)
    c = at(-51.5, 125, 5.3)
    gem(c, out(-51.5, 125), 1.9, hot, ember, 6, 1.6)
    gem(c+out(-51.5, 125)*.6, out(-51.5, 125), 1.1, core, None, 6, 1.6)
    band(-45.4, 5.2, 1.6, '3a2a2e', 8, inset=.8)
    for i in range(4):
        spike(-55.6+i*2.4, 50, 5.9, 2.2, .7, hot)


def glove28():  # Starweave gloves: indigo cloth with gold constellations and a star-pointed cuff
    indigo, dusk, star, glow = '1c1840', '2e2a6b', 'ffd86a', '7ef3ff'
    tube(fist() + [(-44, 4.2, 4.6), (-30, 5.5, 5.8)], [indigo]*4 + [dusk, dusk], 10)
    thumb(indigo, 2, 1.5, star)
    n = 10
    top = [at(-23.5 if i % 2 == 0 else -28, 360*i/n, 9.2 if i % 2 == 0 else 6.6) for i in range(n)]
    bot = [at(-31, 360*i/n, 5.7) for i in range(n)]
    for i in range(n):
        patch((bot[i-1], bot[i], top[i], top[i-1]), dusk if i % 2 else '3d3888')
    for i in range(n):
        p, q = top[i-1], top[i]
        rod(p, q, .35, .35, star, 4)
    for i in range(0, n, 2):
        gem(top[i], top[i]-Vector((*ax(top[i].z), top[i].z+3)), .75, glow, star, 4, .8)
    for z, a in ((-42, 30), (-39, 60), (-35, 45), (-36, 95), (-41, 120), (-33, 140), (-38, 330), (-34, 300), (-47.5, 90)):
        stud(z, a, R(z)+.2 if z > -44 else 4.8, .45, star, 4)
    for (z1, a1), (z2, a2) in (((-42, 30), (-39, 60)), ((-39, 60), (-35, 45)), ((-39, 60), (-36, 95)), ((-36, 95), (-33, 140))):
        rod(at(z1, a1, R(z1)+.1), at(z2, a2, R(z2)+.1), .16, .16, star, 3)
    gem(at(-51, 110, 5.3), out(-51, 110), 1.4, glow, star, 4)
    band(-45, 5, 1.4, star, 10, inset=.8)


def glove29():  # Dragonscale gauntlets: crimson scales, horned ridge, golden claws, amber eye
    red, dark_red, horn, eye = 'b3262e', '6e1820', 'f3dfb4', 'ffb020'
    tube(fist(1.05) + [(-44, 4.4, 4.7), (-28, 5.7, 6)], [dark_red]*6, 8)
    thumb(dark_red, 2.1, 1.6, gilt)
    scales(-44, -29.5, 7, 9, R(-44)+.2, R(-29.5)+.3, [red, 'd0453a', dark_red], lift=1.1, length=1.5)
    scales(-55, -48.5, 3, 5, 5.3, 5.2, [red, 'd0453a'], 20, 160, .8, 1.5)
    for k, z in enumerate((-43, -39, -35, -31, -27.5)):
        base = at(z, 100, R(z)+.5)
        ln = 3 + k*.9
        tip = base + out(z, 100)*ln*.65 + Vector((0, 0, ln*.8))
        rod(base, tip, 1 + k*.12, .08, horn if k < 4 else gilt, 4)
    for i in range(4):
        claw(-55.3+i*2.2, 45, 5.3, 3.8, .6, gilt, gold, -2.5)
    band(-28.4, 6.9, 1.6, gilt, 8, inset=1.4)
    c = at(-45.5, 95, 4.9)
    gem(c, out(-45, 95), 1.6, eye, gilt, 6, 1.1)
    patch([c+out(-45, 95)*1.2+Vector((0, 0, .9)), c+out(-45, 95)*1.25+out(-45, 185)*.25,
           c+out(-45, 95)*1.2+Vector((0, 0, -.9)), c+out(-45, 95)*1.25-out(-45, 185)*.25], ink)


def glove30():  # Stormcaller bracers: silver-blue plate, lightning fins and glowing coils
    bolt, coil, plate = '7ff8ff', 'd6fbff', '2c4f86'
    tube(fist() + [(-44, 4.3, 4.6), (-28, 5.7, 5.9)], [night]*4 + [plate, plate], 8)
    thumb(lightsteel, 2, 1.5, plate)
    for z in (-41, -37, -33):
        band(z, R(z)+.6, .8, coil, 10, inset=1)
    tube([(-29.5, 5.6, 5.8), (-29, 6.6, 6.7), (-27.5, 7.1, 7.1), (-27.3, 5.8, 6)], [lightsteel, lightsteel, steel], 8)
    shape = [(u*1.15, v*1.15) for u, v in ((0, 0), (1.8, 0), (3.8, 4.2), (3, 4.2), (5.8, 11), (1.6, 5.4), (2.4, 5.4), (.4, 1.2))]
    radial(-42, 90, R(-42)+.2, shape, bolt, .8, coil)
    radial(-39, 150, R(-39)+.2, [(u*.75, v*.75) for u, v in shape], bolt, .7, coil)
    radial(-39, 30, R(-39)+.2, [(u*.6, v*.6) for u, v in shape], bolt, .6, coil)
    shell(-56, -48, 15, 100, 5.7, 5.6, lightsteel, 4, 1.1, steel)
    gem(at(-51.5, 120, 5.6), out(-51.5, 120), 1.4, bolt, gilt, 6)
    band(-45, 5.1, 1.6, gilt, 8, inset=.8)


def glove31():  # Rootbound gauntlets: woven living roots, leafy cuff and glowing green runes
    wood, wood2, rune, leafc, leafd = '5a3a24', '7a5232', '8dff9e', '4f9e3a', '2f6b2c'
    tube(fist(1.04) + [(-44, 4.3, 4.6), (-28, 5.5, 5.7)], [wood]*6, 7)
    thumb(wood2, 2.1, 1.6)
    for k in range(5):
        helix(-47, -28.5, k*72, .35, 4.8, 6.2, .75, wood2 if k % 2 else wood, 8, 5)
    for z in (-41, -36, -31.5):
        for a in (50, 130, 230, 310):
            p = at(z-1, a, R(z)+.35)
            q = at(z+1, a+8, R(z)+.35)
            rod(p, q, .32, .32, rune, 3)
    for i in range(9):
        a = i*40
        o = at(-29, a, 6.1)
        U = (out(-29, a)*.8 + Vector((0, 0, .6))).normalized()
        leaf(o, out(-29, a+90), U, 6.5 if i % 2 else 5, 2.8, leafc if i % 2 else leafd, 'b8f08a')
    gem(at(-51.5, 110, 5.5), out(-51.5, 110), 1.5, rune, wood2, 5)
    band(-45.2, 5.1, 1.5, wood2, 7, inset=.8)


def glove32():  # Seraph vambraces: white and gold plate, feathered wing and a floating-look halo
    white_plate, halo = 'f6f2ea', '8ff4ff'
    tube(fist() + [(-44, 4.3, 4.6), (-28, 5.6, 5.9)], [white_plate]*5 + [gilt], 8)
    thumb(white_plate, 2, 1.5, gilt)
    tube([(-43, 4.8, 5), (-42.5, 5.5, 5.7), (-29, 6.5, 6.7), (-28, 6.9, 7), (-27.6, 5.7, 5.9)],
         [gilt, white_plate, gilt, gilt], 8)
    shell(-55.5, -48, 15, 100, 5.6, 5.5, gilt, 4, .9)
    for k in range(5):
        z = -31 - k*1.8
        ln = 13 - k*1.8
        o = at(z, 120, R(z)+1)
        U = (out(z, 120)*.55 + Vector((0, 0, 1))).normalized()
        V = out(z, 120+90)*-1
        fin(o, U, (out(z, 120)-Vector((0, 0, .4))).normalized(),
            [(0, -.8), (ln*.8, -.6), (ln, .9), (ln*.7, 2.1), (0, 1.1)], white_plate if k % 2 else 'e3e9f2', .5, gilt)
    band(-46.2, 6.8, 1.1, halo, 12, inset=.8)
    for a in (30, 150, 270):
        p, q = at(-46.2, a, 4.4), at(-46.2, a, 6.2)
        rod(p, q, .35, .35, gilt, 4)
    gem(at(-37, 60, 6.1), out(-37, 60), 1.3, halo, gilt, 6)


def glove33():  # Abyssal claws: deep-sea gauntlet, glowing claw tips, coral crest and pearls
    abyss, deep, glow, coral, pearl = '0f2c33', '19505a', '5ff2ff', 'ff7a6b', 'f3ecf7'
    rings = [(-56.5, 3.4, 3.8), (-55, 4.8, 4.9), (-50.5, 5.1, 5.3), (-47, 4.1, 4.9), (-44, 4.3, 4.6),
             (-40, 4.8, 5), (-36, 5.1, 5.3), (-32, 5.4, 5.6), (-28, 5.8, 6)]
    sweep(rings, [abyss]*8, 8, 0, deep)
    thumb(abyss, 2, 1.5, glow)
    for i in range(4):
        claw(-55.4+i*2.3, 48, 5.2, 6.5, .65, deep, glow, -4)
    for k, (a, h) in enumerate(((60, 8), (110, 10), (160, 7), (20, 6), (210, 6))):
        base = at(-29.5, a, 5.8)
        top = base + out(-29.5, a)*h*.4 + Vector((0, 0, h))
        rod(base, top, .9, .3, coral, 5)
        mid = base + (top-base)*.55
        rod(mid, mid + out(-29.5, a+40)*2.5 + Vector((0, 0, 2.5)), .45, .2, coral, 4)
        rod(mid, mid + out(-29.5, a-40)*2 + Vector((0, 0, 1.6)), .4, .2, 'ffa08a', 4)
        gem(top, top-base, .45, glow, None, 4, .5)
    for z, a in ((-40, 90), (-35, 75), (-35, 105)):
        gem(at(z, a, R(z)+.2), out(z, a), .9, pearl, deep, 8, .8)
    band(-28.6, 6.6, 1.4, deep, 8, inset=1.2)
    band(-45.4, 5, 1.2, glow, 8, inset=.6)


def glove34():  # Sovereign gauntlets: royal purple plate, gold filigree, jewelled crown cuff
    royal, royal2, ruby, sapph = '4a2470', '6d3aa0', 'ff3c5a', '4fa8ff'
    tube(fist(1.04) + [(-44, 4.4, 4.7), (-28, 5.8, 6)], [royal]*6, 8)
    thumb(gilt, 2.1, 1.6, royal2)
    tube([(-43, 4.9, 5.1), (-42.5, 5.6, 5.8), (-30, 6.6, 6.8), (-29.5, 6.9, 7)], [gilt, royal2, gilt], 8)
    for z in (-39, -34):
        band(z, R(z)+1.6, .9, gilt, 8, inset=1)
    for i in range(8):
        a = i*45 + 22.5
        p, q = at(-29.8, a-17, 7.1), at(-29.8, a+17, 7.1)
        tip = at(-23.5, a, 7.9)
        mid = at(-27, a, 7.6)
        patch((p, q, at(-26.5, a+10, 7.5), tip, at(-26.5, a-10, 7.5)), gilt)
        gem(mid+out(-27, a)*.1, out(-27, a), .75, ruby if i % 2 else sapph, None, 4, .6)
    shell(-56, -48, 10, 100, 5.8, 5.7, gilt, 4, 1.1, royal2)
    for i in range(3):
        z = -54.5 + i*2.6
        gem(at(z, 55, 6.3), out(z, 55), .95, ruby, gilt, 6, .8)
    gem(at(-37, 90, R(-37)+1.6), out(-37, 90), 1.6, ruby, gilt, 6)
    band(-45.3, 5.3, 1.5, gilt, 8, inset=.8)


ITEMS = [glove3, glove4, glove5, glove6, glove7, glove8, glove9, glove10,
         glove11, glove12, glove13, glove14, glove15, glove16, glove17, glove18,
         glove19, glove20, glove21, glove22, glove23, glove24, glove25, glove26,
         glove27, glove28, glove29, glove30, glove31, glove32, glove33, glove34]
for index, build in enumerate(ITEMS, 3):
    build()
    part('Glove'+str(index), 111, 23, show=False).location.y -= 2
