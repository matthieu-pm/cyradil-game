import math
import struct
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / 'Content/Voxels/Dojo'
hats = {'Kasa'+name for name in ('Harvest','Raven','Night','Rice','Sun','Ochre','Reed')}
expected = hats | {'StrawDummy','WoodenDummy','Fan','JumonjiYari','Kama','Sai',
                   'Bow','Arrow','Naginata','Zori','Tabi'}
for finish in ('Ash','Bamboo'):
    expected.update([finish+'Sword',finish+'Scabbard'])
for fabric in ('Snow','Indigo'):
    expected.update(fabric+p for p in ('Tunic0','Tunic1','Sleeve','Cuff'))
for fabric in ('Snow','Ink'):
    expected.update(fabric+p for p in ('Obi0','Obi1','Panel0','Panel1'))

found = {path.stem for path in folder.glob('*.vxm')}
assert expected == found, expected ^ found
bounds = {}
triangles = 0
for name in sorted(expected):
    raw = (folder/(name+'.vxm')).read_bytes()
    assert raw[:4]==b'VXM2' and len(raw)>=44 and (len(raw)-4)%40==0, name
    points = []
    for face in struct.iter_unpack('<9f4B',raw[4:]):
        assert face[-1]==255 and all(map(math.isfinite,face)), name
        a,b,c = face[:3],face[3:6],face[6:9]
        u = [x-y for x,y in zip(b,a)]
        v = [x-y for x,y in zip(c,a)]
        assert any(abs(u[i]*v[i-1]-u[i-1]*v[i])>1e-6 for i in range(3)), name
        points.extend((a,b,c))
        triangles += 1
    bounds[name] = [(min(axis),max(axis)) for axis in zip(*points)]

for name in hats:
    assert 165 < bounds[name][2][0] < 180 < bounds[name][2][1] <= 210
for post in ('StrawDummy','WoodenDummy'):
    assert bounds[post][2] == (0,175)
for fabric in ('Snow','Ink'):
    assert bounds[fabric+'Panel0'][1][1] < .01
    assert bounds[fabric+'Panel1'][1][0] > -.01
    for side in ('0','1'):
        assert bounds[fabric+'Panel'+side][2] == (-93,-4)
for fabric in ('Snow','Indigo'):
    assert bounds[fabric+'Sleeve'][2][0] <= -29
    assert bounds[fabric+'Cuff'][2][1] >= 0
assert bounds['Zori'][2][0] == -11
assert bounds['Tabi'][2] == (-42,0)
for finish in ('Ash','Bamboo'):
    low,tip = bounds[finish+'Sword'][2]
    mouth,cap = bounds[finish+'Scabbard'][2]
    assert low < 0 < mouth < tip < cap
print(f'Validated {len(found)} Dojo meshes and {triangles} triangles')
