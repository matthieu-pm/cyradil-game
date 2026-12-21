from pathlib import Path
import struct
import math

folder = Path(__file__).resolve().parents[1] / 'Content/Voxels'
required = {'Renovation/Hall', 'Renovation/Stairs', 'Renovation/Desk', 'Arrow', 'Bag', 'Bowstring', 'Spell', 'Thigh', 'Hall', 'Scabbard1', 'Scabbard3', 'Dummy', 'Spark'}
for part, count in [('Belt',2), ('Hood',36), ('Cape',36), ('Train',36), ('Boot',35), ('Foot',35), ('Glove',35), ('Sleeve',35), ('Weapon',172)]:
    required.update(part+str(i) for i in range(count) if not (part in ('Hood','Cape','Train') and i == 3))
assert not list(folder.glob('Hair*.vxm'))
for part in ('Horns', 'Ears', 'Beard', 'Face', 'Eyes'):
    assert not (folder / (part+'.vxm')).exists()
required.update(f'Weapon{i}Glow' for i in range(5,12))

required.update(f'{part}{coat}{i}' for part in ('Tunic','Panel') for coat in range(35) for i in range(2))
# Longswords (44-75) and dirks (108-139) carry their own scabbards.
required.update(f'Scabbard{i}' for i in [*range(44,76), *range(108,140)])
for heir in ('Ember', 'EmberWayfarer', 'EmberCelestial', 'EmberSwimwear', 'EmberAdventurer',
             'Ash', 'AshBasic', 'AshApprentice', 'AshDivine', 'AshArcane',
             'HumanMale', 'HumanFemale', 'ElfMale', 'ElfFemale'):
    appearance = next(hero for hero in ('Ash', 'Ember', 'Human', 'Elf') if heir.startswith(hero))
    assert (folder.parent / 'Guildkeeper' / f'SK_{heir}.png').is_file(), heir
    for asset in (f'SK_{heir}', f'SK_{heir}_Skeleton', f'M_{heir}', f'T_{heir}'):
        path = folder.parent / 'Art' / appearance / (asset+'.uasset')
        assert path.is_file() and 0 < path.stat().st_size < 100 * 1024**2, path
for name in sorted(required):
    raw = (folder / (name+'.vxm')).read_bytes()
    assert raw[:4] == b'VXM2' and len(raw) > 4
    for face in struct.iter_unpack('<9f4B',raw[4:]):
        assert all(math.isfinite(n) for n in face)
        assert len({face[i:i+3] for i in range(0,9,3)}) == 3, name
        assert face[-1] == 255, name

# The ankle pivots sit 11 cm above the floor, 22 cm apart.
for index in range(35):
    foot = (folder/f'Foot{index}.vxm').read_bytes()
    sole = [(f[i+1],f[i+2]) for f in struct.iter_unpack('<9f4B',foot[4:])
            for i in (0,3,6) if f[i+2] < -10]
    x,z = zip(*sole)
    assert min(z) == -11 and -11 < min(x) < 0 < max(x), index
    assert abs((min(x)+max(x))/2) < 2, index

boxes = [list(map(float,row.split())) for row in (folder/'collision.txt').read_text().splitlines()]
assert len(boxes) > 15
assert all(min(b[3:])>0 for b in boxes)
assert any(z+h==0 and a>=800 and b>=1000 for x,y,z,a,b,h in boxes)


def walkable(px,py):
    return not any(z+h>0 and math.hypot(max(abs(x-px)-a,0), max(abs(y-py)-b,0)) < 40
                   for x,y,z,a,b,h in boxes)


assert walkable(-240,0)
assert all(walkable(-240+i*3,2*i) for i in range(100))
assert all(walkable(x,0) for x in range(-240,581,10))
assert all(walkable(395,y) for y in range(-400,1,10))
assert all(walkable(*p) for p in [(175,-355),(-116,-485),(390,-165)])
assert not any(walkable(*p) for p in [(540,-400),(316,-732),(341,660),(-418,-420),(-317,412),(-78,781)])
assert not walkable(130,320)
assert not any(walkable(*p) for p in [(770,0),(-770,0),(0,980),(0,-980)])
print(f'Validated {len(required)} meshes and {len(boxes)} collision boxes')


boxes = [list(map(float,row.split())) for row in (folder/'Renovation/collision.txt').read_text().splitlines()]
assert all(walkable(x,0) for x in range(-710,581,10))
assert all(walkable(395,y) for y in range(-400,1,10))
assert all(walkable(-580,y) for y in range(600,800,10))
assert all(walkable(*p) for p in [(175,-355),(-116,-485),(390,-165),(-78,781),(186,-720)])
assert not any(walkable(*p) for p in [(540,-400),(316,-732),(341,660),(-410,-441),(-355,405),(130,320)])
