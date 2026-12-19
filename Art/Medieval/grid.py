"""Centimetre geometry on Briarwell's east, north, up axes."""
from math import atan2, cos, dist, hypot, pi, sin
from random import Random

palette = {
    'stone': '86827a 888884 9d9588 a49683 797b7c 787675',
    'cap': 'b4ae98 a89d89 968d7b c3b295',
    'base': '565767 646273 555369 484c62',
    'slate': '3f535f 485c6a 445664 516576 4a6171',
    'tile': 'a75337 ba5838 d07345 be6141 a04935',
    'straw': 'b58a3d ba9745 a18236 d5a651',
    'plaster': 'cdae84 d6b68b e4cc98',
    'beam': '462e2a',
    'wood': '724635 804c34 925637 6c4033 9e603b',
    'board': '9b5b39 a96a40 b9804b',
    'iron': '343345',
    'black': '28232b',
    'glass': '375263 223343 41606b',
    'light': 'ffcc64 ffad42',
    'fire': 'f48a2a ed5223 ffbd55',
    'wine': '9c3943',
    'gold': 'ffc573',
    'brass': 'b97743',
    'teal': '154453',
    'aqua': '28716c',
    'cream': 'e4cc98',
    'oak': '32573b 3f6338 45743e 547b37',
    'pine': '1e4a3f 225044 2a5b43 2f6849 427948 598842',
    'birch': '789738 9bac3d bfc756',
    'grass': '708340 748645 84944b 7b9144 788943 869850',
    'moss': '3c653b 618032 507336 426b51',
    'soil': '684637 77513c 81583e',
    'sand': 'a47c51 ae895a b08a5a ad8258',
    'paving': 'bca985 b5a080 a89b81 c6b592 a99c86 b4a485',
    'water': '227083 207889 237b8c 24788b',
    'shallow': '4da399 52aaa0 58afa2 5db4a4',
    'rock': '737375 8d897d 999182 817d76',
    'leaf': '54813b 799647 95aa4c 6b943d',
    'flower': 'f8d163 fff5cc e88853 b4a1db',
}
palette = {name: colors.split() for name,colors in palette.items()}
sides = (-1,1)


class Model:
    def __init__(self,name,width,depth):
        self.name = name
        self.footprint = width,depth
        self.parts = []
        self.rng = Random(name)
        self.is_tile = False
        self.angle = 0

    def box(self,x,y,z,w,d,h,color,rx=0,ry=0,rz=0):
        assert min(w,d,h)>0, (self.name,w,d,h)
        a = self.angle
        center = (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
        tint = self.rng.choice(palette[color]) if color in palette else color
        self.parts.append((center,(w,d,h),(rx,ry,rz+a),tint,color in ('glass','light','fire')))

    def beam(self,start,end,width,color,depth=None):
        x,y,z = [b-a for a,b in zip(start,end)]
        mid = [(a+b)/2 for a,b in zip(start,end)]
        self.box(*mid,dist(start,end),depth or width,width,color,
                 ry=-atan2(z,hypot(x,y)),rz=atan2(y,x))

    def crest(self,x,y,z,unit):
        for j,row in enumerate(('...#...','..###..','.##.##.','##...##',
                                '.##.##.','..###..','#..#..#','.#####.','...#...')):
            for i,c in enumerate(row):
                if c=='#':
                    self.box(x+(i-3)*unit,y,z+(4-j)*unit,unit,4,unit,'gold')

    def ivy(self,x,y,z,count):
        for _ in range(3):
            u = x+self.rng.randint(-23,23)
            for i in range(self.rng.randint(2,count)):
                u += self.rng.randint(-8,8)
                self.box(u,y-self.rng.randint(0,8),z-i*13,self.rng.randint(14,32),14,19,'moss')

    def lantern(self,x,y,z):
        self.box(x,y,z,28,28,42,'light')
        for s in sides:
            for t in sides:
                self.box(x+s*14,y+t*14,z,4,4,46,'iron')
            self.box(x,y,z+s*24,37,37,7,'iron')
        self.box(x,y,z+31,23,23,8,'brass')
        self.box(x,y,z+39,8,8,10,'iron')

    def pennant(self,x,y,z,color,unit):
        self.box(x,y,z,unit*14,12,12,'wood')
        for i in range(-5,6):
            length = unit*(19-abs(i)*.95)
            self.box(x+i*unit,y,z-length/2,unit,7,length,'brass' if abs(i)==5 else color)
        self.crest(x,y-5,z-unit*8.6,unit)
        for s in sides:
            self.box(x+s*unit*7,y,z,16,16,17,'gold')


def masonry(m,width,depth,z,h,course=37,color='stone'):
    rows = max(1,round(h/course))
    height = h/rows
    m.box(0,0,z+h/2,width-14,depth-14,h,'base')
    for face in range(4):
        m.angle = face*pi/2
        span,back = (width,depth) if face%2==0 else (depth-32,width)
        count = max(2,round(span/(course*2.15)))
        for j in range(rows):
            ends = [0]+[(i+.5*(j%2))*span/count for i in range(1-j%2,count)]+[span]
            for a,b in zip(ends,ends[1:]):
                m.box((a+b-span)/2,8-back/2,z+(j+.5)*height,b-a-1.6,16,height-1.5,color)
    m.angle = 0
