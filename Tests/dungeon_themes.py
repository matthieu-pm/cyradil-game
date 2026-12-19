"""Check the staged kits, playable clearances and common floor pivots."""
from pathlib import Path
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Art/Dungeon/Themes'))
import themes
from themes import kit

themes.build()
roles = ['Floor0','Floor1','Floor2','Wall0','Wall1','Wall2','Prop0','Prop1','Prop2',
         'Arch','Pier','Beacon','Glow','Rail','Bridge','Stairs','PitRim','Foundation']
assert {t+r for t in themes.palettes for r in roles}==set(kit.models)
with tempfile.TemporaryDirectory() as folder:
    kit.export_meshes(Path(folder))
    assert {file.stem for file in themes.out.glob('*.vxm')}==set(kit.models)
    for path in Path(folder).glob('*.vxm'):
        assert path.read_bytes()==(themes.out/path.name).read_bytes(),path.name


def top(name,x,y):
    return max(z+h for u,v,z,w,d,h,c in kit.models[name] if abs(u-x)<w/2 and abs(v-y)<d/2)


for theme in themes.palettes:
    for role in roles[:3]:
        points = [v for part in kit.models[theme+role] for v in kit.corners(part)]
        for axis in (0,1):
            assert min(v[axis] for v in points)==-75 and max(v[axis] for v in points)==75
        assert 0<=max(v[2] for v in points)<=2
    for x,y,z,w,d,h,c in kit.models[theme+'Arch']:
        assert abs(x)-w/2>=80 or z>=212
    for x,y,z,w,d,h,c in kit.models[theme+'PitRim']:
        assert max(abs(x)-w/2,abs(y)-d/2)>=140
    for x in (-60,0,60):
        for i in range(10):
            y = -135+i*30
            assert top(theme+'Bridge',x,y)==0
            assert top(theme+'Stairs',x,y)==12*(i+1)
print(len(kit.models),'theme meshes and connector clearances passed')
