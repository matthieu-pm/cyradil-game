from math import cos, sin, tau, radians, sqrt
from mathutils import Vector, Matrix, Euler


def ease(t, a, b):
    x = min(1, max(0, (t-a)/(b-a)))
    return x*x*(3-2*x)


def rotation(x=0, y=0, z=0):
    return Euler(tuple(map(radians, (x, y, z)))).to_matrix().to_4x4()


def bend(start, end, a, b, side):
    axis = end-start
    dist = axis.length
    axis.normalize()
    along = (a*a-b*b+dist*dist)/(2*dist)
    height = sqrt(max(0, a*a-along*along))
    across = Vector((0, -axis.z, axis.y)).normalized()
    return start + axis*along + across*height*side


def stride(phase, front):
    stance = .31
    if phase < stance:
        return (phase/stance-.5)*53, 0, 0
    swing = (phase-stance)/(1-stance)
    lift = sin(swing*tau/2)
    reach = 26.5*cos(swing*tau/2) + 13*sin(swing*tau)
    return reach, lift**1.5*(29 if front else 25), lift*(30+27*cos(swing*tau/2))


def pose(model, clip, t):
    parts = model.parts
    pivot = model.pivots
    transforms = {}
    accents = model.accent(clip, t)
    phase = tau*t
    body = Vector(pivot['body'])
    pitch = roll = yaw = dy = dz = 0
    neck = look = tilt = nod = jaw = ears = tail = wag = curl = 0
    attack = brace = fall = fold = recoil = 0
    if clip == 'Idle':
        dz = 1.15*sin(phase)
        pitch = -.7*sin(phase)
        neck = 2*sin(phase+.7)
        look = 7*sin(phase)*sin(phase/2)**2
        nod = 1.6*cos(phase)
        jaw = 2.5+2*cos(phase*3)
        tail = 4*cos(phase)
        wag = 9*sin(phase)
        curl = 8*sin(phase-.85)
    elif clip == 'Run':
        dz = -5-5*cos(phase*2-1.6)
        pitch = 6*cos(phase-1.1)
        neck = 10-pitch*.7
        nod = -5+3*sin(phase)
        ears = 24
        jaw = 9+4*sin(2*phase)
        tail = 19+6*sin(phase)
        curl = 6*cos(phase)
        wag = 5*sin(phase)
    elif clip == 'Bite':
        brace = ease(t,0,.24)-ease(t,.24,.41)
        attack = ease(t,.24,.435)-ease(t,.54,.93)
        snap = ease(t,.33,.47)-ease(t,.47,.65)
        jaw = 34*(ease(t,.13,.37)-ease(t,.39,.47))
        dy = 12*brace-32*attack
        dz = -14*brace+5*attack-13*snap
        pitch = 7*brace-6*attack+11*snap
        neck = -8*brace+12*attack
        nod = -15*attack+11*snap
        tilt = 8*snap
        ears = 30*(brace+attack)
        tail = 16*brace-9*attack
        wag = -14*attack
    elif clip == 'Hit':
        recoil = ease(t,0,.17)-ease(t,.24,.94)
        settle = ease(t,.16,.47)-ease(t,.47,.87)
        dy = 14*recoil
        dz = 3*recoil-13*settle
        pitch = -9*recoil+13*settle
        roll = -7*recoil
        neck = -8*recoil
        look = 23*recoil
        tilt = -13*recoil
        nod = 9*settle
        jaw = 17*recoil
        ears = 32*recoil
        tail = 5*recoil
    elif clip == 'Death':
        recoil = ease(t,0,.14)-ease(t,.18,.44)
        fall = ease(t,.22,.64)
        fold = ease(t,.14,.56)
        bounce = ease(t,.64,.70)-ease(t,.70,.83)
        dy = 9*(recoil+fall)
        dz = 3*recoil-15*fold
        pitch = -10*recoil+10*fold-10*fall
        roll = -84*fall+4*bounce
        neck = -8*recoil+15*fold
        nod = -10*recoil+12*ease(t,.47,.78)
        jaw = 18*recoil+4*fold
        ears = 32*(recoil+fold)
        tail = -18*fold+13*fall
        wag = 10*fall
        look = -15*ease(t,.35,.76)
        tilt = -6*fall
    root = Matrix.Translation(body+Vector((-30*fall,dy,dz))) @ rotation(pitch,roll,yaw)
    transforms['body'] = root

    def child(name, parent, x=0, y=0, z=0):
        offset = Vector(pivot[name])-Vector(pivot[parent])
        transforms[name] = (transforms[parent] @ Matrix.Translation(offset)
                            @ rotation(x,y,z) @ rotation(*accents.get(name, ())))

    child('neck','body',neck,0,-6*fall)
    child('head','neck',nod,tilt,look)
    child('jaw','head',jaw)
    child('earL','head',-ears,-ears*.45)
    child('earR','head',-ears,ears*.45)
    child('tail','body',tail,0,wag)
    child('tip','tail',curl,0,wag*.7)
    for key, chain in model.legs.items():
        front = key.startswith('fore')
        right = key.endswith('R')
        start = root @ (chain[0]-body)
        end = chain[-1].copy()
        paw = 0
        if clip == 'Run':
            step = (t-(0 if front else .47)-(.115 if right else 0))%1
            reach,lift,paw = stride(step, front)
            end.y += reach
            end.z += lift
        if clip == 'Bite' and front:
            step = t-(.045 if right else 0)
            end.y -= 36*(ease(step,.24,.43)-ease(step,.61,.92))
            end.z += 16*sin(tau*.5*ease(step,.24,.46))+7*sin(tau*.5*ease(step,.61,.92))
        if clip == 'Death':
            tucked = chain[-1]-body
            tucked.y += (26 if front else -29)*fold
            tucked.z += (24 if right else 17)*fold
            end = root @ tucked
            paw = 38*fold
        elif paw:
            lowest = min((rotation(paw) @ v.co).z for v in parts[key+'Paw'].data.vertices)
            end.z = max(end.z,-lowest)
        points = [end]
        if not front:
            hock = rotation(-paw*.65) @ (chain[2]-chain[3])
            if clip == 'Death':
                hock = root.to_3x3() @ hock
            points.insert(0,end+hock)
        a,b = [(chain[i+1]-chain[i]).length for i in range(2)]
        joint = bend(start,points[0],a,b,1 if front else -1)
        if clip == 'Death':
            local = root.inverted()
            joint = root @ bend(local @ start, local @ points[0], a,b,1 if front else -1)
        points = [start,joint]+points
        for i, label in enumerate(('Upper','Lower') if front else ('Upper','Lower','Hock')):
            source = chain[i+1]-chain[i]
            target = points[i+1]-points[i]
            basis = root.to_3x3() if clip == 'Death' else Matrix.Identity(3)
            rot = (basis @ source.rotation_difference(basis.transposed() @ target).to_matrix()).to_4x4()
            stretch = Matrix.Scale(target.length/source.length, 4, source.normalized())
            transforms[key+label] = Matrix.Translation(points[i]) @ rot @ stretch
        foot = rotation(paw)
        if clip == 'Death':
            foot = root.to_3x3().to_4x4() @ foot
        transforms[key+'Paw'] = Matrix.Translation(end) @ foot

    if clip == "Death":
        low = min((transforms[name] @ v.co).z for name,obj in parts.items() for v in obj.data.vertices)
        offset = -low + 3*bounce
        for m in transforms.values():
            m[2][3] += offset
    return transforms
