from collections import deque
from pathlib import Path
import math
import struct
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Art/Medieval'))
from world import library, layout
from rooms import entrances, flame
from props import bridge_top

folder = root/'Content/Voxels/Medieval'
models = library()
assert len(models)==45 and sum(m.is_tile for m in models.values())==20
placed = set()
tiles = {}
rows = (folder/'map.txt').read_text().splitlines()
assert len(rows)==len(list(layout()))
for line,(name,x,y,turn) in zip(rows,layout()):
    key,north,east,yaw,glow = line.split()
    assert key==name and tuple(map(int,(north,east,yaw)))==(y*25,x*25,-90*turn)
    assert (folder/(name+'Glow.vxm')).exists()==bool(int(glow))
    placed.add(name)
    if models[name].is_tile:
        assert (x,y) not in tiles
        tiles[x,y] = name,turn
assert placed==set(models) and len(tiles)==56
for name,model in models.items():
    for suffix in ('','Glow'):
        parts = [p for p in model.parts if not suffix or p[-1]]
        if not parts:
            continue
        data = (folder/(name+suffix+'.vxm')).read_bytes()
        assert data[:4]==b'VXM2' and len(data)==4+480*len(parts),name
        faces = struct.iter_unpack('<9f4B',data[4:])
        for (x,y,z),dims,angles,tint,lit in parts:
            corners = set()
            for _ in range(12):
                face = next(faces)
                points = {face[i:i+3] for i in (0,3,6)}
                assert face[-1]==255 and len(points)==3 and all(map(math.isfinite,face)),name
                corners.update(points)
            assert len(corners)==8,name
            for values,center in zip(zip(*corners),(y,x,z)):
                assert abs(sum(values)/8-center)<.001,name
            if model.is_tile and z<0:
                assert all(max(abs(u),abs(v))<=400 and h>=-75 for u,v,h in corners),name
        if name=='LampPost':
            assert max(p[0][2]+p[1][2]/2 for p in parts)<250


def edge(tile,x,y):
    name,turn = tile
    for _ in range(turn):
        x,y = y,31-x
    kind = models[name].cells[x,y]
    if name=='CobblePlaza':
        return 'plaza'
    return 'road' if kind=='sand' else kind


for (x,y),tile in tiles.items():
    for dx,dy in [(1,0),(0,1)]:
        neighbor = tiles.get((x+32*dx,y+32*dy))
        if neighbor:
            for i in range(32):
                a = edge(tile,31*dx+i*dy,31*dy+i*dx)
                b = edge(neighbor,i*dy,i*dx)
                assert a==b or {a,b} in ({'grass','plaza'},{'road','plaza'}),(tile,neighbor,i,a,b)

# Dilate barriers by the heir's capsule radius, allowing the stepped deck.
deck = {}
blocked = set()
steps = {}
for line in (folder/'collision.txt').read_text().splitlines():
    y,x,z,b,a,c = map(float,line.split())
    assert min(a,b,c)>0
    if b==125 and a==12.5 and z==c and y==0:
        deck[x] = z+c
        continue
    if a==130 and b==20 and c==16:
        steps[x,y] = z+c
        continue
    if z+c==0:
        continue
    for i in range(math.floor((x-a-40)/25),math.ceil((x+a+40)/25)+1):
        for j in range(math.floor((y-b-40)/25),math.ceil((y+b+40)/25)+1):
            if math.hypot(max(0,abs(25*i-x)-a),max(0,abs(25*j-y)-b))<40:
                blocked.add((i,j))
assert len(deck)==44 and all(abs(height-bridge_top(x-2400))<.01 for x,height in deck.items())
heights = [0]+[deck[x] for x in sorted(deck)]+[0]
assert max(abs(a-b) for a,b in zip(heights,heights[1:]))<16
queue = deque([(0,0)])
reachable = set()
while queue:
    x,y = queue.popleft()
    if (x,y) in blocked or (x,y) in reachable:
        continue
    assert -80<x<176 and -80<y<144
    reachable.add((x,y))
    queue.extend([(x+1,y),(x-1,y),(x,y+1),(x,y-1)])
for point in [(0,64),(0,80),(-31,28),(96,0),(145,14),(128,-32),(128,-64),(-20,-45),(32,97),(68,116)]:
    assert point in reachable,point
print(f'{len(placed)} assets, {len(tiles)} tiles, matching seams, gate, bridge and village routes reachable')

inside = list(entrances(models,layout()))
records = (folder/'rooms.txt').read_text().splitlines()
assert len(inside)==len(records)==15
for row,(room,(east,north),turn) in zip(records,inside):
    key,y,x,yaw,cy,cx,wy,wx,title,action,undo,level,count,*details = row.split()
    beds = details[:int(count)*2]
    assert list(map(float,details[int(count)*2:]))==[v for u,n,z,k in room.fires for v in (n,u,z,k)]
    level = int(level)
    assert level==getattr(room,'level',0)
    assert list(map(float,beds))==[v for bed in room.beds for v in bed[::-1]]
    assert room.name==key+'Room' and (float(x),float(y),int(yaw))==(east,north,-90*turn)
    assert [s.replace('_',' ') for s in (title,action,undo)]==[room.title,*room.actions]
    assert (float(wx),float(wy))==room.work
    for name,parts in [(room.name,room.parts),(room.result.name,room.result.parts),
                       (room.name+'Glow',[p for p in room.parts if p[-1]])]:
        if parts:
            data = (folder/(name+'.vxm')).read_bytes()
            assert data[:4]==b'VXM2' and len(data)==4+480*len(parts),name
    theta = math.radians(int(yaw))
    assert (round((east-154*math.sin(theta))/25),round((north-154*math.cos(theta))/25)) in reachable,key
    a,b = round(float(cx)/25),round(float(cy)/25)
    queue = deque([(0,20 if level else 6)])
    seen = set()
    while queue:
        u,v = queue.popleft()
        if (u,v) in seen or (a+u,b+v) in blocked:
            continue
        assert abs(u)*50<room.footprint[0] and abs(v)*50<room.footprint[1],key
        seen.add((u,v))
        queue.extend([(u+1,v),(u-1,v),(u,v+1),(u,v-1)])
    assert (0,-13) in seen,key
    if level<2:
        assert (0,28 if level else 12) in seen,key
    assert (a+round(float(wx)/25),b+round(float(wy)/25)) in blocked,key
    for target in [room.work,*room.beds]:
        assert any(math.dist((25*u,25*v),target)<210 and (v<7 or abs(u)>5) for u,v in seen),key
    if level:
        assert (0,28) in seen
        for direction in (-1,1):
            if 1<=level+direction<=4:
                assert (direction*42,18) in seen and (direction*33,0) in seen
                for i in range(15):
                    assert steps[a*25+direction*1040,b*25+200+i*40]==direction*(i+1)*16
assert len(steps)==90
assert models['Keep'].footprint==(1060,973)
assert [r.name for r,_,_ in inside if getattr(r,'level',0)]==[
    'KeepRoom','ArmouryRoom','RoyalChambersRoom','HighCouncilRoom']
assert (folder/'HearthFlame.vxm').stat().st_size==4+480*len(flame().parts)
print('12 entrances, 15 rooms, activities and all six stair routes reachable')
