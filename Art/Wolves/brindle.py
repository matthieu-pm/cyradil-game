pivots = dict(body=(0,0,85), neck=(0,-46,97), head=(0,-82,98),
              jaw=(0,-92,88), tail=(0,64,92), tip=(0,101,68),
              earL=(-15,-86,113), earR=(15,-86,113))
front = [(23,-46,91),(26,-34,52),(26,-50,13)]
rear = [(19,47,85),(22,26,54),(23,60,27),(23,53,13)]
legs = chains(front,rear)

ink,coal,bark,peat = '17151c','262129','392c2b','4a3530'
umber,rust,honey = '654330','956138','bc834b'
bone,lip,gum = 'f7dca9','120f16','632e36'

def pelt(profiles, scheme):
    rings = []
    for y,z,w,h in profiles:
        ring = [Vector((w*sin(i*tau/12),y,z+h*cos(i*tau/12))) for i in range(12)]
        if rings:
            prev = rings[-1]
            row = scheme[len(rings)-1]
            for i in range(12):
                poly([prev[i-1],prev[i],ring[i],ring[i-1]], row if isinstance(row,str) else row[min((i-1)%12,(12-i)%12)])
        rings.append(ring)
    poly(rings[0],scheme[0] if isinstance(scheme[0],str) else scheme[0][2])
    poly(rings[-1][::-1],scheme[-1] if isinstance(scheme[-1],str) else scheme[-1][2])
    return rings

def lock(a,b,w,h,color,light=None):
    a,b = Vector(a),Vector(b)
    axis = (b-a).normalized()
    v = axis.cross(Vector((1,0,0))).normalized()
    u = v.cross(axis)
    mid = a.lerp(b,.35)
    ring = [mid+w*u,mid+h*v,mid-w*u,mid-h*v]
    for i in range(4):
        poly((a,ring[i],ring[i-1]),color)
        poly((b,ring[i-1],ring[i]),light if light and i==1 else color)

saddle = [coal, bark, peat, bark, coal, coal]
ribs = pelt([(-75,86,16,19),(-56,86,31,34),(-33,84,34,37),
             (-10,82,30,33),(19,86,23,24),(47,85,27,26),(65,86,21,21),(73,85,11,13)],
            [bark,coal,saddle,saddle,saddle,bark,coal])
for s in (-1,1):
    def flank(j,k):
        i,l = int(j),int(k)
        a,b = ribs[i],ribs[i+1]
        point = a[s*l].lerp(b[s*l],j-i).lerp(a[s*(l+1)].lerp(b[s*(l+1)],j-i),k-l)
        return point+Vector((s*.48,0,.25))
    for j,k,d,c in [(2.3,.8,2.4,umber),(2.65,1,2.6,rust),(3.1,.55,2.3,umber),
                    (3.4,1.3,1.7,rust),(3.8,.85,2.2,umber),(4.1,1.55,1.55,rust)]:
        path = [(j,k,0),(j+.15,k+.3*d,.105),(j+.12,k+.53*d,.067),
                (j+.25,k+.7*d,.06),(j+.15,k+d,0)]
        for idx,(p,q) in enumerate(zip(path,path[1:])):
            points = [flank(x+sign*w,y) for (x,y,w),sign in [(p,-1),(p,1),(q,1),(q,-1)] if w or sign==1]
            patch(points,c if idx else umber)
    lock((12*s,-61,82),(17*s,-59,45),12,11,peat,umber)
    lock((16*s,-44,74),(21*s,-17,48),10,11,coal)
    lock((15*s,48,93),(23*s,76,66),11,11,bark)
lock((0,-69,87),(0,-58,40),16,15,bark)
for y,h in [(-43,130),(-30,126),(-17,121),(-3,115)]:
    lock((0,y-18,104),(0,y+19,h),15,10,coal,bark)
part('body')

pelt([(-97,95,16,17),(-83,96,26,26),(-64,96,33,32),(-44,93,33,28),(-30,94,22,21)],
     [bark,coal,coal,bark])
for s in (-1,1):
    for x,y,z,X,Y,Z,w,h,c in [
        (6,-89,108,14,-56,138,12,11,bark),
        (11,-78,105,24,-33,132,14,15,coal),
        (16,-69,105,29,-17,119,15,14,bark),
        (15,-85,103,39,-53,119,12,12,peat),
        (20,-81,99,44,-43,98,13,16,bark),
        (19,-74,99,46,-28,88,14,17,coal),
        (19,-82,92,39,-54,74,14,14,peat),
        (19,-74,91,42,-42,62,14,15,bark),
        (10,-80,93,24,-66,50,13,15,coal),
        (12,-81,87,19,-72,61,10,10,umber)]:
        lock((s*x,y,z),(s*X,Y,Z),w,h,c,umber if c==peat else None)
    lock((24*s,-78,106),(39*s,-58,102),5,4,rust)
    lock((23*s,-77,98),(37*s,-59,87),5,4,umber)
lock((0,-92,103),(0,-49,144),15,15,coal,bark)
lock((0,-78,107),(0,-28,137),18,17,bark)
lock((0,-89,86),(0,-72,51),14,11,peat)
part('neck')

pelt([(-118,93,10,8),(-107,95,16,14),(-95,97,23,22),(-83,98,24,22),(-73,99,18,16)],
     [peat,bark,bark,coal])
pelt([(-135,89,9,5),(-128,90,12,8),(-113,91,13,10),(-101,93,16,12)],
     [peat,[peat,umber,umber,rust,bark,ink],[bark,peat,umber,umber,bark,ink]])
pelt([(-139,92,7,3),(-136,93,10,5),(-130,94,9,5)],[ink,coal])
oval((0,-117,83),(12,17,3),lip)
for s in (-1,1):
    oval((5*s,-138,93),(2.4,1.3,1.6),lip,6)
    lock((10*s,-103,102),(33*s,-75,102),11,11,peat,umber)
    lock((13*s,-101,98),(32*s,-83,85),10,9,bark)
    lock((11*s,-104,92),(24*s,-88,75),9,7,umber)
    lock((12*s,-106,91),(21*s,-93,72),8,7,bark)
    def eye(u,v,n):
        return Vector((s*(14+.8*u+.6*n),-110+.6*u-.8*n,100+v+.29*u))
    patch([eye(-6,1,1),eye(-4,-3,1),eye(3,-4,1),eye(9,1,1),eye(3,4,1)],ink)
    patch([eye(-4.4,1,1.5),eye(-2.5,-2.4,1.5),eye(1.6,-2.6,1.5),eye(5,1,1.5)],'ffb632')
    oval(eye(-.65,-.5,1.6),(1,1,1.55),lip,7)
    oval(eye(-1.35,.15,2.5),(.47,.47,.47),'fff8dc',6)
    rod(eye(-5,2.2,.9),eye(7,4,0),1.9,4,coal,5)
    lock(eye(-5,3,.8),eye(11,7,-1),3,3,peat)
    rod(eye(-4,4,2),eye(2,5,3),.45,1.55,rust,5)
    rod((10*s,-127,85),(10.7*s,-126,77),2.3,1.15,bone)
    rod((10.7*s,-126,77),(10*s,-124,73),1.16,.12,bone)
    for y in (-119,-114,-109):
        rod((11*s,y,85),(11*s,y+1,79),1.9,.1,bone)
    if s==1:
        for a,b,w,r in [((8,-106,114),(12,-111,104),.2,1.25),((12,-111,104),(12,-111,101),1.25,.65),
                        ((14,-110,97),(18,-105,91),.9,1.1),((18,-105,91),(19,-103,87),1.1,.1)]:
            rod(a,b,w,r,'bd8062',5)
for x in (-6,-2,2,6):
    rod((x,-133,85),(x,-132,80),1.7,.45,bone)
part('head')

pelt([(-133,73,6,3),(-127,73,10,4),(-109,76,11,6),(-92,83,15,8),(-83,86,9,6)],
     [umber,peat,bark,coal])
rod((0,-128,76),(0,-96,83),4,7,gum,8)
for s in (-1,1):
    rod((8*s,-130,75),(9*s,-131,82),1.65,.18,bone)
    for y,z in [(-121,77),(-116,78),(-111,79)]:
        rod((9*s,y,z),(9*s,y-1,z+4),1.6,.15,bone)
part('jaw')

for s,key in [(-1,'earL'),(1,'earR')]:
    contour = [(6,111),(23,109),(28,121)]
    contour += [(23,124),(28,126),(28,131),(23,129),(21,133)] if s==1 else [(28,140),(19,134)]
    contour += [(12,127)]
    def edge(x,z):
        return Vector((s*x,-91+.35*(z-111)+.14*(x-16),z))
    center = edge(19,120)
    for i,pt in enumerate(contour):
        a,b = edge(*contour[i-1]),edge(*pt)
        u,v = a.lerp(center,.32),b.lerp(center,.32)
        u.y -= 2
        v.y -= 2
        patch([a,b,v,u],bark)
        patch([u,v,center],'76413b')
        patch([a,b,center+Vector((0,8,0))],coal)
    part(key)

for key,points in legs.items():
    fore = key.startswith('fore')
    s = -1 if key.endswith('L') else 1
    a,b,c = points[:3]
    oval(a,(16,21,24) if fore else (16,22,22),bark,10)
    rod(a,b,18 if fore else 20,10 if fore else 13,bark,9)
    oval(a.lerp(b,.55),(14,17,19),peat,9)
    lock(a+Vector((10*s,0,1)),b+Vector((9*s,13,-5)),9,11,bark)
    lock(a+Vector((13*s,-8,-4)),b+Vector((11*s,1,6)),5,7,umber)
    lock(a+Vector((12*s,-10,-6)),a.lerp(b,.72)+Vector((15*s,2,0)),4,4,rust)
    oval(b,(11,12,12),peat,8)
    part(key+'Upper')
    rod(b,c,10.5,6.6,peat,8)
    rod(b.lerp(c,.43),c,8.9,6.9,coal,8)
    lock(b,c+Vector((2*s,11,8)),8,8,bark)
    oval(c,(7,8,8),coal,8)
    part(key+'Lower')
    if not fore:
        rod(c,points[-1],6.9,6,coal,8)
        part(key+'Hock')
    x,y,z = points[-1]
    loft([(1,10,10,x,y-3),(7,12,14,x,y-5),(13,8,9,x,y),(18,6,6,x,y)],
         [ink,coal,coal],9)
    for i in (-1,0,1):
        tx,ty = x+i*7,y-16+abs(i)*3
        loft([(0,4.7,6,tx,ty),(5,5,8,tx,ty),(10,4,5,tx,ty+2),(12,2,3,tx,ty+4)],
             [ink,bark,peat],7)
        rod((tx,ty-5,5),(tx+i,ty-11,1),2.6,.25,'9a795d',5)
    part(key+'Paw')

pelt([(56,90,10,11),(75,90,14,15),(91,78,16,19),(105,65,13,16)], [coal,bark,peat])
for s in (-1,1):
    lock((6*s,72,93),(18*s,108,74),9,11,bark)
    lock((4*s,72,84),(12*s,94,49),9,10,umber)
part('tail')
pelt([(93,73,11,12),(107,62,15,19),(122,48,17,22),(138,39,14,16),(151,35,9,10),(164,37,1,2)],
     [peat,peat,bark,coal,ink])
for s in (-1,1):
    lock((8*s,107,61),(19*s,142,36),9,11,bark)
    lock((5*s,115,46),(12*s,141,16),8,10,coal)
lock((0,107,72),(0,146,52),12,8,umber)
part('tip')

def accent(clip,t):
    wave = sin(t*tau)
    if clip=='Idle':
        twitch = (.5+.5*cos(tau*(t-.33)))**18
        return dict(earR=(23*twitch,0,18*twitch),earL=(4*wave,-4*wave,0),
                    head=(2*wave,0,-4*wave),tip=(-4*wave,0,9*sin(t*tau-.7)))
    if clip=='Run':
        return dict(earL=(-18+7*wave,0,-8),earR=(-16+6*wave,0,8),tip=(8*wave,0,0))
    if clip=='Bite':
        attack = sin(t*tau*.5)**2
        return dict(earL=(-20*attack,-18*attack,0),earR=(-17*attack,20*attack,0),
                    head=(0,-13*attack,0),tail=(12*attack,0,0))
    return {}
