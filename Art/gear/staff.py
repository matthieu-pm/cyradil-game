# 32 staves, Weapon5..Weapon36: grip at the origin, shaft along Z at x=0, y=-5,
# focal point around z 110 where the spell spawns. Runs inside hero.py's globals.
from math import pi, sin, cos, tau, radians

Y = -5


def P(x=0, z=0, y=0):
    return Vector((x, Y+y, z))


def Q(r, k, n, z, off=0):
    # Point on a ring around the shaft, phased like loft() so posts meet its corners.
    t = tau*(k+off)/n
    return P(r*sin(t), z, -r*cos(t))


def cycle(cols, n):
    cols = [cols] if isinstance(cols, str) else cols
    return [cols[k % len(cols)] for k in range(n)]


def stick(z0, z1, r0, r1, c, sides=6, x=0, y=0):
    loft([(z0, r0, r0, x, Y+y), (z1, r1, r1, x, Y+y)], [c], sides)


def bands(zs, h, r, c, sides=8):
    for z in zs:
        stick(z, z+h, r, r, c, sides)


def gem(z, r, lo, hi, c1, c2, sides=6, x=0, y=0, d=None):
    d = d or r
    loft([(z-lo, .15, .15, x, Y+y), (z, r, d, x, Y+y), (z+hi, .15, .15, x, Y+y)], [c1, c2], sides)


def orb(z, r, cols, sides=8, rings=4, x=0, y=0, d=None, h=None):
    d, h = d or r, h or r
    rings_ = [(z-h*cos(pi*k/rings), max(r*sin(pi*k/rings), .15), max(d*sin(pi*k/rings), .15), x, Y+y)
              for k in range(rings+1)]
    loft(rings_, cycle(cols, rings), sides)


def chain(points, radii, cols, sides=6):
    cols = cycle(cols, len(points)-1)
    for k in range(len(points)-1):
        rod(points[k], points[k+1], radii[k], radii[k+1], cols[k], sides)


def arc(c, R, a0, a1, n, r0, r1, cols, u=(1, 0, 0), v=(0, 0, 1), sides=5, mid=None):
    c, u, v = Vector(c), Vector(u), Vector(v)
    pts = [c + R*(cos(a0+(a1-a0)*k/n)*u + sin(a0+(a1-a0)*k/n)*v) for k in range(n+1)]
    if mid is None:
        radii = [r0+(r1-r0)*k/n for k in range(n+1)]
    else:
        radii = [r0+(mid-r0)*sin(pi*k/n) for k in range(n+1)]
    chain(pts, radii, cols, sides)
    return pts


def helix(z0, z1, R, turns, r, cols, n, phase=0, r1=None, R1=None, sides=3, x=0, y=0):
    r1 = r if r1 is None else r1
    R1 = R if R1 is None else R1
    pts, radii = [], []
    for k in range(n+1):
        t = k/n
        a = phase + tau*turns*t
        rr = R + (R1-R)*t
        pts.append(Vector((x+rr*cos(a), Y+y+rr*sin(a), z0+(z1-z0)*t)))
        radii.append(r + (r1-r)*t)
    chain(pts, radii, cols, sides)
    return pts


def shard(base, tip, w, t, c1, c2, mid=.35, up=(0, 1, 0)):
    base, tip = Vector(base), Vector(tip)
    d = tip - base
    u = d.cross(Vector(up))
    if u.length < 1e-6:
        u = d.orthogonal()
    u.normalize()
    v = d.normalized().cross(u)
    m = base + d*mid
    ring = [m+u*w, m+v*t, m-u*w, m-v*t]
    for i in range(4):
        poly((ring[i-1], ring[i], tip), c2)
        poly((ring[i], ring[i-1], base), c1)


def toward(a, length, z0=0, x0=0, y0=0):
    # Point at `length` from (x0, z0) along angle a (degrees from vertical) in the XZ plane.
    return P(x0+length*sin(radians(a)), z0+length*cos(radians(a)), y0)


# ---------------------------------------------------------------- Common

def driftwood():
    g1, g2, g3, peb = 'a39a8c', '857b6e', 'c9c1b2', '6d7a80'
    chain([P(0, -69), P(1, -45), P(-.8, -20), P(.8, 5), P(-1, 35), P(1, 65), P(-.5, 92), P(0, 100)],
          [1.6, 1.9, 2.1, 2.2, 2.1, 2.0, 2.1, 2.6], [g1, g2], 6)
    orb(100, 3.2, [g2, g1, g2], 6, 3)
    chain([P(0, 100), P(-5, 108), P(-6, 116), P(-3, 122)], [2.0, 1.7, 1.2, .4], g1, 5)
    chain([P(0, 100), P(5, 106), P(7, 113), P(5, 119)], [1.8, 1.5, 1.0, .4], g2, 5)
    chain([P(0, 101, 1), P(1, 108, 3), P(0, 113, 4)], [1.4, 1, .4], g3, 5)
    orb(110, 3.6, [peb, '8b989c', peb], 6, 3)


def crook():
    oak_, dark_, wrap, stone_ = '8a6240', '6b4a30', '5a3a2a', '7d8a8e'
    stick(-69, 108, 1.9, 2.0, oak_, 6)
    stick(-73, -65, 1.5, 2.2, dark_, 6)
    stick(-12, 14, 2.5, 2.5, wrap, 6)
    bands((-10, -3, 4, 11), 1.2, 2.8, dark_, 6)
    arc(P(6, 108), 6, pi, -.5, 9, 2.0, 1.4, oak_, sides=6)
    rod(P(11.3, 105.5), P(11.3, 99), .35, .35, dark_, 4)
    orb(97, 2.2, [stone_, 'a0acb0', stone_], 6, 3, x=11.3)


def bone():
    b1, b2, b3 = 'ddd0b2', 'b9a685', '4c3d36'
    for z0, z1 in [(-69, -37), (-35, -3), (-1, 31), (33, 65), (67, 98)]:
        stick(z0, z1, 1.7, 1.7, b1, 6)
        orb(z0+1.5, 2.6, b2, 6, 2)
        orb(z1-1.5, 2.6, b2, 6, 2)
    stick(-10, 12, 2.3, 2.3, b3, 6)
    stick(97, 106, 2.6, 2.4, b1, 6)
    for s in (-1, 1):
        orb(108, 4.4, [b2, b1, b1, b2], 7, 4, x=3.3*s)
    orb(114.5, 2.8, [b1, b2], 6, 3)
    bands((100,), 2, 3.0, b3, 8)


def wayfarer():
    w1, w2, flint, cord = '6e5038', '574030', '8a8f96', 'b89a6a'
    stick(-69, 98, 1.8, 2.1, w1, 6)
    stick(-71, -67, 1.4, 1.9, w2, 6)
    for s in (-1, 1):
        chain([P(0, 97), P(4*s, 103), P(5*s, 110), P(4.5*s, 116)], [2.0, 1.7, 1.3, .5], w2, 6)
    shard(P(0, 99), P(0, 124), 3.6, 1.6, '6f747c', flint, mid=.4)
    for z in (102, 106):
        rod(P(-5, z), P(5, z+2), .55, .55, cord, 4)
        rod(P(5, z), P(-5, z+2), .55, .55, cord, 4)
    helix(-8, 10, 2.0, 5, .5, cord, 30)


def rootwood():
    r1, r2, moss_, stone_ = '4a3426', '3a2a20', '5f7a45', '8a7458'
    stick(-66, 104, 1.8, 2.2, r1, 6)
    for k in range(3):
        chain([Q(0.5, k, 3, -63), Q(3, k, 3, -70), Q(4.5, k, 3, -73)], [1.6, 1.0, .3], r2, 5)
    orb(109, 5.5, [stone_, 'a08a68', 'a08a68', stone_], 7, 4)
    for k in range(4):
        chain([Q(.5, k, 4, 90, .5), Q(5, k, 4, 98, .5), Q(6.5, k, 4, 108, .5),
               Q(5, k, 4, 116, .5), Q(1.8, k, 4, 121, .5)],
              [2.0, 1.7, 1.4, .9, .3], [r1, r2], 5)
        if k % 2 == 0:
            q = Q(6.4, k, 4, 0, .5)
            orb(101, 2.3, moss_, 6, 2, x=q.x, y=q.y-Y)
    orb(60, 2.6, moss_, 5, 2, x=1.2)


def iron_rod():
    i1, i2, i3 = iron, '5a6475', '7d8796'
    stick(-69, 100, 1.6, 1.6, i1, 4)
    stick(-72, -67, 1.0, 2.2, i2, 4)
    bands((-12, 10, 40, 70), 2.5, 2.3, i2, 4)
    bands((-6, -1, 4), 1.4, 2.0, i3, 4)
    loft([(90, 1.6, 1.6, 0, Y), (98, 4, 4, 0, Y)], [i2], 4)
    stick(98, 101, 6, 6, i2, 8)
    loft([(101, 3.8, 3.8, 0, Y), (106, 4.2, 4.2, 0, Y), (122, .3, .3, 0, Y)], [i3, i1], 4)
    for k in range(4):
        q = Q(5, k, 4, 0, .5)
        stick(101, 104, 1.0, .35, i3, 4, x=q.x, y=q.y-Y)


def antler():
    bw, bk, an, at = 'ddd5c3', '3a3438', 'c2a47c', 'e8dcc0'
    stick(-69, 100, 1.8, 2.1, bw, 6)
    bands((-55, -38, -20, 24, 47, 63, 82), 1.2, 2.0, bk, 6)
    stick(-8, 10, 2.3, 2.3, bk, 6)
    chain([P(0, 98), P(1, 106), P(2.5, 115), P(2, 124), P(0, 130)], [2.3, 2.0, 1.6, 1.1, .4], an, 6)
    chain([P(1, 104), P(-5, 110), P(-9, 115), P(-10, 121)], [1.4, 1.2, .9, .3], [an, an, at], 5)
    chain([P(2.2, 112), P(7, 116), P(10, 122)], [1.2, .9, .3], [an, at], 5)
    chain([P(2.3, 120), P(-3, 125), P(-5, 129)], [1, .7, .3], [an, at], 5)
    chain([P(1.5, 109), P(1, 113, 6), P(0, 118, 9)], [1.1, .8, .3], [an, at], 5)


def reeds():
    s1, s2, tw = 'c4ab68', 'a38b4c', '5e4a35'
    for k in range(3):
        helix(-69, 99, 1.1, 1.5, 1.0, [s1, s2, s1][k], 14, phase=k*tau/3, sides=4)
    bands((-62, -20, 8, 50, 95), 2.5, 2.4, tw, 6)
    spread = [4, 7, 9, 6, 8, 5, 9, 6, 7]
    for k in range(9):
        s = spread[k]
        chain([Q(1, k, 9, 97), Q(s*.45, k, 9, 108), Q(s, k, 9, 117+(k % 3)*3)],
              [.8, .6, .2], [s2, s1], 4)
    orb(110, 2.4, s1, 6, 2)
    stick(97, 112, 1.6, .8, s1, 6)


# ---------------------------------------------------------------- Rare

def hearthwood():
    dk, cu, cul, em, eml = '3f2a24', 'c27a45', 'e09a60', 'e8603a', 'ffc070'
    stick(-69, 96, 1.8, 2.1, dk, 6)
    helix(-8, 90, 2.1, 9, .45, cu, 54)
    bands((-69, -10, 89), 3, 2.6, cu)
    loft([(94, 2.4, 2.4, 0, Y), (100, 4.6, 4.6, 0, Y), (103, 5.4, 5.4, 0, Y), (104, 4.6, 4.6, 0, Y)],
         [cu, cul, cu], 8)
    for k in range(4):
        chain([Q(4.8, k, 4, 103, .5), Q(4.6, k, 4, 109, .5), Q(2.6, k, 4, 114, .5)], [.8, .6, .25], cu, 4)
    gem(111, 3.8, 8, 9, em, eml, 6)


def moonbirch():
    mb, mr, sv, svl, ice, icl = 'b8b4c4', '8e88a0', 'c8d0dc', 'eef2f8', '9fd8ff', 'dff4ff'
    stick(-69, 104, 1.8, 2.0, mb, 6)
    helix(-60, 95, 1.9, 6, .7, mr, 48)
    stick(-10, 10, 2.3, 2.3, mr, 8)
    stick(100, 104, 2.4, 2.0, sv, 8)
    stick(-71, -66, 1.5, 2.2, sv, 8)
    arc(P(0, 114), 9, radians(160), radians(380), 16, .4, .4, [sv, svl], sides=5, mid=2.0)
    stick(105, 109, .8, .6, sv, 5)
    gem(113, 3, 4.5, 5.5, ice, icl, 6)


def adder():
    wd, sn, sb, am, aml = '4a3a30', '4f7a4a', '9fbf6a', 'e8a030', 'ffd27a'
    stick(-69, 103, 1.8, 2.0, wd, 6)
    stick(-72, -66, 1.4, 2.0, sb, 6)
    helix(0, 98, 2.4, 5, .4, [sn, sn, sb], 40, r1=1.2, sides=4)
    end = helix(98, 110, 2.4, .75, 1.2, sn, 8, r1=1.3, R1=4.6, sides=4)[-1]
    chain([end, P(0, 115, -5.2), P(0, 119, -3.5)], [1.3, 1.4, 1.5], sn, 5)
    shard(P(0, 118.6, -3.8), P(0, 121, 2.8), 2.0, 1.4, sn, sb, mid=.3, up=(1, 0, 0))
    orb(103, 3, wd, 6, 3)
    orb(108.5, 4, [am, aml, aml, am], 7, 4)


def coral():
    bl, wrap, co, col, pe = 'd9cdb0', 'a89a80', 'd2564a', 'ee8a74', 'f4eee2'
    stick(-69, 100, 1.8, 2.0, bl, 6)
    stick(-10, 10, 2.3, 2.3, wrap, 6)
    bands((-8, -2, 4), 1, 2.6, bl, 6)
    chain([P(0, 98), P(.5, 106), P(-1, 114), P(0, 122)], [2.2, 1.8, 1.3, .5], [co, co, col], 5)
    for pts, radii in [([P(.3, 103), P(5, 107), P(7, 113), P(6.5, 118)], [1.3, 1.1, .8, .35]),
                       ([P(5, 107), P(9, 108), P(11, 112)], [1, .7, .35]),
                       ([P(-.5, 106), P(-5, 109), P(-8, 115), P(-7.5, 121)], [1.3, 1.1, .8, .35]),
                       ([P(-5, 109), P(-9, 107), P(-11, 110)], [1, .7, .35]),
                       ([P(0, 108), P(0, 113, -5), P(1, 118, -7)], [1.1, .8, .35]),
                       ([P(0, 110), P(-1, 115, 5), P(0, 120, 6)], [1.1, .8, .35])]:
        chain(pts, radii, cycle(co, len(pts)-2)+[col], 5)
    orb(113, 2.8, [pe, 'fffaf0', 'fffaf0', pe], 7, 4, x=3.2)


def thornbind():
    dk, vn, th, vi, vil = '3a2e2e', '3d5a3a', '7a8a5a', '9a5ad0', 'e0b8ff'
    stick(-69, 100, 1.8, 2.1, dk, 6)
    stick(98, 104, 1.6, 1.0, dk, 6)
    pts = helix(-50, 98, 2.2, 4, .55, vn, 40)
    for p in pts[3:-1:3]:
        out = Vector((p.x, p.y-Y, 0)).normalized()
        rod(p, p+out*2.0+Vector((0, 0, 1.2)), .5, .1, th, 3)
    for k in range(5):
        chain([Q(1.6, k, 5, 98), Q(5.5, k, 5, 104), Q(5, k, 5, 112), Q(2.5, k, 5, 120)],
              [1.2, 1.0, .7, .15], [vn, vn, th], 4)
        rod(Q(5.4, k, 5, 106), Q(7.5, k, 5, 108.5), .45, .1, th, 3)
    gem(111, 4, 9, 12, vi, vil, 6)


def windchime():
    hw, hd, br, tl, tll = 'a0703f', '6e4a2a', brass, '3fb3a8', '9ff0e0'
    stick(-69, 108, 1.8, 1.9, hw, 6)
    bands(range(-50, 90, 14), 1, 2.05, hd, 6)
    stick(-71, -66, 1.4, 2.2, br, 6)
    rod(P(-11, 100), P(11, 100), 1.1, 1.1, br, 6)
    orb(100, 2.6, br, 6, 2)
    for x, L in [(-10, 10), (-6, 7), (6, 7), (10, 10)]:
        rod(P(x, 100), P(x, 96), .2, .2, hd, 3)
        stick(96-L, 96.5, .7, .7, tl, 5, x=x)
    for s in (-1, 1):
        chain([P(0, 104), P(4*s, 108), P(3*s, 113)], [.7, .6, .3], br, 4)
    gem(114, 3.2, 6, 8, tl, tll, 6)


def frostpine():
    bw, sv, ic, icl, icd, gr = '4a5466', 'c8d2dc', 'a8e8f0', 'e8fdff', '6cc4dc', '687488'
    stick(-69, 100, 1.8, 2.0, bw, 6)
    bands((-67, -12, 10, 60), 2.5, 2.4, sv)
    for z in (-40, -25, 25, 40, 75, 85):
        bands((z, z+2.2, z+4.4), .9, 2.15, gr, 6)
    loft([(96, 2.4, 2.4, 0, Y), (100, 4.2, 4.2, 0, Y), (101, 3.5, 3.5, 0, Y)], [sv, sv], 8)
    shard(P(0, 100), P(0, 125), 3.0, 2.6, icd, icl)
    shard(P(1, 100), P(9, 117), 2.0, 1.8, icd, ic)
    shard(P(-1, 100), P(-8, 114), 2.0, 1.8, icd, ic)
    shard(P(0, 100, 1), P(2, 113, 8), 1.6, 1.6, icd, ic)
    shard(P(0, 100, -1), P(-3, 112, -7), 1.6, 1.6, icd, ic)


def sunwheel():
    rw, rc, br, go, gol = '7a3e2e', '5a2c22', brass, 'ffd040', 'fff0a0'
    stick(-69, 101, 1.8, 2.0, rw, 6)
    for z in range(-56, 92, 10):
        rod(P(0, z), P(0, z+4), 2.05, 2.05, rc, 3)
    stick(-10, 10, 2.3, 2.3, rc, 6)
    bands((-70, -12, 10, 96), 2, 2.5, br)
    arc(P(0, 111), 9, 0, tau, 16, 1.0, 1.0, br, sides=4)
    for k in range(8):
        a = k*tau/8
        rod(P(0, 111), P(9*cos(a), 111+9*sin(a)), .6, .6, br, 4)
        b = a + tau/16
        shard(P(9.4*cos(b), 111+9.4*sin(b)), P(13*cos(b), 111+13*sin(b)), 1.2, .6, br, go)
    orb(111, 2.8, [go, gol, gol, go], 7, 4, d=2.2)


# ---------------------------------------------------------------- Epic

def caged_star():
    eb, sv, svl, vi, vil = '2a2430', 'c8d0dc', 'eef2f8', '8a4ad8', 'd8b0ff'
    stick(-69, 103, 1.9, 2.1, eb, 6)
    bands((-67, -12, 10, 45, 80), 2.5, 2.5, sv)
    for z in (46.2, 81.2):
        gem(z, 1.3, 1.3, 1.3, vi, vil, 4, y=-2.4)
    loft([(95, 2.4, 2.4, 0, Y), (100, 3.6, 3.6, 0, Y), (103, 2.2, 2.2, 0, Y)], [sv, gilt], 8)
    for th in (0, 60, 120):
        t = radians(th)
        arc(P(0, 112), 8, -pi/2, 1.5*pi, 16, .7, .7, [sv, svl], u=(cos(t), sin(t), 0), sides=4)
    arc(P(0, 112), 8, 0, tau, 16, .8, .8, gilt, v=(0, 1, 0), sides=4)
    stick(103, 106.5, .9, .7, sv, 5)
    gem(112, 4.2, 6, 6, vi, vil, 8)
    stick(119.5, 124, 1.2, .5, gilt, 5)
    gem(126, 1.6, 2, 3, vi, vil, 4)


def tidecaller():
    tw, sea, aq = '1f4a56', '2a8ab8', '3fc8a0'
    stick(-69, 98, 1.9, 2.1, tw, 6)
    bands((-67, -12, 10, 92), 2.5, 2.5, gilt)
    helix(12, 92, 2.1, 4, .4, gilt, 32)
    helix(12, 92, 2.1, 4, .4, aq, 32, phase=pi)
    loft([(94, 2.4, 2.4, 0, Y), (98, 4.2, 4.2, 0, Y), (100, 3.6, 3.6, 0, Y)], [gilt, brass], 8)
    for s in (-1, 1):
        chain([P(2*s, 99), P(7*s, 103), P(9.5*s, 111), P(8.5*s, 120), P(6*s, 126)],
              [1.4, 1.3, 1.1, .7, .2], gilt, 5)
        shard(P(8.8*s, 107), P(13*s, 112), 1.0, .5, gilt, gilt)
        rod(P(4.5*s, 112), P(8.8*s, 112), .5, .5, gilt, 4)
        gem(102, 1.4, 1.4, 1.4, aq, 'a0ffe0', 5, x=5*s, y=-1)
    stick(99, 107.5, 1.6, 1.4, gilt, 6)
    orb(112, 5, [sea, '56b8e0', '8ae0ff', '56b8e0'], 8, 4)
    stick(116.5, 128, 1.2, .2, gilt, 5)


def crimson_halo():
    cr, crd, sv, ru, rul = '5a2030', '3a1420', 'c8d0dc', 'c8283c', 'ff7080'
    joints = [-69, -40, -12, 10, 38, 66, 96]
    for k in range(len(joints)-1):
        stick(joints[k], joints[k+1], 1.9, 2.1, cr if k % 2 else crd, 6)
    stick(96, 101, 2.0, 2.0, cr, 6)
    for z in joints:
        stick(z-1.2, z+1.2, 2.6, 2.6, gilt, 8)
        stick(z+1.2, z+2.4, 2.6, 2.1, brass, 8)
    loft([(96, 2.4, 2.4, 0, Y), (100, 3.4, 3.4, 0, Y), (102, 2, 2, 0, Y)], [gilt, brass], 8)
    arc(P(0, 112), 10, 0, tau, 20, 1.3, 1.3, gilt, sides=5)
    arc(P(0, 112), 7, 0, tau, 16, .6, .6, sv, u=(0, 1, 0), sides=4)
    orb(112, 4, [ru, rul, ru, 'a01828'], 8, 4)
    for k in range(4):
        a = k*tau/4
        rod(P(4*cos(a), 112+4*sin(a)), P(9*cos(a), 112+9*sin(a)), .5, .5, sv, 4)
    gem(123.5, 1.8, 2, 3, ru, rul, 5)
    for s in (-1, 1):
        gem(112, 1.6, 1.8, 1.8, ru, rul, 5, x=11*s)


def obsidian_spire():
    ob, obl, sv, ma, mal = '1c1a1e', '38343c', 'c8d0dc', 'ff5a1a', 'ffc060'
    zs = [-69, -45, -20, 0, 22, 48, 74, 100]
    for k in range(len(zs)-1):
        loft([(zs[k], 1.9, 1.9, 0, Y), ((zs[k]+zs[k+1])/2, 2.3, 2.3, 0, Y), (zs[k+1], 1.9, 1.9, 0, Y)],
             [ob, obl], 6)
        if k:
            stick(zs[k]-.6, zs[k]+.6, 2.1, 2.1, ma, 6)
    bands((-70, -12, 10), 2.5, 2.6, sv)
    loft([(94, 2.5, 2.5, 0, Y), (99, 4, 4, 0, Y), (101, 3, 3, 0, Y)], [sv, obl], 8)
    for k in range(6):
        shard(Q(2.5, k, 6, 100), Q(9, k, 6, 113), 1.6, 1.2, ob, obl, up=Q(1, k, 6, 0)-P())
    for k in range(4):
        shard(Q(2, k, 4, 106, .5), Q(6, k, 4, 122, .5), 1.3, 1.0, obl, ma, up=Q(1, k, 4, 0, .5)-P())
    shard(P(0, 99), P(0, 133), 3.2, 3.2, ob, obl, mid=.3)
    gem(110, 2.5, 4, 4, ma, mal, 6, y=-2.6)
    gem(118, 1.4, 2, 2, ma, mal, 5, y=-2.0)


def lantern():
    dk, st, stl, gr, grl = '3a3036', steel, lightsteel, '4ad070', 'c8ff80'
    stick(-69, 99, 1.9, 2.0, dk, 6)
    bands((-67, -12, 10), 2.5, 2.5, st)
    bands((30, 60, 90), 1.5, 2.4, stl)
    loft([(96, 2.2, 2.2, 0, Y), (99, 5, 5, 0, Y), (101, 6.2, 6.2, 0, Y), (102.5, 6.2, 6.2, 0, Y),
          (103, 5, 5, 0, Y)], [st, stl, st, st], 6)
    for k in range(6):
        rod(Q(5.5, k, 6, 102.5), Q(5.5, k, 6, 118), .6, .6, stl, 4)
    loft([(117.5, 6.8, 6.8, 0, Y), (119, 6.8, 6.8, 0, Y), (126, .8, .8, 0, Y), (127, .5, .5, 0, Y)],
         [st, '2e3440', st], 6)
    stick(126, 129.5, .8, .8, stl, 5)
    arc(P(0, 131.5), 2.5, -pi/2, 1.5*pi, 8, .5, .5, stl, sides=4)
    loft([(103, .3, .3, 0, Y), (106, 2.8, 2.8, 0, Y), (110, 3.2, 3.2, 0, Y), (114, 1.6, 1.6, 0, Y),
          (119, .2, .2, 0, Y)], [gr, grl, grl, 'f0ffd0'], 6)
    for k in (0, 2, 4):
        q = Q(6.8, k, 6, 0)
        gem(118.3, 1.2, 1.2, 1.2, gr, grl, 4, x=q.x, y=q.y-Y)


def stormfork():
    sl, sv, wh, bl, bll = '3a4458', 'c8d0dc', 'eef4ff', '4a90ff', 'd0e8ff'
    stick(-69, 98, 1.9, 2.1, sl, 6)
    zig = [P((1.3 if k % 2 else -1.3), z, -1.6) for k, z in enumerate(range(14, 94, 6))]
    chain(zig, [.5]*len(zig), [wh, sv], 4)
    bands((-70, -12, 10), 2.5, 2.5, sv)
    loft([(94, 2.4, 2.4, 0, Y), (98, 3.8, 3.8, 0, Y), (100, 3, 3, 0, Y)], [gilt, brass], 8)
    for s in (-1, 1):
        chain([P(1.5*s, 99), P(5*s, 104), P(3.5*s, 108), P(9*s, 115), P(7*s, 118), P(12*s, 127)],
              [1.3, 1.2, 1.1, 1.0, .8, .2], [sv, wh], 4)
        chain([P(0, 99, 1.5*s), P(0, 105, 4*s), P(0, 108, 3*s), P(0, 115, 7*s)],
              [1.0, .9, .8, .2], [sv, wh], 4)
        gem(104, 1.6, 2, 2, bl, bll, 5, x=5*s)
        gem(115, 1.4, 1.8, 1.8, bl, bll, 5, x=9*s)
    gem(112, 3.6, 10, 12, bl, bll, 6)


def sandglass():
    wn, sv, gls, snd, sp, spl = '4a3428', 'c8d0dc', 'f6e6c0', 'e0a040', '3a6ad0', 'a8d8ff'
    stick(-69, 99, 1.9, 2.1, wn, 6)
    bands((-70, -12, 10, 40, 70), 2.5, 2.5, gilt)
    helix(13, 92, 2.1, 3, .55, '6a4a36', 24)
    loft([(95, 2.4, 2.4, 0, Y), (99, 3.5, 3.5, 0, Y), (100, 6.5, 6.5, 0, Y), (101.5, 6.5, 6.5, 0, Y)],
         [gilt, brass, gilt], 8)
    loft([(121.5, 6.5, 6.5, 0, Y), (123, 6.5, 6.5, 0, Y), (125, 3, 3, 0, Y), (127, 1.2, 1.2, 0, Y)],
         [gilt, brass, gilt], 8)
    for k in range(3):
        rod(Q(5.6, k, 3, 101.5), Q(5.6, k, 3, 121.5), .7, .7, sv, 5)
        q = Q(5.6, k, 3, 0)
        orb(111.5, 1.2, gilt, 5, 2, x=q.x, y=q.y-Y)
    loft([(101.5, 4.6, 4.6, 0, Y), (106, 4.2, 4.2, 0, Y), (110.5, 1.2, 1.2, 0, Y), (111.5, .8, .8, 0, Y),
          (112.5, 1.2, 1.2, 0, Y), (117, 4.2, 4.2, 0, Y), (121.5, 4.6, 4.6, 0, Y)],
         [snd, snd, snd, gls, gls, gls], 8)
    gem(130, 2, 2.5, 4, sp, spl, 5)
    for s in (-1, 1):
        gem(100.8, 1.1, 1.1, 1.1, sp, spl, 4, x=6.8*s)
        gem(122.3, 1.1, 1.1, 1.1, sp, spl, 4, x=6.8*s)


def seers_eye():
    ind, ir, irl, pup, wh, ru, rul = '2c2a4a', '2f8ad8', '8ad0ff', '141024', 'f4ecd8', 'c8283c', 'ff7080'
    stick(-69, 106, 1.9, 2.1, ind, 6)
    bands((-70, -12, 10, 50, 98), 2.5, 2.5, gilt)
    for z in range(20, 96, 9):
        gem(z, 1.1, 1.6, 1.6, gilt, gilt, 4, y=-1.9)
    gem(80, 1.5, 1.5, 1.5, ru, rul, 4, y=-2.3)
    up = arc(P(0, 106.67), 11.33, radians(28), radians(152), 12, .5, .5, gilt, sides=5, mid=1.2)
    lo = arc(P(0, 117.33), 11.33, radians(208), radians(332), 12, .5, .5, gilt, sides=5, mid=1.2)
    patch(up + lo[1:-1], wh)
    orb(112, 5.2, [ir, irl, irl, ir], 10, 4, d=1.6)
    orb(112, 2.2, pup, 8, 2, d=.6, y=-1.4)
    stick(118, 129, 1.4, .2, gilt, 5)
    for a in (55, 75, 105, 125):
        t = radians(a)
        rod(P(11.6*cos(t), 106.67+11.6*sin(t)), P(15*cos(t), 106.67+15*sin(t)), .6, .15, gilt, 4)
    for s in (-1, 1):
        gem(112, 1.8, 2.5, 2.5, ru, rul, 5, x=10.8*s)


# ---------------------------------------------------------------- Legendary

def brazier():
    ir, em, yl, wh, rd = '2e2a30', 'ff6a20', 'ffc83a', 'fff4c0', 'd83a20'
    stick(-69, 96, 2.0, 2.2, ir, 6)
    helix(-60, 92, 2.2, 8, .5, gilt, 56)
    bands((-71, -12, 10), 2.5, 2.7, gilt)
    for z in (30, 60):
        gem(z, 1.3, 1.3, 1.3, em, yl, 4, y=-2.4)
    loft([(95, 2.3, 2.3, 0, Y), (98, 4.5, 4.5, 0, Y), (101, 7.5, 7.5, 0, Y), (104, 8.8, 8.8, 0, Y),
          (105.5, 8.8, 8.8, 0, Y), (106, 8, 8, 0, Y)], [gilt, 'c88a30', gilt, gilt, '8a3a20'], 8)
    for k in range(4):
        chain([Q(2.2, k, 4, 88, .5), Q(6, k, 4, 92, .5), Q(8.5, k, 4, 99, .5),
               Q(9.6, k, 4, 106, .5), Q(8, k, 4, 110, .5)], [1, 1, .9, .7, .2], gilt, 4)
    shard(P(0, 104), P(0, 129), 4.5, 4.5, em, yl, mid=.3)
    shard(P(-3, 104), P(-7, 122), 2.6, 2.4, rd, em)
    shard(P(3, 104), P(7.5, 121), 2.6, 2.4, rd, em)
    shard(P(0, 104, 3), P(1, 120, 6), 2.4, 2.2, rd, em)
    shard(P(0, 104, -3), P(-1, 119, -6), 2.4, 2.2, rd, em)
    shard(P(0, 104, -2.5), P(.5, 121, -3.5), 2.4, 1.6, yl, wh)


def orrery():
    nv, cy, cyl, em, jd = night, '00c8f0', '70f0ff', 'ff6a1a', '2ec070'
    stick(-69, 103, 1.9, 2.1, nv, 6)
    bands((-70, -12, 10, 40, 70), 2.5, 2.5, gilt)
    bands((25, 55, 85), 1.5, 2.3, ivory)
    loft([(96, 2.4, 2.4, 0, Y), (100, 3.6, 3.6, 0, Y), (103, 2, 2, 0, Y)], [gilt, brass], 8)
    stick(102, 108.5, 1.0, .8, gilt, 5)
    C = P(0, 112)
    orb(112, 4.2, [cy, cyl, cyl, cy], 10, 4)
    t = radians(20)
    u1 = Vector((cos(t), 0, sin(t)))
    p1 = arc(C, 9.5, 0, tau, 18, .7, .7, gilt, u=u1, v=(0, 1, 0), sides=4)
    for s in (-1, 1):
        rod(C+u1*4*s, C+u1*9.5*s, .4, .4, gilt, 4)
    t = radians(35)
    v2 = Vector((cos(t), sin(t), 0))
    arc(C, 7.5, 0, tau, 16, .6, .6, ivory, u=(0, 0, 1), v=v2, sides=4)
    rod(C+Vector((0, 0, 4)), C+Vector((0, 0, 8)), .4, .4, gilt, 4)
    orb(p1[6].z, 1.5, [em, 'ffc070', em], 6, 3, x=p1[6].x, y=p1[6].y-Y)
    p2 = C + 7.5*(cos(radians(-40))*Vector((0, 0, 1)) + sin(radians(-40))*v2)
    orb(p2.z, 1.3, [jd, 'b0ffd0', jd], 6, 3, x=p2.x, y=p2.y-Y)
    stick(119, 126, .8, .3, gilt, 5)
    gem(128, 1.5, 1.8, 2.5, cy, cyl, 4)


def eclipse():
    iv, sv, svl, bk, cy, cyl = 'ece4d0', 'c8d0dc', 'f4f8ff', '1a1426', '00d0f0', '80f4ff'
    stick(-69, 99, 1.9, 2.1, iv, 6)
    bands((-70, -12, 10), 2.5, 2.5, gilt)
    bands((25, 45, 65, 85), 1.2, 2.3, bk)
    for z in (35, 75):
        gem(z, 1.2, 1.2, 1.2, cy, cyl, 4, y=-2.3)
    stick(96, 100, 2.6, 2.0, gilt, 8)
    for s in (-1, 1):
        rod(P(0, 99), P(2.6*s, 103.6), 1.2, .6, gilt, 5)
    arc(P(0, 113), 10, radians(98), radians(255), 14, .35, .35, [sv, svl], sides=5, mid=2.6)
    arc(P(0, 113), 10, radians(-75), radians(82), 14, .35, .35, [sv, svl], sides=5, mid=2.6)
    stick(99, 108, 1.0, .8, sv, 5)
    stick(118, 125, .55, .4, sv, 5)
    orb(113, 5.4, bk, 10, 4, d=1.8)
    arc(P(0, 113), 5.8, 0, tau, 18, .6, .6, cy, sides=4)
    for k in range(8):
        a = k*tau/8 + tau/16
        shard(P(6.2*cos(a), 113+6.2*sin(a)), P(8.2*cos(a), 113+8.2*sin(a)), .6, .3, cy, cyl)
    S = P(0, 126.2)
    for d, L in [((0, 0, 1), 4.5), ((0, 0, -1), 3.4), ((1, 0, 0), 3), ((-1, 0, 0), 3)]:
        shard(S, S+Vector(d)*L, 1.0, .7, cyl, 'ffffff', mid=.2)


def phoenix():
    lq, rd, ora, yl, wh = '8a2a2a', 'd83a20', 'ff7a2a', 'ffc83a', 'fff4c0'
    stick(-69, 98, 1.9, 2.1, lq, 6)
    bands((-70, -12, 10, 30, 60, 86), 2.5, 2.5, gilt)
    for z in (33, 63, 89):
        for s in (-1, 1):
            shard(P(1.8*s, z), P(5.5*s, z+7), 1.0, .4, rd, ora, mid=.4)
    loft([(92, 2.3, 2.3, 0, Y), (96, 3.4, 3.4, 0, Y), (100, 5, 5, 0, Y), (101, 4.4, 4.4, 0, Y)],
         [gilt, brass, gilt], 8)
    base = P(0, 100)
    for a, L in zip((-62, -40, -20, 0, 20, 40, 62), (14, 19, 22, 26, 22, 19, 14)):
        tip = toward(a, L, 100)
        shard(base, tip, 2.6, .8, rd, ora, mid=.55)
        f = Vector((0, -.9, 0))
        shard(base+f, base+(tip-base)*.75+f, 1.5, .5, ora, yl, mid=.5)
    for a, L in ((-50, 15), (-28, 19), (28, 19), (50, 15)):
        tip = toward(a, L, 100, y0=4.5)
        shard(base, tip, 2.0, .7, lq, rd, mid=.55)
    orb(106, 3, ['ffa010', 'ffd040', 'ffa010'], 8, 3, y=-1.5)


def worldtree():
    b1, b2, b3, lf, lfl, sd = '5a3a26', '6e4a2e', '7e5a36', '28b060', '9cff50', 'd8ff40'
    for k in range(3):
        helix(-66, 94, 1.3, 2.5, 1.1, [b1, b2, b3][k], 14, phase=k*tau/3, sides=4)
    for k in range(3):
        chain([Q(1, k, 3, -64), Q(3.5, k, 3, -70), Q(5, k, 3, -73)], [1.4, .9, .3], b1, 4)
    bands((-12, 10, 92), 3, 2.8, gilt)
    stick(92, 126, 1.6, .4, b2, 6)
    for k in range(5):
        h = 110 + (k % 2)*5
        pts = [P(0, 94), Q(3.5, k, 5, 102), Q(8, k, 5, h), Q(10, k, 5, h+8)]
        chain(pts, [1.6, 1.3, .9, .3], [b1, b2, b3], 5)
        out = (pts[3]-pts[2]).normalized()
        shard(pts[3], pts[3]+out*2+Vector((0, 0, 5)), 2.2, .6, lf, lfl, up=Q(1, k, 5, 0)-P())
        side = Q(1, k+.25, 5, 0)-P()
        shard(pts[2], pts[2]+side*4.5+Vector((0, 0, 2.5)), 1.9, .5, lf, lfl, up=(0, 0, 1))
        shard(pts[2], pts[2]-side*4+Vector((0, 0, 3)), 1.8, .5, lf, lfl, up=(0, 0, 1))
    shard(P(0, 124), P(0, 131), 1.5, .5, lf, lfl)
    orb(111, 3.4, [sd, 'f4ffa0', sd], 8, 3)


def starfall():
    nv, sv, ic, icl, wh, bl = night, 'c8d0dc', '30d8ff', 'a0f4ff', 'ffffff', '2a5ad8'
    stick(-69, 100, 1.9, 2.1, nv, 6)
    helix(-8, 88, 2.1, 6, .45, sv, 40)
    bands((-70, -12, 92), 2.5, 2.5, gilt)
    C = P(0, 113)
    for k in range(8):
        a = k*tau/8 + tau/4
        L = 13 if k % 2 == 0 else 9
        tip = C + Vector((L*cos(a), 0, L*sin(a)))
        shard(C, tip, 2.6 if k % 2 == 0 else 1.8, 1.6, wh, ic if k % 2 == 0 else icl, mid=.22)
    orb(113, 2.8, [wh, icl], 8, 2, d=2.6)
    arc(C, 8, 0, tau, 16, .6, .6, gilt, sides=4)
    tail = [ic, ic, '18a8f0', '1880e8', bl, bl, '24307a', nv]

    def comet(a, control, end, r):
        b = [a, control, end]
        pts = [(1-t)**2*b[0] + 2*t*(1-t)*b[1] + t*t*b[2] for t in (k/8 for k in range(9))]
        chain(pts, [r*(1-.7*k/8) for k in range(9)], tail, 5)

    for a in (220, 320):
        q = C + 8*Vector((cos(radians(a)), 0, sin(radians(a))))
        s = 1 if q.x > 0 else -1
        comet(q, P(13*s, 100, 1), P(2*s, 88), 1.1)
    comet(C+Vector((0, 1.4, -4)), P(0, 98, 10), P(0, 88, 2), .9)


def voidshard():
    vd, vdl, ma, mal, li = '231a30', '3a2a50', 'ff40d0', 'ffb0f0', 'b8a8d8'
    stick(-69, 100, 1.9, 1.9, vd, 4)
    for k in range(4):
        q = Q(1.9, k, 4, 0)
        rod(q+Vector((0, 0, 15)), q+Vector((0, 0, 95)), .35, .35, ma, 3)
    bands((-70, -12, 10), 2.5, 2.6, li, 4)
    bands((96,), 2.5, 2.6, gilt, 8)
    stick(98, 109.5, 1.2, .8, vdl, 5)
    for k in range(3):
        chain([Q(2, k, 3, 98), Q(4.6, k, 3, 104), Q(3.4, k, 3, 109.5)], [1, .8, .25], vdl, 4)
    orb(112, 3.2, [ma, mal, mal, ma], 8, 4)
    for k in range(6):
        z = 106 if k % 2 else 117
        base = Q(5.6, k, 6, z, .5)
        tip = Q(13, k, 6, z + (-3 if k % 2 else 3), .5)
        shard(base, tip, 1.6, 1.0, vd, vdl, mid=.4, up=(0, 0, 1))
        rod(Q(2.8, k, 6, 112, .5), base, .25, .25, ma, 3)
    t = radians(15)
    v = Vector((0, cos(t), sin(t)))
    pts = arc(P(0, 112), 8.5, 0, tau, 16, .4, .4, ma, v=v, sides=3)
    for p in pts[0:16:4]:
        rod(P(0, 112) + (p-P(0, 112)).normalized()*3, p, .2, .2, mal, 3)
    shard(P(0, 114.5), P(0, 132), 1.6, 1.6, vd, ma)


def sovereign():
    iv, bl, gd, wh, sun, em = ivory, '2c4a9a', 'd89a30', 'fff0b0', 'ffc020', 'ff6a1a'
    stick(-69, 98, 1.9, 2.1, iv, 6)
    helix(-5, 90, 2.1, 6, .55, bl, 40)
    bands((-70, -12, 90), 2.5, 2.6, gilt)
    stick(-10, -5, 2.3, 2.3, bl, 8)
    loft([(94, 2.4, 2.4, 0, Y), (98, 3.8, 3.8, 0, Y), (100, 5.2, 5.2, 0, Y), (101.5, 6.5, 6.5, 0, Y),
          (103, 6.5, 6.5, 0, Y), (103.5, 5.8, 5.8, 0, Y)], [gilt, gd, gilt, bl, gd], 8)
    for k in range(8):
        long = k % 2 == 0
        base = Q(6, k, 8, 102.5)
        tip = Q(9.5 if long else 8, k, 8, 122 if long else 114)
        shard(base, tip, 1.6, .8, gilt, gilt if long else gd, up=Q(1, k, 8, 0)-P())
        if not long:
            gem(tip.z, 1.1, 1.1, 1.4, em, 'ffc070', 4, x=tip.x, y=tip.y-Y)
    arc(P(0, 122), 9.5, 0, tau, 16, .5, .5, wh, v=(0, 1, 0), sides=4)
    stick(100, 108, 2, 1.5, gd, 6)
    orb(112, 5, [sun, 'ffe070', 'ffe070', sun], 10, 4)
    gem(119, 1.4, 2, 5, sun, wh, 4)


STAVES = [driftwood, crook, bone, wayfarer, rootwood, iron_rod, antler, reeds,
          hearthwood, moonbirch, adder, coral, thornbind, windchime, frostpine, sunwheel,
          caged_star, tidecaller, crimson_halo, obsidian_spire, lantern, stormfork, sandglass, seers_eye,
          brazier, orrery, eclipse, phoenix, worldtree, starfall, voidshard, sovereign]
assert len(STAVES) == 32
for index, build in enumerate(STAVES, 12):
    build()
    held = part('Weapon'+str(index), 89, 30, show=False)
    held.location.y -= 6
