"""Shapes and movements shared by the creatures of the wide world. Build scripts beside this one import it.

Everything faces -Y. Turning about X by a positive angle leans forward, about Y towards +X, about Z towards +X.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from create import Beast, clips, crab, ease, folder, lump, ring, sides, strike, wave
from blocks import scene, box, mesh, pick, rand, verts, faces, colors, rgba
from export import save

corners = ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))
around = ((0, 0, -1), (0, 0, 1), (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0))
inks = {}


def ink(code):
    if code not in inks:
        inks[code] = rgba(code)
    return inks[code]


def tone(color, k):
    return ''.join(f'{max(0, min(255, round(int(color[i:i+2], 16)*k))):02x}' for i in (0, 2, 4))


def dye(color, spread=.09):
    """Three close neighbours of one colour."""
    return [color, tone(color, 1+spread), tone(color, 1-spread)]


def coat(back, flank, belly, low, high):
    """Colours by height: belly below low, back above high, with a ragged edge."""
    def paint(p):
        z = p[2]+random.uniform(-4, 4)
        return pick(belly if z < low else back if z > high else flank)
    return paint


class Clay:
    """A cloud of cubes. Later shapes repaint earlier ones, and only outer faces are kept."""
    def __init__(self, g=7):
        self.g, self.cells = g, {}

    def fill(self, low, high, inside, tints):
        g = self.g
        spans = [range(math.floor(a/g), math.ceil(b/g)) for a, b in zip(low, high)]
        for i in spans[0]:
            for j in spans[1]:
                for k in spans[2]:
                    p = ((i+.5)*g, (j+.5)*g, (k+.5)*g)
                    if inside(p):
                        self.cells[i, j, k] = tints(p) if callable(tints) else tints if isinstance(tints, str) else pick(tints)

    def ball(self, x, y, z, rx, tints, ry=None, rz=None):
        ry, rz = ry or rx, rz or rx
        self.fill((x-rx, y-ry, z-rz), (x+rx, y+ry, z+rz),
                  lambda p: ((p[0]-x)/rx)**2+((p[1]-y)/ry)**2+((p[2]-z)/rz)**2 <= 1, tints)
        return self

    def tube(self, a, b, ra, tints, rb=None):
        # Thinner than this and a slanted limb falls apart into loose cubes.
        ra, rb = max(ra, .8*self.g), max(ra if rb is None else rb, .8*self.g)
        a, b = Vector(a), Vector(b)
        r, line = max(ra, rb), b-a
        size = max(line.length_squared, 1e-6)

        def inside(p):
            p = Vector(p)
            t = min(1, max(0, (p-a).dot(line)/size))
            return (p-a-line*t).length <= ra+(rb-ra)*t
        self.fill([min(u, v)-r for u, v in zip(a, b)], [max(u, v)+r for u, v in zip(a, b)], inside, tints)
        return self

    def path(self, points, radii, tints):
        for i in range(len(points)-1):
            self.tube(points[i], points[i+1], radii[i], tints, radii[i+1])
        return self

    def slab(self, x, y, z, w, d, h, tints):
        self.fill((x-w/2, y-d/2, z-h/2), (x+w/2, y+d/2, z+h/2), lambda p: abs(p[0]-x) <= w/2 and abs(p[1]-y) <= d/2 and abs(p[2]-z) <= h/2, tints)
        return self

    def carve(self, x, y, z, rx, ry=None, rz=None):
        ry, rz = ry or rx, rz or rx
        g = self.g
        for c in list(self.cells):
            p = [(v+.5)*g for v in c]
            if ((p[0]-x)/rx)**2+((p[1]-y)/ry)**2+((p[2]-z)/rz)**2 <= 1:
                del self.cells[c]
        return self

    def put(self):
        g = self.g
        for (i, j, k), color in self.cells.items():
            paint = ink(color)
            for face, (a, b, c) in zip(corners, around):
                if (i+a, j+b, k+c) in self.cells:
                    continue
                n = len(verts)
                verts.extend(((i+(v & 1))*g, (j+(v >> 1 & 1))*g, (k+(v >> 2))*g) for v in face)
                faces.append((n, n+1, n+2, n+3))
                colors.extend(paint*4)
        self.cells = {}
        return self


class Maker(Beast):
    """A creature drawn at its natural size and built s times larger. Shapes and pivots share one scale."""
    def __init__(self, name, s=1., g=7):
        super().__init__(name)
        random.seed(name)
        self.s, self.clay = s, Clay(g*s)

    def ball(self, x, y, z, rx, tints, ry=None, rz=None):
        s = self.s
        self.clay.ball(x*s, y*s, z*s, rx*s, tints, (ry or rx)*s, (rz or rx)*s)

    def tube(self, a, b, ra, tints, rb=None):
        s = self.s
        self.clay.tube(Vector(a)*s, Vector(b)*s, ra*s, tints, (ra if rb is None else rb)*s)

    def path(self, points, radii, tints):
        for i in range(len(points)-1):
            self.tube(points[i], points[i+1], radii[i], tints, radii[i+1])

    def slab(self, x, y, z, w, d, h, tints):
        self.clay.slab(*(v*self.s for v in (x, y, z, w, d, h)), tints)

    def carve(self, x, y, z, rx, ry=None, rz=None):
        s = self.s
        self.clay.carve(x*s, y*s, z*s, rx*s, (ry or rx)*s, (rz or rx)*s)

    def coat(self, back, flank, belly, low, high):
        return coat(back, flank, belly, low*self.s, high*self.s)

    def box(self, x, y, z, w, d, h, color):
        box(*(v*self.s for v in (x, y, z, w, d, h)), color if isinstance(color, str) else pick(color))

    def eye(self, x, y, z, w=9, glow='ffd76a', rim='1d1719', h=None):
        s = self.s
        eye(x*s, y*s, z*s, w*s, glow, rim, h and h*s)

    def end(self, name, parent, x, y, z):
        """Close everything drawn since the last part into one that turns about this point."""
        self.clay.put()
        self.part(name, parent, (x*self.s, y*self.s, z*self.s))


def eye(x, y, z, w=9, glow='ffd76a', rim='1d1719', h=None):
    """An eye set on a face that looks towards -Y."""
    h = h or w
    box(x, y, z, w, 5, h, rim)
    box(x-math.copysign(w*.1, x) if x else x, y-2.4, z+h*.05, w*.55, 3, h*.6, glow)


def plank(a, b, wide, thick, tints, n=1):
    """A straight run of worn blocks between two points, square to the axes."""
    a, b = Vector(a), Vector(b)
    for i in range(n):
        p = a.lerp(b, (i+.5)/n)
        s = (b-a)/n
        box(p.x, p.y, p.z, max(abs(s.x)+1, wide if abs(s.x) < 1 else 0, thick), max(abs(s.y)+1, thick), max(abs(s.z)+1, thick), pick(tints))


def shock(t):
    return math.sin(math.pi*t)


def with_more(base, more):
    """Adds or replaces the poses of a few parts: more(clip, t, hit) returns them."""
    def animate(clip, t):
        p = base(clip, t)
        p.update(more(clip, t, strike(t) if clip == 'Attack' else 0))
        return p
    return animate


def beast(b, s=None, pairs=('fore', 'hind'), stride=32, bite=26, lunge=46, bound=9, side=88):
    """Anything that runs on paws or hooves and strikes with its head."""
    s = s or b.s

    def animate(clip, t):
        p = {}
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        run = clip == 'Run'
        last = len(pairs)-1
        for i, pair in enumerate(pairs):
            for name, k in zip('LR', sides):
                phase = (i*.5+(k > 0)*(.5 if last > 1 else .18)) % 1
                step = wave(t, 1, phase) if run else 0
                up = max(0, wave(t, 1, phase+.25)) if run else 0
                p[f'{pair}{name}'] = {'turn': (step*stride+(22*press-14*lift if i == last else -24*press+10*lift), 0, 0)}
                p[f'{pair}{name}Foot'] = {'turn': (up*stride*(1.2 if i == last else -1.1)+(-10*press if i == last else 0), 0, 0)}
        rise = abs(wave(t, 1))*bound if run else 1.4*wave(t, 1)
        p['body'] = {'at': (0, (18*lift-lunge*press)*s, (rise-6*lift+4*press)*s), 'turn': (5*wave(t, 1, .1) if run else -4*lift+5*press, 0, 0)}
        p['head'] = {'turn': (3*wave(t, 1, .2)-bite*lift+bite*.7*press, 0, 9*wave(t, .5) if clip == 'Idle' else 0)}
        if 'jaw' in b.parts:
            p['jaw'] = {'turn': (30*lift+(8 if run else 2+2*wave(t, 2)), 0, 0)}
        if 'tail' in b.parts:
            p['tail'] = {'turn': (8*wave(t, 1, .3) if run else 4*wave(t, 1), 0, (16 if clip == 'Idle' else 9)*wave(t, 2))}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 16*s*u, -5*s*u), 'turn': (-6*u, 7*u, 0)}
            p['head'] = {'turn': (-24*u, 0, 20*u)}
        if clip == 'Death':
            u = ease(t, .08, .6)
            z, wide = b.parts['body'][1].z, b.wide
            p['body'] = {'at': (z*.35*u, 0, -(z-wide)*u+7*s*math.sin(math.pi*ease(t, .6, .84))), 'turn': (0, side*u, 0)}
            p['head'] = {'turn': (12*u, 0, 12*u)}
            for i, pair in enumerate(pairs):
                for name in 'LR':
                    p[f'{pair}{name}'] = {'turn': ((14 if i else -18)*u, 0, 0)}
        return p
    b.wide = getattr(b, 'wide', 26*s)
    return animate


def bug(b, n=3, s=None, reach=26, lunge=40, over=True):
    """Many legs in alternating threes. Legs are leg{side}{i} with a shin on each."""
    s = s or b.s

    def animate(clip, t):
        p = {}
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        for name, k in zip('LR', sides):
            for i in range(n):
                phase = ((i+(k > 0))*.5) % 1
                beat = wave(t, 1, phase) if clip == 'Run' else .08*wave(t, 1, i*.27)
                up = max(0, wave(t, 1, phase+.25)) if clip == 'Run' else 0
                p[f'leg{name}{i}'] = {'turn': (0, -k*up*20, k*beat*reach)}
                p[f'shin{name}{i}'] = {'turn': (0, k*up*18, 0)}
        bob = 2*wave(t, 1) if clip == 'Idle' else 4*abs(wave(t, 2)) if clip == 'Run' else 0
        p['body'] = {'at': (0, (14*lift-lunge*press)*s, (bob+8*lift)*s), 'turn': (-12*lift+9*press, 3*wave(t, 1) if clip == 'Run' else 0, 0)}
        if 'head' in b.parts:
            p['head'] = {'turn': (-24*lift+20*press+3*wave(t, 1, .2), 0, 8*wave(t, 1) if clip == 'Idle' else 0)}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 16*s*u, -7*s*u), 'turn': (-12*u, 6*u, 0)}
        if clip == 'Death':
            z, u1, u2 = b.parts['body'][1].z, ease(t, .02, .55), ease(t, .4, .75)
            high = getattr(b, 'back', 40*s)
            p['body'] = {'at': (0, 10*s*u1, 46*s*math.sin(math.pi*u1)+(high-z)*u1), 'turn': (0, (176 if over else 24)*u1, 0)}
            for name, k in zip('LR', sides):
                for i in range(n):
                    p[f'leg{name}{i}'] = {'turn': (0, k*(30*u2+6*wave(t, 6, i*.2)*(u1-u2)), 0)}
                    p[f'shin{name}{i}'] = {'turn': (0, k*62*u2, 0)}
        return p
    return animate


def flyer(b, wings, s=None, flaps=(4, 2), sweep=34, high=6, dive=64, rest=16, tail=(), roll=150, stoop=26, droop=34):
    """Hovers, then swoops. wings lists (part, side, share of the sweep, phase); tail lists parts that trail in turn."""
    s = s or b.s

    def animate(clip, t):
        p = {}
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        run = clip == 'Run'
        turns = flaps[1] if run else flaps[0] if clip == 'Idle' else max(2, flaps[0]*.6)
        fall = ease(t, .05, .6) if clip == 'Death' else 0
        z = b.parts['body'][1].z
        p['body'] = {'at': (3*s*wave(t, 1, .2), (30*lift-dive*press)*s, (high*wave(t, 1)+26*lift-stoop*press)*s),
                     'turn': ((13 if run else 0)-22*lift+26*press, 4*wave(t, 1, .3), 0)}
        for name, k, share, phase in wings:
            beat = wave(t, turns, phase)
            p[name] = {'turn': (0, -k*(sweep*share*beat*(1-.7*press)+24*lift*share-10*press)*(1-fall)+k*droop*fall*share, k*(-16*press*share))}
        for i, name in enumerate(tail):
            p[name] = {'turn': ((10 if run else 4)*wave(t, 1, -.16*(i+1))+(9 if run else 0)-16*press, 0, 11*wave(t, 1, .1-.2*i))}
        if 'head' in b.parts:
            p['head'] = {'turn': (-10*lift+16*press+3*wave(t, 1), 0, 8*wave(t, 1, .4) if clip == 'Idle' else 0)}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 24*s*u, 8*s*u), 'turn': (-24*u, 10*u, 12*u)}
        if clip == 'Death':
            land = 5*s*math.sin(math.pi*ease(t, .6, .82))
            p['body'] = {'at': (0, 8*s*fall, -(z-rest*s)*fall**1.6+land), 'turn': (18*math.sin(math.pi*fall), roll*fall, 50*fall)}
        return p
    return animate


def serpent(b, chain, s=None, bend=17, rear=34, lunge=56, cycles=1., rest=None):
    """A chain of parts, head first, each hung from the one before."""
    s = s or b.s

    def animate(clip, t):
        p = {}
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        run = clip == 'Run'
        fall = ease(t, .1, .7) if clip == 'Death' else 0
        for i, name in enumerate(chain):
            # The head stays level while the body sweeps behind it.
            swing = (bend if run else bend*.5)*wave(t, cycles, -.17*i)*(.5 if i == 0 else 1)*(1-fall)
            p[name] = {'turn': (0, 0, swing+(14*math.sin(i*1.9)*fall))}
        p[chain[0]] = {'at': (0, (24*lift-lunge*press)*s, ((3 if run else 2)*wave(t, 1)+20*lift-4*press)*s),
                       'turn': (-rear*lift+14*press, 0, 5*wave(t, cycles)*(1-fall))}
        if len(chain) > 1:
            p[chain[1]] = {'turn': (rear*.7*lift-8*press, 0, bend*.6*wave(t, cycles, -.17)*(1-fall))}
        if 'jaw' in b.parts:
            p['jaw'] = {'turn': (36*lift+4+3*wave(t, 2), 0, 0)}
        if clip == 'Hit':
            u = shock(t)
            p[chain[0]] = {'at': (0, 18*s*u, 4*s*u), 'turn': (-20*u, 0, 16*u)}
        if clip == 'Death':
            z = b.parts[chain[0]][1].z
            p[chain[0]] = {'at': (0, 0, 14*s*math.sin(math.pi*fall)+((rest if rest is not None else z)-z)*fall), 'turn': (0, 168*fall, 0)}
        return p
    return animate


def ghost(b, s=None, hands=True, hem=(), drop=70, high=7, throw=40):
    """Floats upright. hem lists cloth parts that trail in turn."""
    s = s or b.s

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        run = clip == 'Run'
        lean = 16 if run else 0
        p = {'body': {'at': (3*s*wave(t, 1, .2), (12*lift-30*press)*s, high*s*(1+wave(t, 1))), 'turn': (lean-16*lift+22*press, 3*wave(t, 1), 0)}}
        if 'head' in b.parts:
            p['head'] = {'turn': (4*wave(t, 1, .2)-12*lift+10*press-lean*.6, 0, 10*wave(t, 1) if clip == 'Idle' else 0)}
        for i, name in enumerate(hem):
            p[name] = {'turn': (lean*.9+(8+3*i)*wave(t, 1, -.2*(i+1)), 5*wave(t, 2, .2*i), 0)}
        if hands:
            for name, k in zip('LR', sides):
                if f'arm{name}' in b.parts:
                    p[f'arm{name}'] = {'turn': (-12-118*lift-62*press+6*wave(t, 1, .2*k), k*(8+4*wave(t, 1)-10*press), 0)}
                if f'hand{name}' in b.parts and f'arm{name}' not in b.parts:
                    p[f'hand{name}'] = {'at': (-k*12*press*s, (16*lift-throw*press)*s, (8*wave(t, 1, .25*k)+40*lift)*s), 'turn': (-60*lift+30*press, 0, 0)}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 22*s*u, high*s), 'turn': (-22*u, 0, 14*u)}
        if clip == 'Death':
            u = ease(t, .1, .85)
            p['body'] = {'at': (0, 0, high*s-drop*s*u), 'turn': (24*u, 0, 60*u), 'scale': (1+.25*u, 1+.25*u, max(.12, 1-.88*u))}
        return p
    return animate


def walker(b, s=None, stride=34, style='chop', heavy=1., sway=3):
    """Two legs, two arms. Styles: chop, both, thrust, bow, cast and slam."""
    s = s or b.s

    def animate(clip, t):
        p = {}
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        run = clip == 'Run'
        breath = wave(t, 1)
        for name, k in zip('LR', sides):
            step = wave(t, 1, 0 if k > 0 else .5) if run else 0
            p[f'leg{name}'] = {'turn': (step*stride+(-16*press if k < 0 else 14*press)+(8*lift if k > 0 else -6*lift), 0, 0)}
            p[f'shin{name}'] = {'turn': (max(0, wave(t, 1, .25 if k > 0 else .75))*stride*1.25 if run else 6*lift+6*press, 0, 0)}
            p[f'arm{name}'] = {'turn': (-step*stride*.8-(8 if run else 0)+3*breath, k*(6+2*breath), 0)}
            p[f'hand{name}'] = {'turn': (-16-(16 if run else 0), 0, 0)}
        turn = 0
        if clip == 'Attack':
            # One smooth swing from drawn back, over the top, to the blow.
            through = ease(t, .28, .44)
            back = 1-ease(t, .56, .92)
            blow = through*back
            if style in ('chop', 'both', 'slam'):
                top = -168 if style != 'slam' else -176
                arm = top*lift if t < .28 else top*(1-through)*(t < .44)-48*blow
                for name, k in zip('LR', sides):
                    if k > 0 or style != 'chop':
                        p[f'arm{name}'] = {'turn': (arm, k*(4 if style == 'chop' else -6*(lift+press)), 0)}
                        p[f'hand{name}'] = {'turn': (-30*lift-6*blow, 0, 0)}
                turn = (20*lift-24*press)*(style == 'chop')
            elif style == 'thrust':
                p['armR'] = {'turn': (34*lift-66*blow, 4, 0)}
                p['handR'] = {'turn': (-88*lift-16-8*blow, 0, 0)}
                p['armL'] = {'turn': (-46*lift-10*press, -10, 0)}
                turn = 26*lift-26*press
            elif style == 'bow':
                draw, loose = ease(t, .04, .3)*back, ease(t, .42, .46)
                p['armL'] = {'turn': (-86*draw, 0, 0)}
                p['handL'] = {'turn': (-4, 0, 0)}
                p['armR'] = {'turn': (-80*draw, 0, 14*draw)}
                p['handR'] = {'turn': (-16-70*draw*(1-.7*loose), 0, -36*draw*(1-loose))}
                turn = -16*draw
            elif style == 'cast':
                p['armR'] = {'turn': (-128*lift-78*blow, 6, 0)}
                p['handR'] = {'turn': (-20*lift-8, 0, 0)}
                p['armL'] = {'turn': (-60*lift-86*blow, -6, 0)}
                turn = 10*lift-12*press
        bob = abs(wave(t, 1))*6 if run else 1.3*breath
        p['hips'] = {'at': (0, (8*lift-22*press)*s, (bob-5*lift*heavy-9*press*heavy)*s), 'turn': (0, sway*wave(t, 1) if run else 0, 0)}
        p['torso'] = {'turn': ((11 if run else 0)-13*lift*heavy+20*press*heavy+1.4*breath, 0, turn)}
        p['head'] = {'turn': (-6 if run else -3*breath, 0, 8*wave(t, 1) if clip == 'Idle' else -turn*.7)}
        if 'cape' in b.parts:
            p['cape'] = {'turn': ((-32 if run else -5)+5*wave(t, 2)-10*press, 0, 3*wave(t, 1, .2))}
        if clip == 'Hit':
            u = shock(t)
            p['torso'] = {'turn': (-20*u, 0, 12*u)}
            p['head'] = {'turn': (-16*u, 0, 0)}
            p['hips'] = {'at': (0, 13*s*u, -5*s*u)}
        if clip == 'Death':
            fall = ease(t, .12, .62)
            base = b.parts['hips'][1].z
            flat = getattr(b, 'thick', 22*s)
            p['hips'] = {'at': (0, base*.42*fall, -(base-flat)*fall+7*s*math.sin(math.pi*ease(t, .6, .84))), 'turn': (-86*fall, 0, 7*fall)}
            p['torso'] = {'turn': (3*fall, 0, 0)}
            p['head'] = {'turn': (6*fall, 0, 16*fall)}
            for name, k in zip('LR', sides):
                p[f'arm{name}'] = {'turn': (-40*math.sin(math.pi*ease(t, 0, .7)), k*40*fall, 0)}
                p[f'leg{name}'] = {'turn': (-30*math.sin(math.pi*ease(t, 0, .8))-(10 if k > 0 else 0)*fall, 0, 0)}
                p[f'shin{name}'] = {'turn': (20*fall, 0, 0)}
        return p
    return animate


def bounds(b, pose):
    """The box round a posed creature: low corner, high corner."""
    low, high = Vector((1e9,)*3), Vector((-1e9,)*3)
    world = b.matrices(pose)
    for name, (_, _, obj) in b.parts.items():
        for v in obj.data.vertices:
            p = world[name] @ v.co
            for a in range(3):
                low[a], high[a] = min(low[a], p[a]), max(high[a], p[a])
    return low, high


def sheet(path, cast, poses=(('Idle', 0.), ('Run', .3), ('Attack', .26), ('Attack', .46), ('Death', 1.)), columns=2, cell=250, turn=.6, true_size=False):
    """Every creature in several poses, seen from the game's own height. Each is scaled to fill its cell unless true_size is set."""
    tilt = math.radians(40)
    up = Vector((0, math.sin(tilt), math.cos(tilt)))
    for o in list(scene.objects):
        o.hide_render = True
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o)
    spin = Matrix.Rotation(turn, 4, 'Z')
    copies = []
    largest = max((bounds(b, b.motion('Idle', 0))[1]-bounds(b, b.motion('Idle', 0))[0]).length for b in cast)
    for n, b in enumerate(cast):
        low, high = bounds(b, b.motion('Idle', 0))
        size = largest if true_size else (high-low).length
        k = cell*(.86 if not true_size else 1.)/size
        middle = Vector((0, 0, (low.z+high.z)/2))
        for m, (clip, t) in enumerate(poses):
            at = Vector((((n % columns)*len(poses)+m+.5)*cell, 0, 0))-up*(n//columns+.5)*cell
            place = Matrix.Translation(at) @ Matrix.Scale(k, 4) @ Matrix.Translation(-middle) @ spin
            for name, world in b.matrices(b.motion(clip, t)).items():
                o = b.parts[name][2].copy()
                o.hide_render = False
                scene.collection.objects.link(o)
                o.matrix_world = place @ world
                copies.append(o)
    wide, tall = columns*len(poses)*cell, math.ceil(len(cast)/columns)*cell
    camera = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = max(wide, tall)
    camera.data.clip_end = 60000
    camera.location = Vector((wide/2, 0, 0))-up*tall/2+Vector((0, -math.cos(tilt), math.sin(tilt)))*9000
    camera.rotation_euler = (math.pi/2-tilt, 0, 0)
    scene.render.engine = 'BLENDER_WORKBENCH'
    look = scene.display.shading
    look.light, look.color_type = 'STUDIO', 'VERTEX'
    look.show_cavity, look.cavity_type = True, 'WORLD'
    look.show_shadows, look.shadow_intensity = True, .35
    look.background_type, look.background_color = 'VIEWPORT', (.36, .42, .40)
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x, scene.render.resolution_y = min(2000, wide), round(tall*min(2000, wide)/wide)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    for o in copies:
        bpy.data.objects.remove(o)


def finish(b, animate):
    """Remember the movement for sheets and write the game's files."""
    b.motion = animate
    b.export(animate)
    return b
