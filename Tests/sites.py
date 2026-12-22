"""Checks the wild sites kit, the riding horse and the hero's riding pose. Plain Python: python3 Tests/sites.py"""
import math
import struct
from pathlib import Path

root = Path(__file__).resolve().parents[1]/'Content/Voxels'
folder = root/'World/Sites'
faults = []


def check(ok, *what):
    if not ok:
        faults.append(' '.join(map(str, what)))


def many(name, count, *sizes):
    return {f'{name}{i}': sizes for i in range(count)}


# Allowed metres: depth north to south, width east to west, height; then the box budget.
small, medium, great = 120, 700, 2500
pieces = {
    **many('Tent', 4, (2, 8), (2, 9), (1.5, 6), medium), 'Campfire': ((1, 3), (1, 3), (.4, 1.6), small),
    'Bedroll': ((1, 3), (1, 3), (.2, 1.2), small), 'Cookpot': ((1, 3), (1, 3), (1, 2.5), small),
    'Crates': ((1, 3), (1, 3), (.8, 2.5), small), 'Barrels': ((1, 3), (1, 3), (.8, 2.5), small),
    'Cart': ((2, 5), (1.5, 3), (1, 2.5), small), 'Woodpile': ((1, 3), (2, 4), (.8, 2), small),
    'WeaponRack': ((.4, 2), (1.5, 4), (1, 3), small), 'Palisade': ((.3, 2.5), (3.95, 4.15), (2, 4), medium),
    'PalisadeGate': ((1, 5), (6, 10), (4, 8), medium), 'Lookout': ((3, 7), (3, 7), (5, 12), medium),
    'MineMouth': ((4, 10), (8, 12), (4, 9), medium), 'MineRig': ((3, 9), (3, 9), (5, 11), medium),
    'OreCart': ((1, 5), (1, 3), (.8, 2), small), 'SpoilHeap': ((2, 8), (3, 9), (1, 4), medium),
    **{'Dungeon'+k: ((5, 12), (8.8, 12.7), (5, 12), medium) for k in ('Forest', 'Desert', 'Mountain', 'Tomb', 'Ice')},
    'CaveMouth': ((4, 10), (6, 12), (3, 7), medium), 'TunnelMouth': ((4, 10), (9, 15), (5, 9), medium), 'Hatch': ((2, 5), (2, 5), (.3, 2), medium),
    **many('Nest', 3, (2, 12), (3, 12), (1, 7), medium), 'BoneHeap': ((1.5, 6), (2, 6), (1, 3.5), medium), 'ClawedRock': ((1, 5), (2, 6), (2, 6), medium),
    **{k+'0': ((5, 24.5), (8, 30), (6, 24), great) for k in ('Noon', 'Fell', 'Rain', 'Mile', 'Break')},
    **{f'{k}{i}': ((.8, 13), (1, 13), (1, 12), medium) for k in ('Noon', 'Fell', 'Rain', 'Mile', 'Break') for i in (1, 2)},
    **many('Shrine', 4, (1, 7), (1, 7), (1.5, 7), medium), 'Stele': ((1, 4), (1, 4), (2, 5), medium),
    **many('StandingStone', 3, (.8, 4), (1, 4), (1.5, 5), medium), **many('Statue', 3, (1.5, 9), (1.5, 9), (2, 9), medium),
    **many('Ruin', 9, (3, 10), (5, 11), (2.5, 12), medium), 'Column': ((.8, 4), (.8, 4), (2, 6), medium), **many('Rubble', 3, (1, 5), (1, 5), (.5, 2.5), medium),
    'Wreck': ((6, 14), (18, 22), (3, 8), great), 'Kiln': ((2, 8), (2, 8), (2, 7), medium), 'Aqueduct': ((1.5, 4), (9.9, 11), (6, 10), medium),
    'Windmill': ((4, 10), (6, 13), (8, 15), medium), 'SaltPan': ((5.9, 6.2), (5.9, 6.2), (.05, 1), small), 'Beehive': ((.5, 3), (.5, 4), (.8, 2.5), small),
    'Scarecrow': ((.4, 3), (1, 3), (1.5, 3), small), 'Haystack': ((2, 5), (2, 5), (1.5, 4.5), medium),
    'Signpost': ((.4, 2.5), (1, 3), (2, 4), small), 'Milestone': ((.3, 1.5), (.5, 1.5), (.6, 1.8), small), 'Beacon': ((3, 6), (3, 6), (4, 8), medium),
    'PassGate': ((2, 6), (8, 12), (5, 9), medium), 'Jetty': ((7.9, 8.2), (2.9, 3.3), (1.2, 3.5), medium), 'RowBoat': ((3.6, 4.6), (1.3, 4.2), (.4, 1.6), small),
    'Ferry': ((11, 14.5), (3, 7), (5, 12), great), 'Ship': ((23, 26.5), (5, 9), (11, 19), great), 'Junk': ((17, 19.5), (4, 8), (9, 15), great),
    'Outpost': ((7.5, 9), (9, 10.5), (6, 13), medium), **many('Banner', 12, (.4, 1.2), (1.4, 2.4), (4.6, 5.6), small),
    'Siege0': ((4, 9), (2, 4), (2.5, 5.5), medium), 'Siege1': ((3, 8), (2, 6), (1, 6), medium),
    **many('Chest', 3, (.5, 1.2), (.8, 1.6), (.5, 1.2), small), **many('ChestOpen', 3, (.6, 1.6), (.8, 1.6), (.7, 1.7), small),
}
afloat = ('Jetty', 'RowBoat', 'Ferry', 'Ship', 'Junk')

# Ways through, in centimetres round the door line: half width, height, how far north the way must run ('through' for all of it).
ways = {'PalisadeGate': (250, 320, 'through'), 'PassGate': (250, 320, 'through'), 'TunnelMouth': (250, 380, 150), 'Aqueduct': (240, 420, 'through'),
        'MineMouth': (110, 205, 120), 'CaveMouth': (80, 175, 100), **{'Dungeon'+k: (65, 210, 60) for k in ('Forest', 'Desert', 'Mountain', 'Tomb', 'Ice')}}


def triangles(path):
    raw = path.read_bytes()
    check(raw[:4] == b'VXM2' and (len(raw)-4) % 40 == 0 and len(raw) > 4, path.name, 'is not a VXM2 mesh')
    out = [(f[:3], f[3:6], f[6:9]) for f in struct.iter_unpack('<9f4B', raw[4:])]
    check(all(map(math.isfinite, (v for t in out for p in t for v in p))), path.name, 'has broken corners')
    return out


def enters(points, lo, hi):
    """Whether any of a triangle lies inside the box, by clipping it against each side."""
    for axis in range(3):
        for bound, way in ((lo[axis], 1), (hi[axis], -1)):
            kept = []
            for a, b in zip(points, points[1:]+points[:1]):
                da, db = (a[axis]-bound)*way, (b[axis]-bound)*way
                if da > 0:
                    kept.append(a)
                if da*db < 0:
                    kept.append(tuple(p+(q-p)*da/(da-db) for p, q in zip(a, b)))
            if len(kept) < 3:
                return False
            points = kept
    return True


def kit():
    rows = {}
    for line in (folder/'kit.txt').read_text().splitlines():
        kind, name, *rest = line.split()
        entry = rows.setdefault(name, {'piece': [], 'box': [], 'light': []})
        entry[kind].append(rest if kind == 'light' else list(map(float, rest)))
    check(rows.keys() == pieces.keys(), 'kit.txt differs from the brief:', sorted(rows.keys() ^ pieces.keys()))
    for name, (*sizes, budget) in pieces.items():
        if name not in rows or not (folder/f'{name}.vxm').exists():
            check(False, name, 'is missing')
            continue
        row = rows[name]
        check(len(row['piece']) == 1 and len(row['piece'][0]) == 5, name, 'needs one piece row of five numbers')
        depth, width, height, door_n, door_e = row['piece'][0]
        for label, value, (lo, hi) in zip(('depth', 'width', 'height'), (depth, width, height), sizes):
            check(lo <= value/100 <= hi, name, label, value/100, 'm is outside', lo, 'to', hi)
        mesh = triangles(folder/f'{name}.vxm')
        glow = folder/f'{name}Glow.vxm'
        everything = mesh+(triangles(glow) if glow.exists() else [])
        check(len(everything) <= budget*12, name, 'uses', len(everything)//12, 'boxes of', budget)
        lo, hi = [min(p[i] for t in everything for p in t) for i in range(3)], [max(p[i] for t in everything for p in t) for i in range(3)]
        check(abs(hi[0]-lo[0]-depth) < 2 and abs(hi[1]-lo[1]-width) < 2 and abs(hi[2]-height) < 2, name, 'row does not match its mesh')
        # The great kite lies with its nose driven into the ground.
        check(name in (*afloat, 'Fell2') or -260 < lo[2] < 12, name, 'floats or sinks:', round(lo[2]))
        check(name not in afloat or lo[2] < -15, name, 'has nothing under water')
        for n, e, z, a, b, c in row['box']:
            check(min(a, b, c) > 0 and lo[0]-15 <= n-a and n+a <= hi[0]+15 and lo[1]-15 <= e-b and e+b <= hi[1]+15 and z+c <= hi[2]+30 and z+c > 0,
                  name, 'has a box outside its mesh:', n, e, z, a, b, c)
        for light in row['light']:
            check(len(light) == 4 and len(light[3]) == 6 and int(light[3], 16) >= 0, name, 'has a bad light row')
        if name in ways:
            # Doorways are measured at chest height, above their steps; the player enters them from the door point.
            half, tall, far = ways[name]
            start = lo[0] if far == 'through' else door_n
            a, b = (start-60, door_e-half+.5, 24 if half > 200 else 75), (hi[0]+1 if far == 'through' else door_n+far, door_e+half-.5, tall)
            for n, e, z, p, q, r in row['box']:
                check(any(c+s <= u or c-s >= v for c, s, u, v in zip((n, e, z), (p, q, r), a, b)), name, 'way is blocked by the box at', n, e, z)
            stuck = [t for t in everything if enters(list(t), a, b)]
            check(not stuck, name, 'way is crossed by', len(stuck), 'triangles, such as', stuck[:1])
    check((folder/'CampfireGlow.vxm').exists(), 'the campfire has no flames')
    deck = [n for n in rows.get('Jetty', {'box': []})['box'] if n[3] >= 390]
    check(deck and abs(deck[0][2]+deck[0][5]-120) < 1, 'the jetty deck is not 1.2 m above the water')
    print(len(rows), 'pieces')


def turned(q, v):
    x, y, z, w = q
    t = [2*(y*v[2]-z*v[1]), 2*(z*v[0]-x*v[2]), 2*(x*v[1]-y*v[0])]
    return [v[0]+w*t[0]+y*t[2]-z*t[1], v[1]+w*t[1]+z*t[0]-x*t[2], v[2]+w*t[2]+x*t[1]-y*t[0]]


def horse():
    stable = root/'Horse'
    rig = [line.split() for line in (stable/'rig.txt').read_text().splitlines() if not line.startswith('#')]
    check(['seat', 'saddle', '0', '0', '0'] in rig, 'rig.txt has no seat')
    strides = {r[1]: float(r[2]) for r in rig if r[0] == 'stride'}
    for coat in ('Bay', 'Grey', 'Black'):
        lines = (stable/f'{coat}.txt').read_text().split('\n')
        fps, *counts = map(int, lines[0].split())
        parts = [p for p in lines[1:] if p]
        check(fps == 30 and len(counts) == 4, coat, 'needs four clips at 30 fps')
        check(parts == sorted(parts) and f'{coat}.saddle' in parts, coat, 'parts are out of order')
        size = sum(len(triangles(stable/f'{p}.vxm')) for p in parts)
        check(size < 1500*12, coat, 'uses', size//12, 'boxes')
        low = {p: triangles(stable/f'{p}.vxm') for p in parts if p.endswith('Hoof')}
        rows = list(struct.iter_unpack('<10f', (stable/f'{coat}.poses').read_bytes()))
        check(len(rows) == sum(counts)*len(parts), coat, 'poses do not match its header')
        frames = [rows[i:i+len(parts)] for i in range(0, len(rows), len(parts))]
        for row in rows:
            if not (all(map(math.isfinite, row)) and abs(sum(v*v for v in row[3:7])-1) < 1e-3):
                check(False, coat, 'has a broken pose')
                break
        first = 0
        for clip, count in zip(('Idle', 'Walk', 'Gallop', 'Rear'), counts):
            run = frames[first:first+count]
            first += count
            gap = max(math.dist(a[:3], b[:3]) for a, b in zip(run[0], run[-1]))
            check(gap < .5, coat, clip, 'does not close:', round(gap, 2))
            hop = max(math.dist(a[:3], b[:3]) for f, g in zip(run, run[1:]) for a, b in zip(f, g))
            check(hop < (62 if clip == 'Gallop' else 24), coat, clip, 'jumps', round(hop), 'cm in one frame')
            for hoof, mesh in low.items():
                i = parts.index(hoof)
                corners = {p for t in mesh for p in t}
                floor = [min(turned(f[i][3:7], p)[2] for p in corners)+f[i][2] for f in run]
                check(min(floor) > -3, coat, clip, hoof, 'goes', round(min(floor), 1), 'cm into the ground')
                check(clip == 'Rear' or min(floor) < 2, coat, clip, hoof, 'never lands')
                if clip in strides:
                    # Flat on the ground, a hoof must travel back exactly as fast as the ground does.
                    pace = strides[clip]/(count-1)
                    flat = [g[i][0]-f[i][0] for f, g in zip(run, run[1:]) if all(abs(h[i][2]-min(k[i][2] for k in run)) < .2 for h in (f, g))]
                    check(flat and all(abs(v-pace) < pace*.12 for v in flat), coat, clip, hoof, 'slides:', [round(v, 1) for v in flat], 'for', round(pace, 1))
        print(coat, len(parts), 'parts', size//12, 'boxes')


def rider():
    raw = (root/'Heir/riding.bin').read_bytes()
    source = (root/'Heir/motion.bin').read_bytes()
    magic, count, parts, fps = struct.unpack_from('<4s3i', raw)
    check((magic, parts, fps) == (b'HMO1', 15, 30) and raw[16:32] == source[16:32], 'riding.bin does not match motion.bin')
    at, found = 32, {}
    for _ in range(count):
        name, frames, speed, contact, loop = struct.unpack_from('<32si2fi', raw, at)
        name = name.rstrip(b'\0').decode()
        at += 48
        found[name] = frames
        last = None
        for k in range(frames):
            row = struct.unpack_from('<63f', raw, at)
            at += 252
            quats = [row[i:i+4] for i in range(0, 60, 4)]
            check(all(abs(sum(v*v for v in q)-1) < 1e-3 for q in quats), name, 'has a broken rotation')
            if last:
                jerk = max(2*math.degrees(math.acos(min(1, abs(sum(a*b for a, b in zip(p, q)))))) for p, q in zip(last, quats))
                check(jerk < 16, name, 'frame', k, 'turns a part by', round(jerk), 'degrees')
            last = quats
    check(at == len(raw), 'riding.bin has the wrong length')
    check(found == {'Ride': 121, 'RideWalk': 33, 'RideGallop': 17, 'RideRear': 61}, 'riding.bin has', found)
    print('Riding clips', *found)


kit()
if (root/'Horse/rig.txt').exists():
    horse()
    rider()
else:
    check(False, 'the horse is missing')
print('\n'.join(faults) or 'Sites, horse and rider are sound')
raise SystemExit(bool(faults))
