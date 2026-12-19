"""Fit the approved Meshy human GLBs to Cyradil's gear and gameplay rig."""

import sys
from pathlib import Path
from runpy import run_path

here = Path(__file__).resolve().parent
helpers = run_path(str(here.parent / 'Heir/fit_outfit.py'))
smooth, blend = helpers['smooth'], helpers['blend']
source = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
female = '--female' in sys.argv
name = 'HumanFemale' if female else 'HumanMale'
elbow = 39 if female else 34


def label(part):
    lo = min(v.co.z for v in part)
    hi = max(v.co.z for v in part)
    # Whole hair locks cross the tunic and sleeve cuts.
    if hi > 153:
        return 'Head' if hi > 158 or lo > 151 else 'Neck'
    if lo > 120 and max(abs(v.co.x) for v in part) > 24:
        return 'Arm'
    if lo < 55:
        return 'Leg'
    return 'Coat'


def fit(v, group):
    x, y, z = v.co
    s = str(int(x > 0))
    sign = 1 if x > 0 else -1
    if group == 'Arm':
        reach = abs(x)
        palm = 70 if female else 62
        start = 16 if female else 15
        length = (
            17 + (reach - start) * 25 / (elbow - start)
            if reach < elbow
            else 42 + (reach - elbow) * 23 / (palm - elbow)
        )
        v.co = (sign * length, y + (9 if female else 3), z + (4 if female else 2))
        return blend('Arm' + s, 'Forearm' + s, smooth(elbow - 4, elbow + 4, reach))
    if group == 'Leg':
        inset = (1.7 if female else 3.2) * (1 - smooth(43, 82, z))
        v.co.x -= sign * inset * smooth(0, 6, abs(x))
        v.co.y += (9 if female else 4) + 3 * smooth(40, 75, z)
        if z < 28:
            return blend('Foot' + s, 'Shin' + s, smooth(5, 16, z))
        return blend('Shin' + s, 'Thigh' + s, smooth(44, 62, z))
    if female and group == 'Coat' and z > 123 and abs(x) > 10:
        sleeve = smooth(10, 20, abs(x)) * smooth(123, 130, z)
        v.co.x += sign * sleeve * (1 + (abs(x) - 16) * 2 / 23)
        v.co.y += 11 - 2 * sleeve
        v.co.z += 4 * sleeve
        return blend('Torso', 'Arm' + s, sleeve)
    v.co.y += (11 if female else 5) * (1 - 0.55 * smooth(145, 165, z))
    if group == 'Neck':
        v.co.z -= 10 * (1 - smooth(147, 154, z))
        return {'Head': 1}
    if group == 'Head':
        return blend('Torso', 'Head', smooth(116, 153, z))
    if z < 102:
        return blend('Panel' + s, 'Hips', smooth(76, 102, z))
    return {'Torso': 1}


helpers['build'](name, here, source, elbow, label, fit, '--neutral' in sys.argv)
