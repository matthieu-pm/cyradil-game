"""Modular buildings for Briarwell. Origins are the thresholds, in centimetres."""
from blocks import box, mesh, pick, rand, oak, iron, brass, gold, teal, crest

accents = ['9c3943','398074','b65633','668148','416892','cc8d37','7f9d56','79517d']
roofs = [['98462f','b85a35','b15431'],['34545d','3c6269','45717a'],
         ['65506a','735974','544459'],['6f733b','7b813d','626c3f']]
plaster = ['e8cc9c','d6bea0','d9aa76','e7d6ac']
dark = '492e29'
stone = ['a7a08a','888079','c3b199']
# Wheat, loaf, flask, pick, hammer, tree, saw, gem, needle, mug, bow, fish, star, scales, book.
signs = [
    '0001000 0101010 0011100 0101010 0011100 0001000 0001000',
    '0000000 0000000 0111110 1101011 1010111 1111111 0111110',
    '0011100 0010100 0010100 0100010 1111111 1111111 0111110',
    '0011100 0000110 0001111 0010101 0100001 1000000 0000000',
    '0001100 0011110 0001111 0010110 0100000 1000000 0000000',
    '0001000 0011100 0111110 0011100 0111110 1111111 0001000',
    '0000011 0000111 0001110 0011110 0110100 1100000 1100000',
    '0000000 0111110 1010101 1111111 0101010 0010100 0001000',
    '0000011 0000101 0000110 0001000 0010000 0100000 1000000',
    '0111000 1111100 1111111 1111101 1111111 1111100 0111000',
    '1100000 1010000 1001000 1111111 1001000 1010000 1100000',
    '0000000 0000000 0111101 1011110 1111111 0111101 0000000',
    '0001000 0101010 0011100 1111111 0011100 0101010 0001000',
    '0001000 1111111 0101010 1011101 1111111 0001000 0011100',
    '0000000 1100011 1110111 1110111 1110111 1101011 0001000'
]


def make(v):
    roof, window, lantern = v['roof'], v['window'], v['lantern']
    beam, chimney, barrel = v['beam'], v['chimney'], v['barrel']

    def part(name):
        return mesh(name,hidden=True)

    def shell(style,level):
        h=[300,310,427,565][level]
        w=[760,760,820,888][level]
        paint=accents[style]
        palette=roofs[(style+style//4)%4]
        box(0,330,h/2,w,660,h,plaster[style%4])
        for i in range(-5,6):
            for j in range(1+level//2):
                box(i*w/11,-12,24+j*46,w/11-2,33,45,pick(stone))
        for s in [-1,1]:
            for y in (0,330,660):
                box(s*w/2,y,h/2,36,39,h+4,dark)
            for x in (110,w/2-12):
                box(s*x,-24,h/2,23,36,h,dark)
            window(237*s,-36,166,level>0,not level)
            if level:
                v['planter'](s*242,-59,166,62)
            if level==3:
                window(s*232,-33,423,True)
            if level==2:
                beam((s*120,-25,294),(s*370,-25,402),19,dark)
            box(s*w/2,330,274,41,700,25,dark)
            for j in range(2):
                beam((s*w/2,30+j*330,50),(s*w/2,287+j*330,258),18,dark)
        for z in {275,h}:
            box(0,-25,z,w+54,52,32,dark)
        for i in range(-4,5):
            box(i*20,-18,116,19,45,230,paint if level else pick(oak))
        for z in (36,186):
            box(0,-46,z,176,11,14,iron)
        box(55,-57,110,15,12,22,gold)
        if level:
            lantern(-123,-73,193)
        else:
            beam((-115,-58,159),(104,-58,75),23,oak[2])
            v['rubble'](222,-131,20,104)
            v['ivy'](-216,-64,288,16)
        for i in range(12):
            box(0,330,h+12+24*i,w*(12-i)/12,660,25,plaster[style%4])
        roof(0,330,h+3,w,660,palette,0 if level else 2)
        box(0,-12,h+131,24,33,262,dark)
        window(0,-35,h+91,level>0,not level)
        chimney((1 if style%2 else -1)*239,198+style%3*118,h+156)
        if style%3==0 or level>=2:
            for s in [-1,1]:
                box(s*124,-135,122,16,19,246,dark)
                beam((s*124,-135,165),(s*69,-135,235),15,dark)
            for k in range(6):
                box(0,-28-k*26,276-k*7,312,30,18,pick(palette))
        if style%2:
            barrel(333,-131)
        if style>=4:
            for k in range(4):
                box(-333,-110,16+k*25,130-k*16,70,24,pick(oak))
        if level==3:
            box(0,-108,320,453,156,28,oak[2])
            for i in range(-6,7):
                box(i*36,-180,367,11,15,87,dark)
            box(0,-180,410,470,21,17,paint)
            for s in [-1,1]:
                lantern(s*342,-79,457)
        return part(f'Gable{style}_{level}')

    for style in range(8):
        for level in range(4):
            shell(style,level)
    for i,(a,b,_,_) in enumerate(v['highlands'].plots[23:]):
        obj=v['bpy'].data.objects[f'Gable{i%8}_0'].copy()
        obj.name=f'Ruins{i}'
        obj['preview']=True
        obj.location=(100*a,100*b-330,0)
        v['scene'].collection.objects.link(obj)
        obj.hide_render=False
        obj.hide_set(False)

    for k,icon in enumerate(signs,2):
        ink=accents[k%8]
        box(325,-126,289,16,244,16,dark)
        box(325,-225,214,124,19,123,brass)
        box(325,-238,215,110,12,108,teal)
        for j,row in enumerate(icon.split()):
            for i,c in enumerate(row):
                if c=='1':
                    box(325+(i-3)*13,-247,215+(3-j)*13,13,7,13,gold)
        for i in range(11):
            box(-291+i*19,-100,255,19,139,17,ink if i%2 else 'ffde9e')
            box(-291+i*19,-169,241,19,12,24,ink if i%2 else 'ffde9e')
        part(f'Shop{k}')
        box(0,0,45,215,91,90,dark)
        box(0,0,93,227,103,12,oak[2])
        for i in [-1,1]:
            box(i*96,-45,50,14,15,95,oak[2])
            box(i*96,-55,74,7,5,8,brass)
        if k==11:
            for i in range(-2,3):
                box(i*39,0,112,30,31,24,gold)
                box(i*39,0,128,31,32,8,'ffedc8')
                box(i*39+19,0,114,10,9,16,brass)
            barrel(0,85)
        elif k in (3,6):
            for i in range(5):
                box(0,10,117+36*i,169-i*15,99,35,pick(stone))
            box(0,-44,153,95,12,85,iron)
            for i in range(7):
                box(i*11-33,-55,142,11,14,rand(24,56),pick(['f25827','ffcc42']))
        elif k in (4,9,14):
            for i in range(5):
                x=i*38-76
                box(x,0,124,31,34,49,accents[(i+k)%8])
                box(x,0,155,15,16,20,gold)
                box(x-8,-18,136,9,4,13,'c6ffff')
        elif k in (7,8,5):
            for j in range(4):
                box(0,0,110+23*j,190-12*j,79,22,pick(oak if k!=5 else stone))
            beam((-81,-51,113),(63,-51,214),15,oak[0])
            box(57,-52,207,67,22,44,iron)
        elif k in (10,16,15):
            for j in range(3):
                box(0,0,105+j*70,208,75,11,oak[1])
                for i in range(10):
                    box(-90+20*i,0,137+j*70,18,53,rand(44,59),pick(accents))
        else:
            for i in range(7):
                box(i*27-81,0,116,26,69,32,{2:'e6ae4b',12:'a65c31',13:'75a9b5'}[k])
                if k==2:
                    box(i*27-81,0,157,8,9,88,'ffd76f')
        part(f'Bench{k}')

    for level in range(1,4):
        w,d=490+105*level,670+155*level
        box(0,-29,330,2*w,45,42,dark)
        for i in range(-5,6):
            box(i*104,-29,28,102,38,53,pick(stone))
        for s in (-1,1):
            for x in [103,226,w-22]:
                box(s*x,-38,169,26,32,352,dark)
                beam((s*x,-41,246),(s*(x-70),-42,322),14,oak[1])
            for i in range(3):
                box(s*140,-d+91+i*32,7,11,15,5,gold)
            for i in range(9):
                box(s*(w-1),-d*(i+.5)/9,95,49,d/9-3,32,pick(stone))
            for i in range(4):
                box(s*(w-2),-d*(i+.5)/4,80,54,51,160,dark)
                box(s*(w-2),-d*(i+.5)/4,163,63,61,17,brass)
            if level>=2:
                lantern(s*(w-316),-725,235)
                box(s*(w-161),-680,112,344,52,22,oak[2])
            if level==3:
                box(s*549,-56,209,111,12,168,teal)
                crest(s*549,-67,209,12)
        for i in range(5):
            for s in (-1,1):
                box(0,-d/2+s*17*i,6,22+26*(4-i),16,4,brass if i%2 else '368b87')
        for j in range(20):
            for i in range(6):
                box((i-2.5)*w/3,-(j+.5)*d/20,-7,w/3-2,d/20-1,14,pick(oak))
        box(0,-d/2,2,305,d-168,5,teal)
        for s in (-1,1):
            box(s*137,-d/2,5,8,d-195,3,brass)
            box(s*w,-d/2,52,38,d,104,pick(stone))
            box(s*(w+87)/2,0,182,w-85,51,364,'cbb48e')
            window(s*347,-32,204,True)
            lantern(s*172,-65,191)
            if level>1:
                box(s*(w-161),-680,52,322,35,104,dark)
                box(s*(w-317),-680,153,27,42,306,dark)
        box(0,-d,28,w*2,33,56,dark)
        box(0,-25,118,184,22,236,dark)
        for i in range(9):
            box(i*19-76,-46,112,18,21,224,pick(oak))
        for z in [36,189]:
            box(0,-61,z,171,13,16,iron)
        box(57,-71,99,14,12,23,gold)
        part(f'Room{level}')
    for i,c in enumerate(accents):
        box(0,0,25,212,116,50,dark)
        box(0,0,56,201,109,15,'e5cc98')
        box(-27,0,68,143,112,16,c)
        box(71,0,74,45,92,18,'fff1d2')
        for side in (-1,1):
            box(side*99,0,55,18,119,72,dark)
            box(-40+side*41,0,79,6,113,4,brass)
        part(f'Bed{i}')

    for x in [-496,496]:
        for y in [-160,350,770]:
            box(x,y,286,19,19,572,oak[0])
        for z in [111,301,497]:
            box(x,305,z,72,970,18,oak[2])
            beam((x,-157,z),(x,345,z+170),16,oak[1])
    part('Scaffold')
    for s in [-1,1]:
        box(s*327,-99,165,21,23,330,oak[1])
        lantern(s*327,-127,306)
        box(s*327,-117,211,95,17,122,teal)
        crest(s*327,-130,213,11)
    part('Restored')
    box(0,0,11,240,74,14,teal)
    box(0,0,21,166,67,7,'e5c27b')
    for i in range(7):
        box(-62+i*20,rand(-26,26),34,11,11,26,teal if i%2 else 'aa3f41')
    lantern(102,-12,43)
    part('Plan')
    for i in range(5):
        box(0,24*i,9,201,23,19,oak[i])
    for s in [-1,1]:
        box(s*104,51,22,18,121,43,iron)
        lantern(s*123,20,69)
    box(0,48,25,84,17,12,brass)
    beam((0,48,29),(0,91,29),10,gold)
    part('WingDoor')
    box(-654,-113,399,249,22,304,teal)
    crest(-654,-134,402,26)
    part('GuildStandard')
    manor(v,part)


def manor(v,part):
    limestone = ['d5be99','cbb492','cfb997','dcc6a6']
    trim, shadow, slate = 'f4dfb6','78614f',v['tile']
    sides = (-1,1)

    def lancet(x,y,z):
        box(x,y,z,128,26,166,shadow)
        box(x,y-13,z,102,18,162,iron)
        for s in sides:
            for dz,h,c in [(-38,62,'e28b42'),(39,70,'ffcc68')]:
                box(x+s*22,y-24,z+dz,34,8,h,c)
            box(x+s*63,y-20,z,18,32,177,trim)
        for i,w in enumerate((126,98,64,32)):
            box(x,y-17,z+86+14*i,w,36,17,trim)
            if i<3:
                box(x,y-36,z+85+14*i,w-33,5,16,iron)
        box(x,y-21,z-92,160,52,22,trim)

    def course(x,y,z,w,d):
        for dz,pad,h,c in [(-35,14,24,shadow),(-17,42,19,trim),(-4,26,10,brass)]:
            box(x,y,z+dz,w+pad,d+pad,h,c)

    def bay(x,y,w,d,h,windows):
        box(x,y+d/2,h/2,w,d,h,pick(limestone))
        for s in sides:
            a=x+s*(w/2-29)
            box(a,y,h/2,60,55,h,shadow)
            for i in range(h//46):
                box(a,y-18,23+i*46,64+16*(i%2),38,43,pick(limestone))
        for a in windows:
            lancet(x+a,y,h/2-16)
        course(x,y+d/2,h,w,d)

    for s in sides:
        x=s*304
        box(x,-91,162,66,100,324,shadow)
        for j in range(6):
            box(x,-112,26+j*51,78,83,48,pick(limestone))
        for z in [24,305]:
            box(x,-108,z,102,109,42,trim)
        box(x,-113,337,86,99,26,teal)
        box(x,-113,357,56,70,19,brass)
        box(x,-169,243,50,36,81,iron)
        box(x,-188,243,35,5,64,'fc9c38')
        v['lantern'](x,-207,244)
    part('HallLanterns')

    def body(h):
        bay(0,38,1800,1000,h,[-720,-500,500,720])
        for x in (-350,350):
            box(x,-15,h/2,70,113,h,trim)
            box(x,-73,h/2,36,16,h-65,shadow)
        for s in sides:
            for y in (144,400,656,912):
                box(s*906,y,h/2,25,61,h,trim)
        course(0,489,h,767,1092)

    body(420)
    for s in sides:
        box(s*615,20,34,550,100,68,shadow)
        v['ivy'](s*846,-27,401,12)
    box(0,17,203,673,40,405,shadow)
    v['entrance'](0,0)
    for s in sides:
        v['planter'](s*605,-76,318,3)
    part('HallEntry')

    body(316)
    box(0,-8,140,670,82,280,'b59a79')
    for x in (-190,0,190):
        lancet(x,-53,142)
    part('HallStorey')

    box(0,-112,417,820,232,42,shadow)
    box(0,-123,439,845,232,19,trim)
    for i in range(-9,10):
        box(i*44,-219,490,14,17,95,iron)
    for x in (-395,395):
        box(x,-130,537,21,186,18,brass)
        box(x,-217,495,44,45,115,trim)
        box(x,-217,562,36,36,27,gold)
    box(0,-219,540,825,25,16,brass)
    box(0,-246,442,168,22,179,teal)
    crest(0,-260,446,17)
    part('HallBalcony')

    for s in sides:
        x=s*1230
        bay(x,278,660,760,420,[-190,0,190])
        box(x,655,35,690,788,70,shadow)
        v['planter'](x,207,470,3)
    part('HallWings')
    for s in sides:
        bay(s*1230,278,660,760,316,[-190,0,190])
    part('HallGalleries')

    def hip(x,y,w,d,rows,rise,wing=0):
        for i in range(rows):
            a,b=w-(30 if wing else 60)*i,d-60*i
            center=x-wing*15*i
            z=(i+.5)*rise
            box(center,y,z,a-45,b-45,rise+2,pick(slate))
            for s in sides:
                for j in range(0,a-60,72):
                    size=min(72,a-60-j)
                    box(center+j+size/2-(a-60)/2,y+s*(b/2-16),z,size,34,rise+1,pick(slate))
                for j in range(0,b,72):
                    size=min(72,b-j)
                    box(center+s*(a/2-16),y+j+size/2-b/2,z,34,size,rise+1,pick(slate))
                for end in ([wing] if wing else sides):
                    box(center+end*(a/2-15),y+s*(b/2-15),z+9,43,43,rise+9,'2f404c')
        box(center,y,rows*rise+7,a,b,16,'314556')
        box(center,y,rows*rise+18,a+20,50,24,'a1603d')
        for s in ([wing] if wing else sides):
            box(center+s*a/2,y,rows*rise+26,45,56,46,brass)
            box(center+s*a/2,y,rows*rise+57,30,31,20,gold)

    for s in sides:
        hip(s*1230,658,718,846,14,16,s)
    part('HallWingRoof')
    hip(0,538,1916,1124,18,18)
    part('HallRoof')

    for s in sides:
        x=s*350
        box(x,-108,1030,210,35,26,brass)
        for i in range(-3,4):
            h=547-abs(i)*29
            box(x+i*23,-99,1020-h/2,23,20,h,teal if abs(i)<3 else gold)
        crest(x,-116,850,17)
    part('HallBanners')

    for i in range(13):
        w=838-62*i
        box(0,171,13+i*27,w,462,29,teal)
        box(0,-70,13+i*27,w,30,29,teal)
        for s in sides:
            box(s*w/2,174,16+i*27,66,526,41,pick(slate))
            box(s*w/2,-99,16+i*27,66,28,34,trim)
    box(0,-91,3,898,66,35,trim)
    crest(0,-91,146,25)
    box(0,-82,405,24,26,131,brass)
    box(0,-82,482,47,51,39,gold)
    part('HallPediment')
