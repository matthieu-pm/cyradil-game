from runpy import run_path

tailor = run_path(str(here / 'gear/tailor.py'))['tailor']


def part(name, z=0, x=0, show=True, tint='ffffff'):
    if name.startswith(('Face','Eyes','Hair','Ears','Horns','Hood','Beard')):
        verts[:] = [(a*.83,b*.86,151+(c-137)*.79) for a,b,c in verts]
    if name.startswith(('Boot','Thigh','Foot')):
        verts[:] = [(a-c*.027,b,c+101-z) for a,b,c in verts]
    if name.startswith('Glove'):
        verts[:] = [(a-5,b+2,c+29) for a,b,c in verts]
    if name.startswith('Cape'):
        verts[:] = [(a,b-3 if b>22 else b,c) for a,b,c in verts]
    wearable = tailor(name, verts, faces, colors)
    obj = mesh(name, (x, -240, z), not show)
    if wearable:
        obj['wearable'] = True
    obj.color = rgba(tint)
    return obj


info = nodes.new('ShaderNodeObjectInfo')
mix = nodes.new('ShaderNodeMixRGB')
mix.blend_type = 'MULTIPLY'
mix.inputs[0].default_value = 1
mat.node_tree.links.new(paint.outputs[0], mix.inputs[1])
mat.node_tree.links.new(info.outputs['Color'], mix.inputs[2])
mat.node_tree.links.new(mix.outputs[0], bsdf.inputs['Base Color'])
white = 'ffffff'
exec((here / 'forms.py').read_text())
skin, hair = 'f7b478', 'f5c379'
ink, bark, hide, honey = '241e2a', '482c28', '78412b', 'bc7542'
pine, sage, fern, lime = '142f32', '33513f', '536949', 'd4af7e'
night, lake, blue = '202742', '384b72', '516894'
steel, lightsteel = '475366', 'a8bec7'
ivory, gilt = 'ffe4b2', 'ffbd50'

loft([(137,7,9,0,-3),(141,12,13,0,-2),(151,18,16),(164,19,17),
      (172,14,13),(176,6,6)], ['ddd0c2',white,white,white,'ddd0c2'],12)
loft([(123,8,7),(143,7,7)], ['dabdb2'])
rod((0,-15,153),(0,-18.5,147.5),1.2,1.8,'efc5ac',4)
for s in (-1,1):
    rod((15*s,0,147),(18*s,1,155),3,3,white)
part('Face',tint=skin)
for s in (-1,1):
    def eye(points, color, depth):
        patch([(x*s,-16.65+.27*x-depth,z) for x,z in points],color)
    eye([(3,154),(13,157),(10,150),(6,151)],'ffe5b8',.8)
    eye([(5,154),(11,156),(10,150.5),(6,151)],'198e79',1.0)
    eye([(6,154),(10,155),(9,152),(6,152)],ink,1.2)
    eye([(7,154),(8.2,154.6),(8.2,153),(7,153)],white,1.4)
    eye([(3,154),(15,158.5),(13,156),(5,153.4)],ink,1.5)
    eye([(3,156),(12,159),(13,159),(5,155.7)],bark,1.2)
patch([(-3,-15.9,143.5),(3,-15.9,144),(0,-16,142.8)],'9c4a38')
part('Eyes')
for s in (-1,1):
    rod((15*s,0,151),(43*s,3,166),6.5,.18,white,5)
    patch([(18*s,-5,154),(41*s,2,165),(20*s,-5,149)],'e78060')
    rod((22*s,0,148),(22*s,0,144),1.8,1,gilt)
part('Ears', tint=skin)
for s in (-1,1):
    rod((17*s,1,158),(29*s,0,164),7,6,bark)
    rod((29*s,0,164),(34*s,3,175),6,4,ink)
    rod((34*s,3,175),(29*s,9,189),4,.2,dark)
    rod((30*s,1,165),(31*s,1,168),6.3,5.7,gilt)
part('Horns',show=False)
for i in range(-2,3):
    rod((i*5,-12+abs(i),141),(i*4,-21,112+8*abs(i)),6,.1,white if i%2 else 'e6d9cd',5)
part('Beard',show=False,tint=hair)
for style in range(4):
    loft([(162,19,17),(172,19,17),(180,11,11),(182,3,4)],['dbbca6',white,'fff1dd'])
    for s in (-1,1):
        for j in range(3):
            rod((s*(15-j*4),8+j*4,166),(s*(19-j*4),11+j*5,138-j*5),9,.3,'e9d2bc',5)
        rod((16*s,-7,167),(18*s,-10,141 if style!=1 else 112),6,.25,white,5)
    for j,(x,tx,tz) in enumerate([(-13,-15,137),(-8,-11,159),(-4,7,153),(5,13,157),(13,18,142)]):
        if style == 3:
            tz += 9
        if style == 1:
            tx = -tx
            x = -x
        h = -20+.023*x*x
        root = (x,h,175)
        a,b,c = (x-6,h+3,171),(x+6,h+3,171),(tx,-20+.018*tx*tx,tz)
        mid = ((x+tx)*.5,h-3,165)
        patch((root,a,mid),'edc495')
        patch((root,mid,b),'fffddd')
        patch((a,c,mid),'ffdca9')
        patch((mid,c,b),'fff3cc')
    if style == 1:
        for i in range(-3,4):
            rod((i*5,13,157),(i*8,23,85+abs(i)*8),9,.3,white,5)
    if style == 2:
        for j in range(7):
            rod((18,-8,152-j*7),(21,-12,143-j*7),5-j*.45,3,white,5)
    if style == 3:
        loft([(165,5,6,0,16),(172,11,10,0,19),(180,6,7,0,20)],['dfc4a1',white])
    part('Hair'+str(style),show=style==0,tint=hair)

exec((here / 'hair.py').read_text(), dict(globals()))

for gear in range(3):
    if gear != 1:
        base,mid,edge = (pine,sage,fern) if gear==0 else (ink,'462e4b','834357')
        rim = [(0,-25,180),(14,-22,173),(21,-15,163),(25,-12,143),
               (20,-9,131),(0,-6,121),(-20,-9,131),(-25,-11,143),
               (-22,-16,163),(-14,-22,174)]
        crown = [(0,-1,197),(18,-2,185),(25,1,171),(27,7,143),
                 (21,11,132),(0,14,121),(-21,11,132),(-27,7,143),
                 (-25,1,171),(-18,-2,185)]
        back = [(x*.85,25,158+(z-158)*.72) for x,y,z in crown]
        tip = (0,46,186)
        for i in range(len(rim)):
            a,b = rim[i-1],rim[i]
            c,d = crown[i-1],crown[i]
            e,f = back[i-1],back[i]
            patch((a,b,c),edge if i in (0,1,2) else mid)
            patch((b,d,c),mid if i in (0,1,2) else base)
            patch((c,d,e),mid)
            patch((d,f,e),base)
            patch((e,f,tip),base)
            rod(a,b,.55,.55,base,4)
            patch((a,b,(b[0]*.8,b[1]+6,b[2]-5),(a[0]*.8,a[1]+6,a[2]-5)),ink)
    else:
        loft([(167,24,23),(170,46,41),(172,45,40),(175,25,24),
              (184,23,21),(207,15,14,5,2),(220,10,10,13,5),(222,5,6,28,5)],
             [night,honey,lake,wine,lake,blue,lake],12)
        rod((28,5,222),(39,7,207),6,.2,night)
        rod((39,7,207),(39,7,202),2,.5,gilt)
        box(0,-23,179,10,4,9,gilt)
        box(0,-25,179,6,2,5,bark)
        for x,z in [(-8,192),(5,203),(11,189)]:
            patch([(x,-19,z+4),(x+2,-19,z),(x,-19,z-4),(x-2,-19,z)],gilt)
    part('Hood'+str(gear),show=gear==0)

for gear,(deep,mid,top,trim) in enumerate([(pine,sage,fern,lime),(night,lake,blue,brass),(ink,wine,'b34c43',gilt)]):
    hems=[]
    for i,tip in enumerate([45,55,49,42,38,42,49,55,45]):
        x=(i-4)/4
        bottom=tip + [0,-19,20][gear]
        hems.append([(20*x,9-9*abs(x),146),(20*x,19-10*abs(x),113),
                     (32*x,32-17*abs(x)+i%2*4,bottom+1),(32*x,32-17*abs(x)+i%2*4,bottom)])
    for i in range(8):
        a,b=hems[i],hems[i+1]
        for k,c in [(1,deep if i%2 else mid),(2,deep)]:
            patch((a[k],b[k],a[k+1]),c)
            patch((a[k+1],b[k],b[k+1]),c)
    verts[:] = [(x,y-14-(3 if y>22 else 0),z-113) for x,y,z in verts]
    part('Train'+str(gear),113,show=gear==0).location.y += 14
    for i in range(8):
        a,b=hems[i],hems[i+1]
        patch((a[0],b[0],a[1]),mid)
        patch((a[1],b[0],b[1]),mid)
    loft([(137,15,12),(143,23,15),(147,22,17),(151,18,15),(154,17,14)],
         [deep,mid,deep,mid])
    for side in (-1,1):
        patch([(side*22,-6,146),(side*13,-14,149),(0,-18,142),(0,-16,137)],top if side==1 else mid)
    if gear==0:
        rod((11,24,97),(-27,24,149),6,9,bark,8)
        rod((-25,24,146),(-28,24,150),9.2,9.5,honey,8)
        for i in range(5):
            a=Vector((-32+3*i,24,145))
            b=a+Vector((-13+i,0,22+i%2*2))
            rod(a,b,.48,.48,ivory)
            rod(b-Vector((-4,0,8)),b,1.35,1.25,ink,4)
            rod(b,b+Vector((-1,0,2.4)),.51,.51,honey)
    part('Cape'+str(gear),show=gear==0)
    for index,x in enumerate((-1,1)):
        low=[63,32,72][gear]
        skirt=[(x*2,-15,104),(x*15,-8,104),(x*23,-10,low+5),(x*2,-17,low-3)]
        patch(skirt,[hide,lake,wine][gear])
        patch([(x*2,-17.2,low-3),(x*23,-10.2,low+5),(x*22,-10.3,low+10),(x*2,-17.3,low+3)],trim)
        patch([(x*2,-15.5,102),(x*4,-15.5,101),(x*4,-17.5,low),(x*2,-17.5,low-3)],honey)
        patch([(x*15,-8,104),(x*16,8,105),(x*22,12,low+8),(x*23,-10,low+5)],bark)
        verts[:] = [(a,b+10,c-104) for a,b,c in verts]
        part('Panel'+str(gear)+str(index),104,show=gear==0).location.y -= 10
    for sex in range(2):
        loft([(90,17,13),(108,13-sex*2,10),(126,14-sex*2,10),(137,18-sex,11),(146,9,7)],
             [mid,deep,mid,top],8)
        patch([(-6,-18,105),(6,-18,105),(5,-19,88),(0,-20,83),(-5,-19,88)],mid)
        patch([(-3,-19,102),(3,-19,102),(2,-20,90),(0,-21,87),(-2,-20,90)],top)
        if gear==2:
            loft([(113,14,11),(125,18,13),(137,18,13),(141,14,10)],[steel,lightsteel,steel])
        part('Tunic'+str(gear)+str(sex),show=gear==0 and sex==0)
for sex in range(2):
    def strap(a,b,r,color):
        x,y,z=a
        i,j,k=b
        patch([(x,y+2,z-r),(x,y+2,z+r),(i,j+2,k+r),(i,j+2,k-r)],color)
    strap((15,-9,141),(-12,-14,121),2.6,'b88052')
    strap((-16,-10,139),(13,-14,121),2.1,hide)
    strap((-8,-15,134),(-5,-16,132),2.6,ivory)
    strap((-3,-16,130),(0,-16,128),2.4,honey)
    loft([(112,15,12),(118,15,12)],[bark],8)
    box(0,-13,115,7,3,7,ivory)
    box(0,-15,115,4,1.5,4,ink)
    strap((-17,-15.5,102),(17,-15.5,109),2.4,hide)
    for side in [-1,1]:
        box(side*13,-13,105,6,6,9,bark)
        box(side*13,-16,107,6.1,2,4,hide)
        rod((side*4,-19,103),(0,-19,99),1.25,1.25,'dbaf6d',4)
    part('Belt'+str(sex),show=sex==0)
loft([(-53,5,5,1,0),(-40,5,6),(-16,7,8),(0,7,8)],[ink,'342c36',ink],7)
part('Thigh',101,11)
for gear,(base,trim) in enumerate([(bark,'bd9363'),(night,brass),(steel,lightsteel)]):
    loft([(-101,5.6,10,5,-4),(-99,5.7,10,5,-4),(-96,5,9,4,-3),
          (-90,3.8,4.6,3,0),(-88,3.7,4.5,3,0)], [ink,base,base,ink],7)
    part('Foot'+str(gear),11,11,gear==0)
    loft([(-92,3.9,4.7,3,0),(-87,4,4.6,3,0),(-65,4.7,5.1,1,0),(-63,6.3,6.8,1,0),
          (-57,5,5.5,1,0),(-54,8.5,8,1,0),(-48,7.2,7,1,0),(-46,5,5,1,0)],
         [ink,base,base,hide,base,trim,trim],7)
    patch([(-6,-5,-49),(9,-5,-49),(10,-7,-57),(-6,-7,-55)],trim)
    part('Boot'+str(gear),53,11,gear==0)
    loft([(-56,3.5,4,12,-9),(-53,5,5,12,-9),(-47,4,5,10,-8),(-44,4,4.5,9,-7),
          (-43,5,5,9,-7),(-37,5,5.4,7,-4),(-35,5.6,5.6,7,-4),
          (-31,5.5,6,6,-3),(-29,6,6,5,-2),(-27,5,5,5,-2)],
          [base,ink,base,trim,base,steel,base,steel,base],7)
    rod((9,-13,-48),(8,-13,-53),2,1.5,base)
    part('Glove'+str(gear),111,23,gear==0).location.y -= 2
    loft([(-31,4,5,5,-2),(-18,5,6,3,0),(-12,6,7,3,0),(-10,6,7,2,0),
          (-8,7.5,8,2,0),(-4,6,7,1,0),(-3,8.4,9,1,0),(3,4,6)],
         ['e8cc9a', [sage,lake,steel][gear],base,base,trim,base,trim],7)
    part('Sleeve'+str(gear),140,18,gear==0)
for job in range(5):
    if job in (0,2):
        rod((0,-5,-69),(0,-5,96),1.8,2.4,bark)
        for z in (-67,-12,10,87,94):
            rod((0,-5,z),(0,-5,z+3),3.7,3.8,gilt)
        if job==0:
            for s in (-1,1):
                rod((0,-5,95),(12*s,-5,109),3,2.2,honey)
                rod((12*s,-5,109),(9*s,-5,119),2.3,.3,gilt)
            loft([(100,.3,.3,0,-5),(111,7,7,0,-5),(125,.2,.2,0,-5)],[jade,'7be3ee'],5)
        else:
            rod((0,-5,88),(0,-5,123),3.6,2,gilt)
            rod((-12,-5,110),(12,-5,110),3.6,3.6,gilt)
            rod((0,-7,110),(0,-11,110),5,3,jade,4)
    if job in (1,3):
        length=86 if job==1 else 45
        rod((0,-5,-12),(0,-5,12),2.5,2.5,hide)
        rod((-12,-5,10),(12,-5,10),2,2,gilt)
        loft([(11,5,2,0,-5),(length-14,4,1.8,0,-5),(length,.1,.1,0,-5)],
             [lightsteel,'dbeaff'],4)
    if job==4:
        for side in (-1,1):
            limb=[(0,y,z*side) for y,z in [(-6,0),(-6,8),(-9,14),(-7,28),(3,48),(10,56),(8,60)]]
            width=[2.5,2.4,2.9,2.4,1.9,1.25,.4]
            for i,(a,b) in enumerate(zip(limb,limb[1:])):
                rod(a,b,width[i],width[i+1],[bark,gilt,honey,'e6ac64',hide,gilt][i],7)
    held=part('Weapon'+str(job),89,30,job==4)
    held.location.y -= 6
    if job==4:
        held.rotation_euler.y = math.radians(65)
        rod((0,10,-56),(0,10,56),.35,.35,ivory)
        string=part('PreviewString',89,30)
        string['preview']=True
        string.location=held.location
        string.rotation_euler=held.rotation_euler
    if job in (1,3):
        loft([(12,6,3,0,-5),(15,6,3,0,-5),(16,5.6,2.7,0,-5),
              (21,5.6,2.7,0,-5),(23,5.7,2.8,0,-5),(length-8,5,2.6,0,-5),
              (length-5,5,2.6,0,-5),(length+3,.6,.8,0,-5)],
             [gilt,hide,bark,honey,bark,honey,gilt],8)
        box(0,-7.7,28,2,.8,9,honey)
        part('Scabbard'+str(job),show=False)
GEAR_SLOTS = ('head','cloak','torso','hands','feet','staff','longsword','scepter','dirk','bow')
for slot in globals().get('GEAR_ONLY') or GEAR_SLOTS:
    source = here / 'gear' / (slot + '.py')
    if source.exists():
        # A private namespace keeps each slot's palette and helpers from leaking into the next.
        exec(compile(source.read_text(), str(source), 'exec'), dict(globals()))
        assert not verts, f'{slot} left unexported geometry'
for name in ['Thigh','Foot0','Boot0','Glove0','Sleeve0']:
    obj = bpy.data.objects[name].copy()
    scene.collection.objects.link(obj)
    obj['preview'] = True
    obj.location.x *= -1
    obj.scale.x = -1
    obj.hide_render = False
    obj.hide_set(False)

rod((0,0,0),(0,0,1),.38,.38,ivory)
part('Bowstring',show=False)
rod((0,0,0),(0,60,0),.9,.8,honey)
rod((0,56,0),(0,60,0),1.5,1.5,gilt)
rod((0,60,0),(0,69,0),3.1,.1,lightsteel,4)
for side in (-1,1):
    patch([(0,2,0),(0,1,side*3.6),(0,11,side*3),(0,16,0)],ivory)
    patch([(0,2,0),(side*3.6,1,0),(side*3,11,0),(0,16,0)],pine)
part('Arrow',show=False)
loft([(-11,.4,.4),(-3,7,7),(4,6,6),(12,.2,.2)],['e0e0e0',white,white],6)
part('Spell',show=False)
