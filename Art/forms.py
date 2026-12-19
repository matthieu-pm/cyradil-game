from math import sin, cos, tau


def poly(points, pigment):
    n = len(verts)
    verts.extend(tuple(p) for p in points)
    faces.append(tuple(range(n, n+len(points))))
    colors.extend(rgba(pigment)*len(points))


def bridge(a, b, color):
    for i in range(len(a)):
        poly((a[i-1], a[i], b[i], b[i-1]), color)


def loft(rings, palette, count=10):
    last = None
    for j, profile in enumerate(rings):
        z, width, depth, *offset = profile
        x, y = offset or (0, 0)
        ring = [(x+width*sin(tau*i/count), y-depth*cos(tau*i/count), z) for i in range(count)]
        if last:
            bridge(last, ring, palette[j-1])
        else:
            poly(ring[::-1], palette[0])
        last = ring
    poly(last, palette[-1])


def rod(a, b, start, end, color, sides=6):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    unit = [u*cos(i*tau/sides)+v*sin(i*tau/sides) for i in range(sides)]
    lo = [Vector(a)+start*d for d in unit]
    hi = [Vector(b)+end*d for d in unit]
    bridge(lo, hi, color)
    poly(lo[::-1], color)
    poly(hi, color)


def patch(points, color):
    poly(points, color)
    poly(points[::-1], color)
