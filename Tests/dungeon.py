"""Check the staged dungeon kit and walk the main routes over box tops."""
from pathlib import Path
import math
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root / 'Art/Dungeon'))
import kit
import level

level.build()
assert set(kit.models) == {row[0] for row in kit.instances}
original = kit.out
with tempfile.TemporaryDirectory() as folder:
    kit.out = Path(folder)
    kit.export()
    for path in kit.out.iterdir():
        assert path.read_bytes() == (original/path.name).read_bytes(), path.name
    assert {p.name for p in original.glob('*.vxm')} == {n+'.vxm' for n in kit.models}

for name,x,y,z,angle,size,action in kit.instances:
    assert math.isfinite(x+y+z+angle+size) and size > 0
    assert action in ('Static','Glow','Lid','Left','Right','Trap','Lever')
    if action=='Lid':
        assert any(n==name.replace('Lid','Chest') and x==u and 0<y-v<60
                   for n,u,v,*rest in kit.instances)


def route(*points):
    prev = None
    for (x0,y0),(x1,y1) in zip(points,points[1:]):
        count = math.ceil(math.hypot(x0-x1,y0-y1)/5)
        for i in range(count+1):
            x = x0+(x1-x0)*i/count
            y = y0+(y1-y0)*i/count
            tops = [z+h for cy,cx,z,d,w,h in kit.solids if abs(x-cx)<=w and abs(y-cy)<=d]
            assert tops, ('gap',x,y)
            top = max(tops)
            assert prev is None or abs(prev-top)<=16, ('step',x,y,prev,top)
            prev = top


route((0,-1700),(0,600))
route((0,390),(340,390),(340,1010),(0,1010),(0,1880))
for s in (-1,1):
    route((340*s,390),(340*s,750),(1610*s,750))
route((1610,750),(2250,750),(2250,-1240))
route((-1610,750),(-1610,540),(-2350,540),(-2350,150),(-2250,150),(-2250,-1300))
print('Dungeon exports and routes passed')
