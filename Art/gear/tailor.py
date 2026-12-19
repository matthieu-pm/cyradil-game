"""Fit the authored patterns to Cyradil's Meshy armature in each joint's local frame."""
from collections import Counter
from math import cos, sin, tau
import re

from mathutils import Vector


def tint(rgb, strength):
    return tuple(min(1., c * strength) for c in rgb[:3]) + (1.,)


def pigment(code):
    return tuple((v/255)**2.2 for v in bytes.fromhex(code)) + (1.,)


def saturate(t):
    return max(0., min(1., t))


def chamfer(x, y, z, w, d, cut=.34):
    return [(x+u*w, y+v*d, z) for u, v in
            ((cut-1,-1),(1-cut,-1),(1,cut-1),(1,1-cut),
             (1-cut,1),(cut-1,1),(-1,1-cut),(-1,cut-1))]


def palette(verts, faces, colors):
    areas = Counter()
    offset = 0
    for face in faces:
        a, b, c = (Vector(verts[k]) for k in face[:3])
        areas[tuple(colors[offset:offset+4])] += (b-a).cross(c-a).length
        offset += 4*len(face)
    base = areas.most_common(1)[0][0]
    visible = [key for key, size in areas.items() if size > areas[base] * .035]
    return base, min(visible, key=sum), max(visible, key=sum)


class Piece:
    def __init__(self, verts, faces, colors, index):
        self.verts, self.faces, self.colors = verts, faces, colors
        self.base, dark, light = palette(verts, faces, colors)
        self.shadow = tint(dark, .57)
        self.edge = tint(light, 1.14)
        self.metal = pigment('edb15b' if index < 19 else 'ffcd72')
        if light[2] > light[0] * 1.12:
            self.metal = pigment('c2e1f4')
        self.index = index

    def poly(self, pts, color):
        start = len(self.verts)
        self.verts.extend(pts)
        self.faces.append(tuple(range(start, start+len(pts))))
        self.colors.extend(color*len(pts))

    def bridge(self, a, b, color):
        for j in range(len(a)):
            self.poly((a[j-1], a[j], b[j], b[j-1]), tint(color, 1.07 if j%2 == 0 else .97))

    def shell(self, profiles, shades):
        rings = [chamfer(*p) for p in profiles]
        self.poly(rings[0][::-1], tint(shades[0], .64))
        for a,b,color in zip(rings[:-1], rings[1:], shades, strict=True):
            self.bridge(a,b,color)
        self.poly(rings[-1], tint(shades[-1], 1.13))

    def stud(self, x, y, z, w, h, color, sides=4, depth=1.4):
        # The setting and bevel share an edge so even small studs catch light in motion.
        outline = [(w*sin(i*tau/sides), h*cos(i*tau/sides)) for i in range(sides)]
        def profile(scale, dy):
            return [(x+u*scale, y+dy, z+v*scale) for u,v in outline]
        a, b, c = profile(.9, 1.45), profile(1, -.3), profile(.68, -depth)
        self.bridge(a, b, tint(color,.58))
        self.bridge(b, c, tint(color,1.22))
        self.poly(c[::-1], color)

    def remap(self, fn):
        self.verts[:] = [fn(*p) for p in self.verts]

    def foot(self):
        soft = self.index in (3,7,9,13,18,23,24,34)
        width = 8.3 if soft else 9.3
        def last(x,y,z):
            t = saturate((-z-1)/8)
            return (1.3+(x-5.4-2*t)*width/5.65, y*1.48, z+1.6*saturate((11+z)/6))
        self.remap(last)
        toe = min(y for x,y,z in self.verts if z < -7)
        heel = max(y for x,y,z in self.verts if z < -7)
        d = (heel-toe)*.5
        y = heel-d
        sole = tint(self.shadow,1.3)
        self.shell([(1.3,y,-11,width-.65,d-.55), (1.3,y,-10.25,width,d),
                    (1.3,y,-8.25,width,d), (1.3,y,-7.55,width-.36,d-.3)],
                   [self.shadow,sole,tint(self.base,1.38)])
        if not soft:
            self.shell([(1.3,toe+7,-7.8,width-.5,6.85), (1.3,toe+7,-5.1,width-.7,6.65),
                        (1.3,toe+7,-3.95,width-1.6,5.3)], [self.base,tint(self.base,1.17)])
        self.shell([(1.3,0,-3.4,6.3,6.7), (1.3,0,1.3,6.95,7.55),
                    (1.3,0,3.8,6.35,6.65)], [self.shadow,self.base])

    def boot(self):
        light = self.index in (3,4,7,13,18,23,24,32,34)
        armor = self.index in (2,6,14,19,22,26,29,30,33)
        def shaft(x,y,z):
            t = saturate((-z-17)/22)
            taper = 1.29 + .32*t if light else 1.36 + .37*t
            return (.5+.8*t + (x-(1+2*t-(z-48)*.027))*taper, y*taper, z)
        self.remap(shaft)
        self.shell([(.6,0,-6,7.7,8), (.6,0,-3,8.25,8.45),
                    (.5,0,1.2,8.4,8.7), (.5,0,2.1,7.6,8.25)],
                   [self.shadow,tint(self.base,.77),self.edge])
        if light:
            self.shell([(1.3,0,-41,6.7,7), (1.3,0,-39,7.25,7.5),
                        (1.3,0,-37,6.95,7.3)], [self.shadow,self.edge])
            return
        z = -32 if armor else -35
        self.shell([(1.3,0,z-2.8,7.25,7.8), (1.3,0,z-2,7.95,8.35),
                    (1.3,0,z+2,7.95,8.35), (1.3,0,z+2.6,7.35,7.8)],
                   [self.shadow,tint(self.base,.8),self.edge])
        self.stud(6,-8,z,2.5,2.65,self.metal,4 if armor else 8)
        self.stud(6,-9.2,z,1.28,1.3,self.shadow,depth=.68)
        if armor:
            self.stud(.65,-9,-5,5.1,6.5,self.base,6,2.1)
            self.stud(.65,-11,-5,2.3,3.6,self.metal)

    def thigh(self):
        self.remap(lambda x,y,z: (x*1.43,y*1.38,z))
        self.shell([(.35,0,-51,7.1,7.7), (.25,0,-44,8.35,8.5),
                    (0,0,-39,8.55,9), (0,0,-37,7.85,8.7)],
                   [self.base,tint(self.base,1.17),self.shadow])

    def glove(self):
        heavy = self.index in (2,5,10,14,17,19,20,23,26,27,29,31,33,34)
        def hand(x,y,z):
            t = saturate(-z/23)
            k = (1.36 if heavy else 1.26) - .16*t
            return (7*t+(x-7*t)*k, -7*t+(y+7*t)*k, z)
        self.remap(hand)
        r = 8.15 if heavy else 7.35
        self.shell([(1.25,-1,-5,r-.6,r), (1,-.8,-3.8,r,r+.5),
                    (.4,-.3,-.6,r+.12,r+.5), (0,0,.7,r-.7,r-.25)],
                   [self.shadow,self.base,self.edge])
        self.shell([(5,-5.6,-17,5.35,5.55), (4.8,-5.4,-15,6.05,6.3),
                    (4.5,-5.2,-13.6,5.9,6.15)], [self.shadow,self.edge])
        for j in range(4):
            x = 3.5 + j*2.35
            z = -27.65 + abs(j-1.3)*.65
            self.shell([(x,-9.3,z,1.02,2), (x,-9.7,z+1,1.14,2.45),
                        (x-.75,-9.3,-21,1.18,2.78)],
                       [self.shadow,tint(self.base,1.15 if heavy else .92)])
        if heavy:
            self.stud(2.4,-8.9,-7.6,4.2,5.2,self.base,6)
            self.stud(2.4,-10.2,-7.6,2,2.9,self.edge)

    def sleeve(self):
        armor = self.index in (2,12,19,20,21,26,27,29,30,33)
        puff = self.index in (3,5,8,11,14,18,22,28,31,32)
        def cut(x,y,z):
            t = saturate(-z/29)
            ease = 1.18 + .16*t + (.16*sin(t*3) if puff else 0)
            return (5*t+(x-5*t)*ease, (y+2*t)*ease-2*t, z)
        self.remap(cut)
        self.shell([(5,-2,-30.8,5.7,6.45), (4.7,-1.7,-28,6.55,7.35),
                    (4.35,-1.45,-25.5,6.45,7.4), (4.2,-1.35,-24.3,6.8,7.8)],
                   [self.shadow,self.base,self.edge])
        if armor:
            for i in range(2):
                z, r = -14+6*i, 9.2+1.3*i
                self.shell([(3,0,z,r-.6,r), (3,0,z+1.45,r,r+.5),
                            (2.6,0,z+3,r,r+.6), (2,0,z+8,r-2,r-1.6)],
                           [self.shadow,self.edge,self.base])
            self.stud(5,-11,-4.65,1.52,1.52,self.metal,6)
        elif not puff:
            self.shell([(3,0,-12.8,7.9,8.25), (3,0,-11,8.6,9.12),
                        (2.8,0,-9,8.55,9), (2.6,0,-8,8,8.35)],
                       [self.shadow,self.edge,self.base])

    def bodice(self):
        def cut(x,y,z):
            rib = saturate(1-abs(z-131)/22)
            return (x*(1.09+.08*rib), y*(1.09+.12*rib), z)
        self.remap(cut)

    def tunic(self):
        self.bodice()
        if self.index in (2,12,19,20,21,26,27,29,30,33):
            self.shell([(0,0,108,15.75,11.9), (0,0,110,16.75,13.2),
                        (0,0,112,16.75,13.4), (0,0,116,16.3,12.3)],
                       [self.shadow,self.edge,tint(self.base,.77)])
            for side in (-1,1):
                self.stud(side*9,-13.1,111,1.27,1.32,self.metal,6)
        self.shell([(0,0,138,11.8,10.9), (0,0,143,10.55,10.5),
                    (0,0,147.5,9.6,9.8), (0,0,149,9.88,10.1), (0,0,149.7,9,9.3)],
                   [self.shadow,self.base,tint(self.base,1.3),self.shadow])
        if self.index in (0,1,2,3,5,8,13,16,17,22,25,27,32,34):
            self.stud(0,-14,136,3.8,5.5,self.metal)
            self.stud(0,-15.35,136,2.52,3.84,self.base,depth=1.65)

    def binding(self, a, b, r, color):
        v = Vector(b)-Vector(a)
        u = v.orthogonal().normalized()*r
        w = v.normalized().cross(u)
        self.bridge([Vector(a)+p for p in (u,w,-u,-w)],
                    [Vector(b)+p for p in (u,w,-u,-w)],color)

    def lining(self, inward, hem):
        # Paired windings are the original cloth patterns. Give their visible cuts a folded edge.
        seen, edges = set(), Counter()
        for face in self.faces:
            points = tuple(tuple(self.verts[k]) for k in face)
            key = tuple(sorted(points))
            if key in seen:
                for j, a in enumerate(points):
                    edges[tuple(sorted((points[j-1],a)))] += 1
            seen.add(key)
        for (a,b), count in edges.items():
            if count != 1 or (Vector(a)-Vector(b)).length < 2:
                continue
            if max(a[2],b[2]) > hem or abs(a[2]-b[2]) > (Vector(a)-Vector(b)).length*.59:
                continue
            self.binding(a,b,.52,tint(self.base,1.24))
            a1, b1 = [(x,y+inward,z+.8) for x,y,z in (a,b)]
            self.poly((a,b,b1,a1),self.shadow)
            self.poly((a1,b1,b,a),self.shadow)

    def panel(self):
        def pleat(x,y,z):
            t = saturate(-z/35)
            ripple = (abs(abs(x)-12)-5)*t*.18
            return (x*(1.09+.035*t), (y-10)*1.13+10+ripple, z)
        self.remap(pleat)
        self.lining(1.42, min(z for x,y,z in self.verts)*.82)

    @staticmethod
    def drape(x,y,z):
        t = saturate((145-z)/32)
        flare = saturate((113-z)/70)
        fold = (abs(abs(x)-14)-6)*.28*flare
        return (x*(1.085+.06*flare), y*1.08+1.8*t+fold, z)

    def train(self):
        def pleat(x,y,z):
            a,b,c = self.drape(x,y+14,z+113)
            return (a,b-14,c-113)
        self.remap(pleat)
        self.lining(-1.85,min(z for x,y,z in self.verts)*.78)

    def cape(self):
        def mantle(x,y,z):
            a,b,c = self.drape(x,y,z)
            front = saturate((7-y)/14)
            drop = saturate((z-119)/30)*front
            return (a,b-2*front,c-drop*(3.25+5*saturate((z-146)/10)))
        self.remap(mantle)
        collar = [(y,z) for x,y,z in self.verts if abs(x)<7 and 130<z<145]
        if not collar:
            return
        y,z = min(collar)
        large = self.index in (1,2,11,15,16,21,23,26,29,30,33,35)
        r = 3.65 if large else 2.85
        self.stud(0,y+.42,z,r+1.1,r+1.1,self.shadow,6 if large else 4)
        self.stud(0,y-1,z,r,r,self.metal,6 if large else 4)
        self.stud(0,y-2.25,z,r*.67,r*.76,self.base,depth=1.6)

    def hood(self):
        hood = self.index in (0,2,11,14,23,32)
        def fit(x,y,z):
            crown = saturate((z-178)/17)
            cheek = saturate((175-z)/18)
            return (x*(1.035+.05*crown+.06*cheek), y*(1.05+.035*crown), z+2.25*crown-4*cheek)
        self.remap(fit)
        if hood:
            for s in (-1,1):
                seam = [(s*2,-23.4,185.6),(s*12,-21.4,181),(s*19,-15.8,172),
                        (s*21.35,-13.1,157),(s*18.85,-11.6,143)]
                if self.index in (0,2):
                    for a,b in zip(seam,seam[1:]):
                        self.binding(a,b,1.18,self.edge)
                else:
                    self.shell([(18*s,-9,143,3.1,3.9),(21*s,-9,148,3.85,5.05),
                                (21*s,-9,157,3.5,4.7),(19*s,-9,167,3.15,3.85)],
                               [self.shadow,self.edge,self.base])
            return
        soft = self.index in (4,5,6,8,9,10,12,13,15,17,19,27)
        z = {1:181,5:179,8:178,9:177,12:181,15:180,17:178,19:176,25:178,27:179}.get(self.index,175)
        w = 21.75 if soft else 22.45
        def rim(h,r):
            return [(w*r*sin(i*tau/12), -23.9*r*cos(i*tau/12), z+h+1.25*abs(sin(i*tau/12)))
                    for i in range(12)]
        self.bridge(rim(-1.8,.87),rim(-1,1),self.shadow)
        self.bridge(rim(-1,1),rim(1.25,1),self.base if soft else self.edge)
        self.bridge(rim(1.25,1),rim(2.2,.91),tint(self.base,1.22))
        if self.index < 20:
            self.stud(0,-23.9,z+.7,2.25,2.65,self.metal,6 if soft else 4)
        else:
            for side in (-1,1):
                self.stud(11.15*side,-20.4,z+1.15,1.6,1.9,self.metal)


def tailor(name, verts, faces, colors):
    match = re.fullmatch(r'(Hood|Cape|Train|Tunic|Panel|Sleeve|Glove|Boot|Foot|Belt|Thigh)([0-9]*)', name)
    if not match:
        return False
    part, digits = match.groups()
    if part in ('Panel','Tunic'):
        digits = digits[:-1]
    piece = Piece(verts, faces, colors, int(digits or 0))
    cut = 'bodice' if part == 'Belt' else part.lower()
    getattr(piece, cut)()
    assert len(colors) == 4*sum(map(len, faces)), name
    return True
