"""Rebuild every staged mine mesh and check the rail sockets in local space."""
import math
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Art/Mines'))
import mines
from mines import kit

mines.build()
with tempfile.TemporaryDirectory() as tmp:
    kit.export_meshes(Path(tmp))
    assert {p.stem for p in mines.out.glob('*.vxm')} == set(kit.models)
    for name in kit.models:
        path = mines.out/(name+'.vxm')
        assert path.read_bytes() == (Path(tmp)/path.name).read_bytes(), name

for name,parts in kit.models.items():
    vertices = [v for part in parts for v in kit.corners(part)]
    assert all(math.isfinite(coord) for v in vertices for coord in v)
    low = tuple(map(min,zip(*vertices)))
    high = tuple(map(max,zip(*vertices)))
    if name.startswith('Floor'):
        assert low==(-300,-300,-80) and high[:2]==(300,300)
    if name.startswith('Rail'):
        assert min(low)>=-300 and max(high)<=300

for shape,edges in [('Stop','N'),('Straight','NS'),('Bend','NE'),('Switch','NES'),('Cross','NESW')]:
    parts = kit.models['Rail'+shape]
    for side,(x,y) in zip('NESW',[(0,1),(1,0),(0,-1),(-1,0)]):
        for offset in (-48,48):
            u,v = 300*x+offset*y,300*y+offset*x
            rail = any(z+h==15 and abs(u-a)<=w/2+.001 and abs(v-b)<=d/2+.001
                       for a,b,z,w,d,h,c in parts)
            assert rail==(side in edges), (shape,side,offset)
print(len(kit.models),'mine exports and all rail sockets passed')
