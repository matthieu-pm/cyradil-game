from math import cos, sin, tau
from mathutils import Matrix
from random import Random

from model import bridge, finish, group, loft, solid

styles = [
    ('Harvest', 61, 25, 'e8bd52', 'f6cf67', 'cc9333', 'ribbed'),
    ('Raven', 60, 28, '202025', '18181b', '101014', 'frayed'),
    ('Night', 58, 21, '19191b', '212124', '101013', 'ribbed'),
    ('Rice', 57, 25, 'f8e095', 'f5db88', 'e0bb63', 'plain'),
    ('Sun', 60, 28, 'efbf46', 'f7d162', 'db9c2c', 'frayed'),
    ('Ochre', 59, 21, 'eeb83f', 'ffc953', 'd79724', 'ribbed'),
    ('Reed', 56, 23, 'f9df92', 'f6d983', 'd7af5f', 'rolled'),
]


def build():
    hats = group('Kasa')
    for name, radius, height, main, light, edge, style in styles:
        radius *= .96
        rng = Random(name)
        count = 56 if style in ('ribbed', 'frayed') else 64
        step = tau/count

        def slat(angle, inner, outer, top, low, thickness, width, color):
            def ring(dz):
                return [(r*sin(angle+a), -r*cos(angle+a), z+dz)
                        for a, r, z in [(-width, inner, top), (-width, outer, low),
                                        (width, outer, low), (width, inner, top)]]
            solid(ring(-thickness), ring(0), color, edge)

        for i in range(count):
            angle = i*step
            color = main if i%2 else light
            if style == 'rolled':
                slat(angle, 2, radius-1, height, 1, 3.2, step*.499, color)
                slat(angle, radius-6, radius, -.4, -2.2, 4.5, step*.495, light)
            elif style == 'plain':
                slat(angle, 2, radius, height, 0, 2.7, step*.485, color)
            else:
                extra = rng.uniform(-1, 2) if style == 'frayed' else 0
                slat(angle, 2, radius+extra, height, 0, 2.6, step*.485, color)
                length = rng.uniform(1, 6) if style == 'frayed' else 2
                slat(angle, 4, radius+length, height-1.6, -length*.45,
                     5 if i%3 else 4, step*.27, color)
        loft([(height-3, 5, 5), (height+.2, 3.6, 3.6)], [main], 16)
        def band(radius, z):
            return [(radius*sin(i*tau/16),-radius*cos(i*tau/16),z) for i in range(16)]
        rim = [band(15,4),band(18,4),band(18,height*.62),band(15,height*.62)]
        for i in range(4):
            bridge(rim[i-1],rim[i],edge)
        finish(hats, 'Kasa'+name).data.transform(
            Matrix.Translation((0, 0, 176 if style != 'rolled' else 177)))
