from math import hypot, radians
from mathutils import Vector


def lock(outward, *path):
    """Sweep a ridged lock through (x, y, z, half width, depth) rings to a point."""
    points = [Vector(p[:3]) for p in path]
    normal = Vector(outward)
    profile = [(1,0), (.65,.72), (.12,1), (-.58,.81), (-1,0), (-.55,-.75), (.5,-.75)]
    shades = ['f4ddcb', 'fff3df', 'ffffff', 'f9e6d3', 'e0c3b2', 'cca99c', 'e6c6ae']
    for i, (_, _, _, width, depth) in enumerate(path[:-1]):
        tangent = (points[i+1] - points[max(0,i-1)]).normalized()
        across = normal.cross(tangent).normalized()
        normal = tangent.cross(across)
        ring = [points[i] + across*(x*width) + normal*(y*depth) for x,y in profile]
        if i == 0:
            poly(ring[::-1], shades[5])
        else:
            for j, shade in enumerate(shades):
                poly((last[j-1],last[j],ring[j],ring[j-1]), shade)
        last = ring
    for j, shade in enumerate(shades):
        poly((last[j-1],last[j],points[-1]), shade)


def arc(a, radius, z, shift=0):
    return (radius*sin(a)+shift*cos(a), radius*cos(a)-shift*sin(a), z)


def layers(wavy):
    hairline = [167,169,161,155,154,151,150,151,154,155,161,168]
    low = [(19.6*sin(i*tau/12), -17.5*cos(i*tau/12), z) for i,z in enumerate(hairline)]
    high = [(19.5*sin(i*tau/12), -17*cos(i*tau/12), 170) for i in range(12)]
    bridge(low, high, 'd4b8a5')
    loft([(170,19.5,17),(175,14,13),(179,6,6)], ['e2c6b5','f5dec7'], 12)
    for i in range(-3,4):
        a = radians(i*23)
        z = (140 if wavy else 141) + abs(i)*2 + i%2*2
        drift = 4 if wavy else -i*.7
        lock((sin(a),cos(a),.6), (*arc(a,11,172),4,2),
             (*arc(a,17,165),5.6,3), (*arc(a,18,156,drift*.25),5,3.8),
             (*arc(a,16,z+5,drift*.55),3.3,2.4), arc(a,14,z,drift))
    for i in range(-2,3):
        a = radians(i*28+6)
        z = (155 if wavy else 150) + abs(i)*2 - i%2*2
        drift = -4 if wavy else 2
        lock((0,0,1), (*arc(a,1,177),3,2), (*arc(a,10,177),6,4),
             (*arc(a,17,172),7,4.4), (*arc(a,20,165,drift*.25),6,3.6),
             (*arc(a,21,z+4,drift*.6),3.8,2.3), arc(a,21,z,drift))
    for s in (-1,1):
        lock((s,-.5,0), (16*s,-6,169,4,2), (18*s,-7,161,4,2.7),
             (18*s,-8,153,2.1,1.8), (17*s,-9,148))
        lock((0,0,1), (2*s,1,177,4,2), (12*s,3,177,7,3.5),
             (18*s,5,171,7,4), (20*s,6,163,6,3),
             (20*s,8,157,4,2), (19*s,11,151))


def tuck(x, y, z):
    # Keep the ends loose below the brim and draw the crown inside the hood.
    t = min(1, max(0, (z-155)/14))
    limit = 27 - 7*t - .55*max(0, z-169)
    scale = min(1, limit/max(1, hypot(x,y)))
    return (x*scale, y*scale, z - .32*max(0, z-168))


def hairstyle(name):
    tucked = [tuck(*p) for p in verts]
    topology, pigment = faces.copy(), colors.copy()
    part(name,show=False,tint=hair)
    verts.extend(tucked)
    faces.extend(topology)
    colors.extend(pigment)
    part(name+'Tucked',show=False,tint=hair)


up = (0,0,1)
front = (0,-1,0)
layers(True)
for s in (-1,1):
    lock(up, (6*s,-7,175,4,2), (14*s,-9,173,6,4),
         (19*s,-7,167,6,4.3), (21*s,-2,163,5.5,3.5),
         (22*s,5,161,3,2.4), (21*s,11,162))
    lock(up, (1*s,-4,177,4,2), (9*s,-5,180,6,4),
         (16*s,-3,176,6,4), (19*s,1,171,4,3), (23*s,9,168))
lock(front, (1,-13,174,3,2), (-6,-15,178,6,4.5), (-12,-14,178,5,4),
     (-17,-10,179,3,2), (-21,-7,184))
lock(front, (-1,-16,173,3,2), (-7,-18,172,4,3.6), (-13,-17,172,3,2.7),
     (-17,-15,179))
lock(front, (3,-15,173,2,2), (-1,-19,175,3.7,3.1), (-5,-21,172,3.9,3),
     (-6,-22,167,2.8,2), (-3,-21,162))
lock(front, (3,-12,174,3,2), (8,-14,177,5,3.8), (15,-12,175,5,4),
     (20,-9,170,3,2.6), (25,-6,170))
lock(front, (0,-17,172,2,2), (7,-19,172,4.5,3), (13,-18,168,4.8,3.7),
     (16,-16,162,3.2,3.2), (17,-14,156,2.3,2), (19,-13,153,1.6,1.5),
     (24,-11,152))
hairstyle('Hair4')

layers(False)
for s in (-1,1):
    lock(up, (1,-5,178,4,2), (10*s,-6,177,6,4), (17*s,-6,172,6,4),
         (20*s,-5,164,5,3.4), (21*s,-4,158,3,2), (22*s,-4,154))
lock(up, (2,-6,178,4,2), (-7,-11,177,6,4), (-15,-12,171,5,4),
     (-19,-11,163,4,3), (-21,-9,155,2,2), (-23,-8,151))
lock(up, (2,-6,177,3,2), (9,-12,176,5.5,4), (14,-15,170,5,4),
     (16,-16,164,4,3), (19,-15,159,2,2), (22,-12,158))
lock(up, (2,-6,178,3,2), (-4,-14,177,5.5,4), (-9,-18,171,6,4),
     (-12,-19,164,5,3.7), (-15,-17,157,3.3,2.5), (-15,-14,151))
lock(up, (2,-7,178,3,2), (1,-15,177,4,3.6), (1,-20,171,4.6,3),
     (2,-21,164,3.2,2.4), (-1,-20,158))
lock(up, (2,-12,177,3,2), (1,-7,182,5.2,4.2), (-1,0,185,5,4),
     (-3,6,185,3.6,2.5), (-5,12,187))
hairstyle('Hair5')
