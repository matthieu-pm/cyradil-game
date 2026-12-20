from collections import deque
from pathlib import Path
import math
import struct

folder = Path(__file__).resolve().parents[1] / 'Content/Voxels/Village'
buildings = ['West','Home','Forge','South','Guild','TownHall']
assets = buildings + [name+'Base' for name in buildings] + [
    'Ground','Hills','Survey','Bridge','Deck','River','Banks','Droplet','Square','Commons','Garden','Well','Market','Anvil','Overgrowth',
    'Stall','Shrubs','HallDoor','Broken','Hearth','Smithy','Bakery','Council','Tool0','Tool1','Tool2','Tool3'] + [f'Canopy{i}' for i in range(17)]
assets += ['Lanes','Scaffold','Plan','Restored','GuildRenewed','Court','WingDoor']
assets += [f'Gable{i}_{level}' for i in range(8) for level in range(4)]
assets += [f'Bed{i}' for i in range(8)]
assets += [f'{prefix}{i}' for prefix in ['Shop','Bench'] for i in range(2,17)]
assets += [f'Room{i}' for i in range(1,4)]+['GuildStandard']
assets += ['Hall'+part for part in ('Lanterns','Entry','Storey','Roof','Balcony','Wings',
                                    'Galleries','WingRoof','Banners','Pediment')]
trees = []
for row in (folder/'groves.txt').read_text().splitlines():
    name,x,y,z = row.split()
    if name not in assets:
        assets.append(name)
    if name=='Trunk':
        trees.append((float(x),float(y),float(z),27,27,120))

ground = {}
pavers = set()
river = {}
for name in assets:
    data = (folder/(name+'.vxm')).read_bytes()
    assert data[:4] == b'VXM2' and len(data)>4
    for face in struct.iter_unpack('<9f4B',data[4:]):
        assert all(map(math.isfinite,face)) and face[-1]==255
        assert len({face[i:i+3] for i in [0,3,6]})==3,name
        if name=='Ground' and face[2]==face[5]==face[8] and 2<=face[2]<=4.5:
            north,east=face[0:9:3],face[1:9:3]
            if 35<=max(north)-min(north)<=44 and 56<=max(east)-min(east)<=65:
                x,y=(min(north)+max(north))/2,(min(east)+max(east))/2
                assert x%46==0 and abs(math.remainder(y-34*(x//46%2),68))<=2,(x,y)
                pavers.add((x,y))
        if name=='River':
            for i in (0,3,6):
                x,y,z = face[i:i+3]
                assert z==-78 and x%100==0
                river.setdefault(x,set()).add(y)
        if name=='Hills':
            for i in (0,3,6):
                x,y,z = face[i:i+3]
                assert ground.setdefault((x,y),z)==z

boxes = [list(map(float,row.split())) for row in (folder/'collision.txt').read_text().splitlines()]
plots = [list(map(float,row.split())) for row in (folder/'plots.txt').read_text().splitlines()]
assert all(len(river[x])==13 and max(river[x])-min(river[x])==1200 for x in range(-17500,17501,100))
assert len(plots)==23+11 and max(ground.values())>1500
for index,(x,y,z,w,d) in enumerate(plots):
    assert z==0 and w==d==600
    for a,b,_,u,v in plots[:index]:
        assert abs(a-x)>w+u or abs(b-y)>d+v
    for a in range(int(x-w),int(x+w)+1,100):
        for b in range(int(y-d),int(y+d)+1,100):
            assert ground[a,b]==z,(index,a,b,z,ground[a,b])
    for a,b,_,u,v,_ in boxes+trees:
        assert abs(a-x)>w+u or abs(b-y)>d+v,(index,a,b)

# Rasterize barriers with clearance for the heir's capsule.
step = 50
walls = set()
rooms = set()
steps = sorted((x,z+h) for x,y,z,w,d,h in boxes if y==-1560 and 0<z+h<=30)
assert steps == [(-2140,10),(-2080,20),(-1960,30)]
for x,y,z,w,d,h in boxes+trees:
    if y==-1560 and (x,z+h) in steps:
        continue
    floor = z+h==0
    margin = 0 if floor else 40
    for i in range(math.ceil((x-w-margin)/step),math.floor((x+w+margin)/step)+1):
        for j in range(math.ceil((y-d-margin)/step),math.floor((y+d+margin)/step)+1):
            if floor:
                rooms.add((i,j))
            elif max(0,abs(i*step-x)-w)**2+max(0,abs(j*step-y)-d)**2<margin**2:
                walls.add((i,j))


def flood(x,y):
    start = (x//step,y//step)
    queue = deque([start])
    seen = {start}
    while queue:
        a,b = queue.popleft()
        for pt in [(a+1,b),(a-1,b),(a,b+1),(a,b-1)]:
            if pt in seen or pt in walls:
                continue
            assert pt in rooms or (abs(pt[0])*step<17500 and abs(pt[1])*step<22500),pt
            queue.append(pt)
            seen.add(pt)
    return seen


outside = flood(2200,-500)
for x,y in [(2250,-500),(1000,-1840),(1618,1540),(-475,-2330),(-1550,2050),(-2025,-1560),(-2115,-1810),
            (250,200),(-575,-2450),(-425,1475),(175,1475),(-1075,-850)] + [p[:2] for p in plots]:
    assert (round(x/step),round(y/step)) in outside,(x,y)
# Follow the paved lane south past the shared table, then west to the steps.
assert all((x//step,-850//step) in outside for x in range(-2100,-950,step))
assert all((-2100//step,y//step) in outside for y in range(-1550,-800,step))
# Check stone coverage as well as collision along both approaches to the hall.
for x,y in ([(-2040,y) for y in range(-1050,1,50)] +
            [(x,-850) for x in range(-2000,-1050,50)] +
            [(-2250,y) for y in range(-1850,-1100,50)]):
    assert any(math.hypot(x-a,y-b)<75 for a,b in pavers),(x,y)
for x,y in [(-13100,4400),(-5400,3300),(700,3800),(6700,4400),(13700,3600)]:
    assert min(river[x])+600==y and ground[x,y]<-78
    assert all((x//step,b//step) in outside for b in range(y-800,y+801,step))
# Recheck the street network with every household restored and every guild parcel full.
for x,y,_,_,_ in plots:
    for i in range(int(x)-350,int(x)+351,step):
        for j in range(int(y)-450,int(y)+451,step):
            walls.add((i//step,j//step))
for side in (-1,1):
    for x in range(2700-50,3460+51,step):
        for y in range(850,1650,step):
            walls.add((x//step,(-500+side*y)//step))
full = flood(2200,-500)
for side in (-1,1):
    assert all((x//step,(-500+side*1750)//step) in full for x in range(2500,4000,step))
for x,y,_,_,_ in plots:
    assert ((x-500)//step,y//step) in full,(x,y)
for y in range(-13000,13001,step):
    bend = round((2*math.sin((y/100+24)/11)+math.sin((y/100+24)/7))*min(1,max(0,(abs(y/100-12)-35)/12)))
    assert ((700+bend*100)//step,y//step) in full,y
for i in range(4):
    assert (-31800//step,i*3200//step) in flood(-32000,i*3200)
council = flood(-31800,12800)
for x,y in [(-32450,12800),(-31800,12450),(-32000,13200),(-31750,13200)]:
    assert (x//step,y//step) in council,(x,y)
assert (0,0) not in outside and (0,3800//step) not in outside
print(f'{len(assets)} meshes, {len(trees)} trees, {len(plots)} flat plots. All doors, plots, crossings and family routes reachable.')
