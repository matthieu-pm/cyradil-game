"""Deepbell Mine. Box bottoms in centimetres, +Y north, +Z up."""
import math
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent/'Dungeon'))
import kit
from kit import box, model, rand, pick, sides

out = here.parents[1]/'Content/Voxels/Mines'
basalt = '35374b 414158 494961 4b4c65 3e4056 525068'.split()
shale = '64627a 77728b 686982 565972 61617c 737089'.split()
wood = '824033 9f5035 b95f39 95472e 793934'.split()
dark, iron, steel, bright = '252535', '384252', '688598', 'b5d3d5'
bark, heart, brass, honey = '522c2a', 'd98042', 'c28542', 'ffd686'
ores = {
    'Coal': ('181829','343043','656883'),
    'Silver': ('677894','b9d1db','f5f4ed'),
    'Gold': ('d47526','ffba28','fff39a'),
    'Diamond': ('156aa7','1ed2ec','b4fff7'),
}


def ground(style):
    box(0,0,-80,600,600,68,basalt[0])
    for j in range(6):
        x = -300
        while x < 300:
            w = min(pick([100,150,200]),300-x)
            y = j*100-250
            c = pick(basalt if style != 'Chalk' else shale)
            box(x+w/2,y,-12,w-1,99,12,c)
            for _ in range(rand(1,3)):
                box(rand(x+15,x+w-15),y+rand(-40,40),0,rand(6,23),rand(4,9),1,pick(basalt+shale))
            x += w
    if style == 'Gravel':
        for s in sides:
            for _ in range(22):
                u = rand(5,18)
                box(rand(100,204)*s,rand(-268,268),0,u,u,rand(3,9),pick(shale))


def cliff(style):
    box(0,6,0,440,68,280,basalt[0])
    for j in range(5):
        x = -220
        while x < 220:
            w = min(pick([60,80,100,120]),220-x)
            h = 60 if j < 4 else rand(3,8)*15
            tint = shale if (style=='Slate' or j==4 or (style=='Banded' and j==2)) else basalt
            d = rand(30,40)
            box(x+w/2,-d/2,j*60,w-.6,d,h-.5,pick(tint))
            if w >= 40:
                for _ in range(rand(1,3)):
                    box(rand(x+12,x+w-12),-d,60*j+rand(5,min(44,h-8)),rand(6,23),2,5,pick(tint))
            if j == 4:
                box(x+w/2,20,240,w-.6,40,h,pick(tint))
            x += w


def pier():
    for i in range(6):
        box(0,0,i*54,80,80,53,pick(shale if i in (0,5) else basalt))
    for z in (35,268):
        box(0,0,z,82,82,14,iron)
        box(0,0,z+4,84,84,4,brass)


def post(x,y,h):
    box(x,y,0,34,34,h,bark)
    for s in sides:
        for i in range(3):
            box(x+(i-1)*10,y+s*17,0,9,3,h,pick(wood))
    for z in (0,32,h-38):
        box(x,y,z,42,42,18,iron)
        for s in sides:
            box(x,y+s*22,z+6,7,3,7,brass)
    for i in range(4):
        box(x+rand(-12,12),y-19,rand(52,h-65),4,2,rand(8,24),heart)


def arch():
    for s in sides:
        post(s*188,0,278)
        for i in range(5):
            box(s*(164-i*12),0,220+i*12,18,26,18,pick(wood))
    box(0,0,278,440,44,31,wood[1])
    box(0,0,309,440,48,9,heart)
    for x in (-188,0,188):
        box(x,0,276,50,48,44,iron)
        for s in sides:
            for k in range(-2,3):
                box(x,s*25,294+k*7,7*(5-abs(k)*2),3,7,honey if k==0 else brass)


def lamp():
    box(0,0,0,35,35,8,iron)
    for s in sides:
        for t in sides:
            box(s*14,t*14,8,4,4,36,brass)
        box(s*9,0,49,4,5,13,iron)
    box(0,0,43,35,35,6,iron)
    box(0,0,49,21,21,4,brass)
    box(0,0,61,22,5,4,iron)


def vein(palette):
    for x,z,w,h in [(-52,0,66,74),(8,0,78,111),(66,0,47,51),(-34,69,55,64),(21,94,44,53)]:
        depth = rand(34,58)
        box(x,12-depth/2,z,w,depth,h,pick(basalt))
        for i in range(6):
            box(x+rand(-14,14),8-depth,z+rand(6,h-9),rand(7,18),10,rand(6,14),pick(palette[:2]))
    for x,z,size in [(-43,44,8),(9,81,12),(55,23,6)]:
        for i in range(-2,3):
            w = (5-abs(i)*2)*size
            box(x,-30,z+i*size,w,68,size,palette[1])
            box(x-w/2+size/2,-65,z+i*size,size,3,size,palette[2])
    for _ in range(14):
        w = rand(6,16)
        box(rand(-92,92),rand(-71,-49),0,w,w,w,pick(palette))


def fragment(p):
    for x,y,h in [(0,0,24),(-12,-7,11),(9,-8,15)]:
        box(x,y,0,13,13,h,p[0])
        box(x-3,y-3,3,9,9,h,p[1])
        box(x,y,h,9,9,5,p[2])


def track_arm(angle,start,end):
    def beam(x,y,z,w,d,h,c):
        if angle==0: box(x,y,z,w,d,h,c)
        if angle==1: box(y,-x,z,d,w,h,c)
        if angle==2: box(-x,-y,z,w,d,h,c)
        if angle==3: box(-y,x,z,d,w,h,c)
    for y in range(start+25,end,50):
        beam(0,y,1,146,21,6,pick(wood))
        for s in sides:
            beam(60*s,y,7,6,6,4,steel)
    for s in sides:
        beam(s*48,(start+end)/2,7,11,end-start,6,iron)
        beam(s*48,(start+end)/2,13,12,end-start,2,bright)


def track(kind):
    if kind=='Straight':
        track_arm(0,-300,300)
    elif kind=='Stop':
        track_arm(0,-125,300)
        for s in sides:
            box(s*48,-111,12,22,23,57,iron)
        box(0,-111,46,149,25,26,wood[2])
        for x in range(-60,61,30):
            box(x,-98,46,13,3,26,honey)
    elif kind=='Bend':
        for i in range(10):
            a = (i+.5)*math.pi/20
            for j in range(-6,7):
                x,y = (300+j*11)*math.cos(a),(300+j*11)*math.sin(a)
                box(300-x,300-y,1,15,15,6,wood[i%4])
        for r in (252,348):
            for i in range(48):
                a = (i+.5)*math.pi/96
                x,y = 300-r*math.cos(a),300-r*math.sin(a)
                w,d = min(2*(300-x),13),min(2*(300-y),13)
                box(x,y,7,w,d,6,iron)
                box(x,y,13,w,d,2,bright)
    else:
        for a in range(3 if kind=='Switch' else 4):
            track_arm(a,100,300)
        for i in range(-5,6):
            w = min(200,20*(15-abs(i)*2))
            box(0,i*18,1,w,18,10,iron)
            box(0,i*18,11,w-10,17,3,pick(wood))
            for s in sides:
                box(s*(w/2-9),i*18,14,7,7,2,brass)
        box(0,0,14,44,44,2,steel)
        box(0,0,16,22,22,2,honey)


def cart():
    box(0,0,28,112,146,12,dark)
    for s in sides:
        for t in sides:
            x,y = s*48,t*48
            box(x,y,0,16,24,40,dark)
            box(x,y,8,16,40,24,dark)
            box(x+s*9,y,10,4,20,20,steel)
            box(x+s*13,y,16,5,8,8,brass)
        for i in range(4):
            box(s*(51+3*i),0,39+17*i,9,148+i*6,17,steel if i==3 else iron)
            box(0,s*(69+3*i),39+17*i,104+i*6,10,17,steel if i==3 else iron)
        for t in sides:
            box(s*59,t*58,37,8,14,71,bark)
            for z in (44,92):
                box(s*64,t*58,z,4,7,7,honey)
        box(0,s*79,58,40,6,33,brass)
        box(0,s*83,65,21,4,18,honey)


def pickaxe():
    box(0,0,-27,7,7,76,wood[2])
    for z in (-25,-16,28,39):
        box(0,0,z,9,9,5,brass)
    box(0,0,37,13,42,13,steel)
    for s in sides:
        for i in range(3):
            box(0,s*(23+i*6),34-i*5,10-i*2,8,12-i*2,bright if i==2 else steel)


def crate(x,y,z):
    box(x,y,z,63,63,62,bark)
    for i in range(-2,3):
        box(x+i*12,y,z+62,11,62,3,pick(wood))
        for s in sides:
            box(x+i*12,y+32*s,z+1,11,3,60,pick(wood))
            box(x+32*s,y+i*12,z+1,3,11,60,pick(wood))
    for h in (0,53):
        box(x,y,z+h,70,70,9,iron)
        for s in sides:
            box(x+26*s,y-36,z+h+2,5,3,5,brass)


def bench():
    for s in sides:
        for t in sides:
            box(s*69,t*26,0,15,15,80,wood[1])
            box(s*69,t*26,0,17,17,13,iron)
        box(0,s*26,40,150,8,12,bark)
    for k in range(-2,3):
        box(0,16*k,80,185,15,11,pick(wood))
    for x,y in [(-62,4),(12,-9),(44,13)]:
        for k in range(3):
            box(x+k*7,y,91,6,32,8,ores['Gold'][k])
    box(-18,10,91,28,23,1,'efe0b8')


def rubble(tall):
    for _ in range(26):
        x,y = rand(-64,64),rand(-18,18)
        w = rand(9,35)
        box(x,y,0,w,w,rand(6,24)+int((70-abs(x))*.8)*tall,pick(shale+basalt))


def fungus():
    for x,y,h,w in [(-29,4,46,33),(6,12,71,41),(23,-11,32,22),(-9,-12,21,17)]:
        box(x,y,0,8,8,h,'84b7b1')
        box(x,y,h-8,w,w,8,'59f4d0')
        box(x,y,h,w-5,w-5,8,'258d91')
        box(x,y,h+8,w-15,w-15,4,'56b5aa')


def fence():
    for x in (-90,90):
        post(x,0,122)
    for z in (32,72):
        box(0,0,z,175,15,21,pick(wood))


def hoist():
    for s in sides:
        post(s*66,0,180)
        box(s*52,0,86,8,66,64,iron)
        box(s*52,0,96,10,76,44,steel)
    box(0,0,180,185,44,21,wood[1])
    box(0,0,111,203,13,13,brass)
    for i in range(-6,7):
        box(i*7,0,93,6,50,50,pick([heart,brass,honey]))
    box(96,0,69,10,12,53,iron)
    box(108,0,69,22,12,12,heart)
    box(-14,-24,24,7,7,81,brass)
    for x,z,w,h in [(-14,18,14,14),(-6,8,20,8),(6,12,7,12)]:
        box(x,-24,z,w,8,h,steel)


def barricade():
    for s in sides:
        post(105*s,0,196)
    for j in range(6):
        box(0,0,j*32,197,17,28,pick(wood))
    for j in range(-5,6):
        box(j*16,-12,91+j*15,23,9,24,heart)
        box(-j*16,-23,91+j*15,23,9,24,bark)
    box(0,-30,65,58,8,58,'ae3929')
    for j,row in enumerate(('10101','11111','01010','11011','11111','01110')):
        for i,pixel in enumerate(row):
            if pixel=='1': box((i-2)*8,-35,70+j*8,8,3,8,honey)


def kegs():
    for x in (-37,37):
        for j,w in enumerate((54,62,68,68,68,62,54)):
            box(x,0,12*j,w,w,12,pick(wood))
        for z in (14,58):
            box(x,0,z,68,68,11,iron)
            for s in sides: box(x+24*s,-35,z+3,4,3,4,brass)
        box(x+13,11,84,11,11,4,bark)


def crystals():
    rubble(False)
    for x,y,h,w in [(-42,2,72,18),(-18,10,132,22),(10,6,95,24),(31,-9,55,14),(1,-18,56,14)]:
        box(x,y,10,w,w,h,'4061aa')
        box(x-w/4,y-w/2,15,w/2,3,h-6,'53c6ea')
        for i,c in enumerate(('57def2','aefbff','f1ffff')):
            size = w-4*i
            box(x,y,h+10+i*6,size,size,6,c)


def build():
    for style in ('Chalk','Dust','Gravel'):
        model('Floor'+style,ground,style)
    for style in ('Slate','Banded','Basalt'):
        model('Wall'+style,cliff,style)
    for kind in ('Straight','Bend','Stop','Switch','Cross'):
        model('Rail'+kind,track,kind)
    for name,palette in ores.items():
        model(name+'Vein',vein,palette)
        model(name+'Shard',fragment,palette)
    model('Hoist',hoist)
    model('Barricade',barricade)
    model('Kegs',kegs)
    model('Crystals',crystals)
    model('Pier',pier)
    model('Gantry',arch)
    model('Fence',fence)
    model('Post',post,0,0,280)
    model('Lantern',lamp)
    model('Flame',box,0,0,8,26,26,35,'ffcb63')
    model('Cart',cart)
    model('Pickaxe',pickaxe)
    model('Crate',crate,0,0,0)
    model('AssayBench',bench)
    model('Scree',rubble,False)
    model('Rockfall',rubble,True)
    model('Glowcaps',fungus)


if __name__ == '__main__':
    build()
    kit.export_meshes(out)
    print(len(kit.models),'mine models')
