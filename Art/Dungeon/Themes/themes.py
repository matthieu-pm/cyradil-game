"""Interchangeable dungeon pieces. Units and pivots follow the vault kit."""
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import kit
from kit import box, model, pick, rand, sides

out = kit.out/'Themes'
palettes = {
    # masonry, shadow, trim, accent, metal, light, inlay
    'Desert': 'ca7249 db8952 eba360 ffbb70 a5563e ffd38b 127c87 f8ac37 ffe080 56e7cd',
    'Forest': '395c56 537461 637c58 768c5d 263e42 adbf76 285345 c78335 baff6c ebd66a',
    'Mountain': '455677 526b88 67869f 7991ab 263659 e5faff ad293a 904129 ffa842 89eafa',
    'Mine': '36364d 48425b 554e68 605874 242336 b77b54 713b2b 46516a ff9631 62efff',
    'Tomb': '393450 4c4262 564970 695575 211d39 b6a0ad 4c1e49 c38a4c 50fff1 63dfc9',
}
marks = {
    'Desert': ('...#...', '.#...#.', '..###..', '#.###.#', '..###..', '.#...#.', '...#...'),
    'Forest': ('...#...', '..###..', '.#####.', '###.###', '.#####.', '..###..', '...#...'),
    'Mountain': ('...#...', '..#.#..', '.#...#.', '#..#..#', '..#.#..', '.#...#.', '#######'),
    'Mine': ('..###..', '.#...#.', '#..#..#', '.#.#.#.', '..###..', '...#...', '...#...'),
    'Tomb': ('.#####.', '#######', '#..#..#', '#..#..#', '.##.##.', '..###..', '..#.#..'),
}
bark = '442a2d 623933 754033 965435'.split()
leaves = '184740 226049 38814b 699b3b 91bd46'.split()
snow = 'bfdff4 d4eafa e8f8ff'.split()


def emblem(y,z,size,flat=False):
    for j,row in enumerate(marks[theme]):
        for i,v in enumerate(row):
            if v!='#': continue
            x = (i-3)*size
            if flat: box(x,(3-j)*size,z,size,size,1,inlay)
            else: box(x,y,z+(3-j)*size,size,4,size,inlay)


def floor(style):
    box(0,0,-38,150,150,30,dark)
    if style==2:
        box(0,0,-8,149,149,8,accent)
        for s in sides:
            for a,b in [(1,0),(0,1)]:
                box(a*s*67,b*s*67,0,5+131*b,5+131*a,1,metal)
        emblem(0,0,13,True)
        return
    for j in range(3):
        for i in range(2):
            x,y = i*75-37.5,j*50-50
            box(x,y,-8,74,49,8,pick(stone))
    colors = stone
    if style:
        colors = {'Mountain':snow,'Forest':leaves,'Desert':['edaa65','ffbf71','f7b76a'],
                  'Mine':[dark,stone[0]],'Tomb':[dark,stone[1]]}[theme]
        for j in range(5):
            box(0,60-j*20,0,rand(7,14)*10,20,1,pick(colors))
    for _ in range(13):
        box(rand(-63,63),rand(-67,67),style,rand(4,17),rand(3,8),1,pick(colors))


def foliage(x,y,z,n):
    for i in range(n):
        x += pick([-5,5])
        box(x,y,z-i*13,7,8,15,leaves[0])
        box(x+(-1)**i*8,y-5,z-i*13,21,15,10,pick(leaves))


def ice(x,y,z):
    for i in range(3):
        box(x,y,z-15*(i+1),17-i*6,17-i*6,16,snow[i])


def wall(style):
    box(0,4,0,299,32,296,dark)
    for j in range(8):
        x = -150
        while x<150:
            w = min(150-x, pick([30,60,90]) if theme=='Mine' else (30 if j%2 and x==-150 else 60))
            d = rand(19,31 if theme=='Mine' else 22)
            box(x+w/2,-d/2,j*37,w-1,d,36,pick(stone))
            box(x+w/2,21,j*37,w-1,8,36,pick(stone[:3]))
            if w>=60:
                box(x+rand(12,w-12),-d,j*37+rand(5,26),rand(7,21),2,5,pick(stone))
            x += w
    for z in (0,296): box(0,0,z,300,54,24,trim if theme!='Mine' else accent)
    if theme=='Desert':
        for z in (28,261):
            box(0,-25,z,300,8,28,accent)
            for x in range(-135,150,30):
                box(x,-30,z+8,12,4,12,metal)
        for i in range(5):
            for j in range(3): box(i*60-120,0,320+j*11,46-j*13,40,11,stone[2])
    if theme=='Forest':
        for i in range(10):
            x = i*30-135
            box(x,0,320,30,62,rand(7,27),pick(leaves))
            if abs(x)>65 or not style: foliage(x,-32,320,rand(3,15))
    if theme=='Mountain':
        for i in range(10):
            x = i*30-135
            box(x,0,320,30,66,rand(8,28),pick(snow))
            if rand(0,1): ice(x,-32,321)
        for z in (31,256): box(0,-24,z,300,8,19,accent)
    if theme=='Mine':
        for s in sides:
            box(s*125,-28,0,32,40,298,pick(bark))
            for z in (25,244): box(s*125,-28,z,39,45,19,metal)
            for i in range(5): box(s*(105-i*12),-33,218+i*16,24,24,25,trim)
        box(0,-31,289,300,47,30,accent)
    if theme=='Tomb':
        for s in sides:
            for z in (40,146):
                box(s*91,-24,z,81,8,92,dark)
                box(s*91,-34,z,84,26,10,trim)
                for k in (-1,1):
                    skull(s*91+k*18,-39,z+10)
    if style==1:
        box(0,-35,115,98,8,172,accent)
        box(0,-36,279,129,14,12,metal)
        for s in sides:
            box(45*s,-40,114,6,4,171,metal)
            for i in range(4): box(s*(6+i*12),-35,85+i*8,12,8,31-i*8,accent)
        emblem(-41,188,11)
    if style==2:
        for i in range(-2,3):
            h = rand(4,9)*13
            box(i*47,-33,0,46,rand(43,74),h,pick(stone))
            box(i*47,-34,h,47,64,10,trim)


def pillar(x=0,h=330):
    if theme in ('Forest','Mine'):
        box(x,0,0,50,50,h,bark[0])
        for s in sides:
            for i in range(-2,3):
                box(x+i*10,s*25,0,10,rand(4,10),h,pick(bark))
                box(x+s*25,i*10,0,rand(4,10),10,h,pick(bark))
        if theme=='Forest':
            for i in range(6): foliage(x+rand(-27,27),-32,h,rand(3,9))
    else:
        for i in range(10): box(x,0,i*h/10,51,51,h/10-1,pick(stone))
        for s in sides: box(x+s*18,-26,45,6,5,h-90,trim)
    for z,w,c in [(0,72,trim),(25,65,metal),(h-68,65,accent),(h-43,70,metal),(h-21,78,trim)]:
        box(x,0,z,w,w,21,c)


def arch():
    for s in sides:
        for i in range(8):
            box(125*s,0,32*i,48,60,32,pick(bark if theme in ('Forest','Mine') else stone))
        for z in (0,32,215):
            box(125*s,0,z,50,71,26,metal if z==32 else trim)
        for i in range(4):
            box(s*(114-10*i),0,241+i*13,50,66,13,accent)
    box(0,0,293,300,68,31,trim)
    box(0,0,324,300,75,14,metal)
    if theme=='Desert':
        for i in range(4): box(0,0,338+i*14,264-45*i,63,14,stone[2])
        for s in sides:
            for i in range(6): box((45+i*16)*s,-39,327+i*6,16,10,16,accent)
    if theme=='Forest':
        for i in range(10):
            x = i*30-135
            box(x,0,338,30,92,rand(23,65),pick(leaves))
            foliage(x,-43,339,rand(3,6))
    if theme=='Mountain':
        for i in range(4): box(0,0,338+i*17,300-i*64,90-i*9,17,pick(snow))
        for x in (-133,-105,105,133): ice(x,-42,344)
    if theme=='Mine':
        for x in (-125,125):
            box(x,0,290,46,79,64,metal)
            for z in (300,333): box(x,-40,z,9,6,9,trim)
    if theme=='Tomb':
        for i in range(-3,4):
            box(i*40,0,338,34,40,95-abs(i)*24,stone[0])
            box(i*40,0,433-abs(i)*24,34,40,7,metal)
    box(0,-43,267,88,22,93,metal)
    box(0,-56,272,78,8,83,accent)
    emblem(-62,307,9)


def span(stairs):
    for i in range(10):
        y = i*30-135
        top = (i+1)*12 if stairs else 0
        box(0,y,-42,300,29.8,top+42,pick(bark if theme in ('Forest','Mine') else stone))
        for s in sides:
            box(134*s,y,top,32,30,9,trim)
            box(104*s,y,top,9,30,1,metal)
        if stairs: box(0,y-15,top-6,205,4,6,trim)
        if theme=='Mine' and not stairs:
            for s in sides: box(48*s,y,0,11,30,6,'8295ae')


def rail():
    for i in range(6):
        x = 50*i-125
        box(x,0,0,15,18,85,accent)
        box(x,0,52,24,24,12,metal)
    box(0,0,82,300,28,13,trim)
    box(0,0,20,300,18,10,metal)


def foundation():
    box(0,0,-1030,286,286,1030,dark)
    for s in sides:
        for i in range(-2,3):
            for a,b in [(1,0),(0,1)]:
                x,y = i*60*a+s*144*b,i*60*b+s*144*a
                h = rand(6,14)*45
                box(x,y,-h,59*a+12*b,59*b+12*a,h,pick([dark,stone[0]]))
                box(x,y,-54,59*a+18*b,59*b+18*a,48,pick(stone[:2]))


def rim():
    for s in sides:
        for i in range(-2,3):
            x = i*60
            for a,b in [(1,0),(0,1)]:
                box(a*x+s*b*157,b*x+s*a*157,0,22+37*a,22+37*b,5,metal)
                for j in range(6):
                    box(a*x+s*b*164,b*x+s*a*164,-50*(j+1),28+31*a,28+31*b,49,pick(stone[:2]))


def beacon():
    for z,w,h,c in [(0,68,15,trim),(15,52,9,metal),(24,38,61,accent),(85,55,12,metal),(97,64,8,trim)]:
        box(0,0,z,w,w,h,c)
    for s in sides:
        for t in sides: box(s*26,t*26,105,7,7,47,metal)
    if theme in ('Mine','Mountain'):
        for i in range(3): box(0,0,152+i*10,65-17*i,65-17*i,10,metal if i!=1 else trim)


def glow():
    box(0,0,105,32,32,42,fire)
    if theme not in ('Mine','Mountain'):
        for i in range(7): box(rand(-14,14),rand(-14,14),114,11,11,rand(30,60),fire)
        for i in range(9): box(rand(-24,24),rand(-24,24),rand(172,226),4,4,5,fire)


def palm():
    for i in range(12):
        box(0,0,i*20,34,34,20,pick(bark))
        box(0,0,i*20+15,41,41,5,trim)
    for s in sides:
        for t in sides:
            for a,b in [(1,0),(0,1),(1,1)]:
                for i in range(6):
                    r = (i+1)*(14 if a==b else 20)
                    box(s*r*a,t*r*b,240+18*i-5*i*i+(a==b)*28,33,33,24,pick(leaves))
            box(s*17,t*17,205,20,20,29,'a03924')


def obelisk():
    for i in range(3): box(0,0,i*18,108-i*15,108-i*15,18,stone[i])
    for i in range(5):
        w = 68-i*6
        box(0,0,54+i*39,w,w,39,accent)
        for j in range(3):
            box(0,-w/2,60+i*39+j*10,rand(1,4)*6,4,5,metal)
    for i in range(5): box(0,0,249+i*10,45-i*9,45-i*9,10,metal)


def cactus():
    for x,z,h in [(0,0,145),(-38,53,55),(38,69,55)]:
        box(x,0,z,29,30,h,'317957')
        for s in sides: box(x+9*s,-15,z,5,6,h,'73b448')
        box(x,0,z+h,19,19,8,'d03e47')
        if x: box(x/2,0,z,38,26,21,'438457')


def grove():
    for i in range(3):
        x,y = [(0,0),(-30,20),(32,13)][i]
        for j in range(12):
            box(x,y,j*24,42,45,24,pick(bark))
        for j in range(12):
            box(x+rand(-66,66),y+rand(-65,65),rand(241,310),rand(58,98),82,rand(46,102),pick(leaves))
    for i in range(8): foliage(rand(-75,75),-70,267,rand(4,13))
    for s in sides:
        for i in range(5): box(s*(28+i*12),-18-i*9,0,28,38,105-i*21,pick(bark))


def mushrooms():
    for x,y,h in [(0,22,96),(-31,-5,59),(26,-32,41)]:
        box(x,y,0,17,17,h,'edd8ab')
        for i in range(3):
            w = h*.7-i*8
            box(x,y,h+i*9,w,w,9,['ff9950','db4431','aa2634'][i])
        for s in sides: box(x+s*h*.2,y,h+16,7,9,4,'fff5bd')


def fern():
    for _ in range(12):
        x,y = rand(-12,12),rand(-12,12)
        for i in range(5): box(x*i,y*i,i*(12-i),13,14,13,pick(leaves))
        box(x*4,y*4,45,7,7,11,pick(['ffd158','ffa735','fff1c8']))


def fir():
    box(0,0,0,39,39,270,bark[1])
    for i in range(5):
        w = 181-i*31
        z = 67+i*54
        box(0,0,z,w,w,37,'1e4a4b')
        box(0,0,z+37,w-15,w-15,22,pick(snow))
        for j in range(6): box((j-2.5)*w/6,-w/2,z+20,w/6,14,rand(18,34),pick(snow))
    box(0,0,337,23,23,23,trim)


def cairn():
    for i in range(6):
        w = 110-15*i
        box(rand(-8,8),0,i*26,w,w*.86,26,pick(stone))
    box(0,0,156,35,29,12,trim)
    box(0,0,86,67,72,14,accent)
    box(10,-36,38,19,6,60,accent)


def crystals():
    for x,y,h,w in [(0,18,150,44),(-36,-12,74,31),(28,-27,94,32),(48,22,50,21)]:
        box(x,y,0,w,w,h,'2b96be')
        box(x-w/4,y-w/2,0,w/3,4,h,'67e9fb')
        for j in range(3): box(x,y,h+j*w/3,w-j*w/3,w-j*w/3,w/3,pick(['affbff','79ddff']))


def vein():
    for x,y,w,h in [(-34,4,50,78),(4,18,57,127),(39,7,48,91),(6,-21,56,60)]:
        box(x,y,0,w,w,h,pick(stone))
        for _ in range(8):
            box(x+rand(-18,18),y-w/2,rand(6,h-14),rand(7,18),6,9,pick(['db6c24','ffae25','ffdd68']))
        for i in range(3):
            box(x,y,h+i*9,28-i*7,28-i*7,9,['c36222','ffa72b','ffed9c'][i])


def hoist():
    for s in sides:
        box(s*55,0,0,24,44,220,accent)
        box(s*55,0,0,38,62,20,metal)
        box(s*55,0,155,32,55,18,metal)
    box(0,0,220,162,50,25,trim)
    box(0,0,132,167,18,17,metal)
    for i in range(13):
        w = 75 if i in (0,12) else 55
        box(i*6-36,0,140-w/2,5.8,w,w,metal if w==75 else 'd39a55')
    box(0,-31,47,7,7,95,trim)
    box(0,-31,27,11,11,24,metal)
    box(8,-31,27,23,11,9,metal)
    box(18,-31,27,8,11,16,metal)


def crate():
    for i in range(5):
        box(0,0,i*17,90,90,16,pick(bark))
        for s in sides: box(i*16-32,s*46,i*16,20,6,20,trim)
    for s in sides:
        for t in sides: box(s*42,t*42,0,9,9,87,trim)
    for z in (0,74): box(0,0,z,96,96,12,metal)


def skull(x,y,z):
    box(x,y,z+6,30,26,24,kit.bone)
    for s in sides:
        box(x+7*s,y-14,z+14,8,5,9,dark)
        box(x+5*s,y-6,z,7,10,8,kit.bone)


def sarcophagus():
    for z,w,d,h,c in [(0,116,172,18,trim),(18,100,154,66,stone[0]),(84,112,166,12,metal),(96,117,174,16,trim)]:
        box(0,0,z,w,d,h,c)
    for y in (-52,0,52): box(0,y,18,104,13,66,metal)
    box(0,0,112,32,80,11,stone[3])
    skull(0,49,112)
    for s in sides: box(19*s,0,112,11,60,15,metal)


def effigy():
    box(0,0,0,100,85,32,trim)
    for i in range(6):
        box(0,0,32+i*26,83-i*5,62-i*3,26,stone[0])
    box(0,0,188,78,66,75,accent)
    skull(0,-33,205)
    for s in sides:
        box(s*44,0,94,26,60,96,stone[1])
        box(s*34,-35,96,26,58,24,metal)
        box(s*22,-37,193,10,10,54,metal)
    box(0,-62,43,12,12,112,trim)
    box(0,-62,124,77,14,14,metal)


def candles():
    for _ in range(12):
        x,y,h = rand(-39,39),rand(-39,39),rand(1,6)*10
        box(x,y,0,12,12,h,kit.bone)
        box(x,y,h,5,5,10,fire)


props = {
    'Desert': (palm,obelisk,cactus),
    'Forest': (grove,mushrooms,fern),
    'Mountain': (fir,crystals,cairn),
    'Mine': (hoist,vein,crate),
    'Tomb': (effigy,sarcophagus,candles),
}


def build():
    global theme, stone, dark, trim, accent, metal, fire, inlay
    for theme,colors in palettes.items():
        stone = colors.split()[:4]
        dark,trim,accent,metal,fire,inlay = colors.split()[4:]
        for i in range(3):
            model(theme+'Floor'+str(i),floor,i)
            model(theme+'Wall'+str(i),wall,i)
            model(theme+'Prop'+str(i),props[theme][i])
        for name,fn in [('Pier',pillar),('Arch',arch),('Rail',rail),('Beacon',beacon),('Glow',glow)]:
            model(theme+name,fn)
        model(theme+'Foundation',foundation)
        model(theme+'PitRim',rim)
        model(theme+'Stairs',span,True)
        model(theme+'Bridge',span,False)


if __name__=='__main__':
    build()
    kit.export_meshes(out)
