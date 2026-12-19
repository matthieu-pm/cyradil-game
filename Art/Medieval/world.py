from castle import walls, towers
from props import props, bridge_top
from terrain import terrain, rectangles
from village import village


def library():
    objects = [*walls(),*towers(),*village(),*props()]
    tiles = list(terrain())
    return {m.name:m for m in objects+tiles}


# Tile centres are 32 cells apart. Positive quarter turns run counterclockwise in Blender.
rows = [
    'BankInner BankStraight BankOuter GrassFlowers GrassGround RiverStraight VegetableField RoadStraight1',
    'BankOuter GrassGround RoadCorner1 RoadCorner2 GrassGround RiverStraight WheatField RoadStraight1',
    'RoadStraight RoadT2 RoadCrossroads RoadT RoadStraight RiverCrossing RoadStraight RoadCorner3',
    'GrassGround CobblePlaza RoadStraight1 CobblePlaza GrassGround RiverStraight GrassGround GrassFlowers',
    'GrassFlowers GrassGround RoadStraight1 GrassGround GrassGround RiverStraight GrassRocks ForestCorner3',
    'ForestStraight1 GrassGround CobblePlaza GrassGround GrassFlowers RiverCorner RiverCorner2 ForestInner2',
    'ForestFull ForestStraight GrassGround ForestStraight GrassRocks ForestCorner RiverStraight ForestFull'
]


def layout():
    for j,row in enumerate(rows):
        for i,key in enumerate(row.split()):
            name = key.rstrip('123')
            yield name,(i-2)*32,(j-2)*32,int(key[len(name):] or 0)
    yield from [
        ('Gatehouse',0,64,0),('WallStraight',-32,64,0),('WallStraight',32,64,0),
        ('RoundTower',-48,64,0),('SquareTower',48,64,0),
        ('WallStraight',-48,84,1),('WallStraight',48,84,1),
        ('WallCornerBastion',-48,104,1),('WallCornerBastion',48,104,3),
        ('Keep',0,110,0),('Banner',-10,52,0),('Banner',12,52,0),
        ('Townhouse',-65,31,0),('Tavern',53,30,0),('Cottage',-33,-33,0),
        ('ThatchedFarmhouse',60,-59,0),('Blacksmith',21,-60,0),
        ('Windmill',145,33,0),('StoneBridge',96,0,0),
        ('MarketStall',-32,40,0),('MarketStall',25,41,0),
        ('Well',-22,22,0),('HayCart',-42,20,3),
        ('Barrel',-42,31,0),('Barrel',39,13,0),('Crate',31,28,0),('Crate',34,21,0),
        ('Fence',124,-13,0),('Fence',140,-13,0),('Fence',146,-72,1),
        ('Fence',146,-56,1),('Fence',146,-40,1),
        ('OakTree',-66,-26,0),('OakTree',70,93,0),('BirchTree',-54,-38,0),
        ('BirchTree',69,-22,0),('PineTree',-68,66,0),('PineTree',44,-44,0),
        ('Rocks',-32,-59,0),('Rocks',64,63,0),
        *(('LampPost',x,y,0) for x,y in [(-11,12),(11,12),(-11,-11),(11,-11),
                                         (78,9),(114,9),(78,-9),(114,-9),(-26,52),(26,52)])
    ]


def barriers(models):
    yield 48,32,-2,128,112,2
    for y in (-81,145):
        yield 48,y,8,129,1,8
    for x in (-81,177):
        yield x,32,8,1,112,8
    for name,x,y,turn in layout():
        model = models[name]
        w,d = (n/25 for n in model.footprint)
        if model.is_tile:
            water = {(i,j):1 for (i,j),c in model.cells.items() if c in ('water','shallow')
                     and not (name=='RiverCrossing' and 11<=j<=20)}
            for i,j,a,b,_ in rectangles(water):
                u,v = i+a/2-16,j+b/2-16
                for _ in range(turn):
                    u,v,a,b = -v,u,b,a
                yield x+u,y+v,5,a/2,b/2,5
            for i,j in getattr(model,'trunks',[]):
                u,v = i-16,j-16
                for _ in range(turn):
                    u,v = -v,u
                yield x+u,y+v,6,2,2,6
            continue
        if name=='StoneBridge':
            for i in range(44):
                height = bridge_top((i-21.5)*25)/25
                yield x+i-21.5,y,height/2,.5,5,height/2
                for side in (-5.5,5.5):
                    yield x+i-21.5,y+side,height/2+1,.5,.5,height/2+1
        elif name=='Gatehouse':
            for u in (-10.5,10.5):
                yield x+u,y,15,5.5,7,15
        elif name.endswith('Tree'):
            yield x,y,6,1.5,1.5,6
        else:
            if turn%2:
                w,d = d,w
            yield x,y,6,w/2,d/2,6
