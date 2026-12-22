"""Bake the hero's riding pose: blender -b --factory-startup --python-exit-code 1 -P Art/Horse/ride.py

Writes Content/Voxels/Heir/riding.bin in motion.bin's own format, so FHeirMotion::Load reads it as it is. Ride, RideWalk,
RideGallop and RideRear have as many frames as the horse's Idle, Walk, Gallop and Rear: sample both at the same moment.
The pelvis sits on the saddle part's origin, so the hero's Model hangs from that part at (0, 0, -101).
"""
import struct
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

from mathutils import Matrix, Quaternion, Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import create
from create import clips, ease, strides

voxels = here.parents[1]/'Content/Voxels'
order = ['Hips', 'Torso', 'Head', 'Arm0', 'Forearm0', 'Hand0', 'Arm1', 'Forearm1', 'Hand1', 'Thigh0', 'Shin0', 'Foot0', 'Thigh1', 'Shin1', 'Foot1']
thigh, shin = 48., 42.
upper, lower = Vector((-2, 5, -29)), Vector((-7, 7, -22))


def rot(pitch=0, yaw=0, roll=0):
    """Positive pitch leans forward, toward -X."""
    return (Matrix.Rotation(radians(yaw), 3, 'Z') @ Matrix.Rotation(radians(-pitch), 3, 'Y') @ Matrix.Rotation(radians(roll), 3, 'X'))


def basis(along, side):
    along = along.normalized()
    side = (side-along*side.dot(along)).normalized()
    return Matrix((side.cross(along), side, along)).transposed()


def carry(rest, d, side):
    """The rotation that lays the rest vector along d and keeps the part's outer face toward side."""
    return basis(d, side) @ basis(rest, Vector((0, 1, 0))).transposed()


def joint(a, b, u, v, pole):
    axis = b-a
    d = min(axis.length, (u+v)*.995)
    axis.normalize()
    along = (u*u-v*v+d*d)/(2*d)
    out = (pole-axis*pole.dot(axis)).normalized()
    return a+axis*along+out*max(0, u*u-along*along)**.5, a+axis*d


mirror = lambda q: Quaternion((q.w, -q.x, q.y, -q.z))
flip = Matrix.Diagonal((1, -1, 1))


def limb(q, key, hips, base):
    """One leg or arm of the right side; the left is solved in its mirror image."""
    out = {}
    if key == 'leg':
        a, ankle, foot = q
        a = hips @ a
        knee, ankle = joint(a, ankle, thigh, shin, Vector((-1, .62, .1)))
        hinge = (knee-a).cross(ankle-knee).normalized()
        if hinge.y < 0:
            hinge.negate()
        r1, r2 = basis(a-knee, hinge), basis(knee-ankle, hinge)
        out['Thigh'], out['Shin'], out['Foot'] = hips.transposed() @ r1, r1.transposed() @ r2, r2.transposed() @ foot
    else:
        a, hand = q
        elbow, hand = joint(a, hand, upper.length, lower.length, Vector((.55, .55, -1)))
        side = Vector((.25, 1, .12))
        r1, r2 = carry(upper, elbow-a, side), carry(lower, hand-elbow, side)
        out['Arm'], out['Forearm'], out['Hand'] = base.transposed() @ r1, r1.transposed() @ r2, Matrix.Rotation(radians(-14), 3, 'Y')
    return {k: m.to_quaternion() for k, m in out.items()}


def frame(clip, t):
    a = tau*t
    horse = create.pose({'Ride': 'Idle', 'RideWalk': 'Walk', 'RideGallop': 'Gallop', 'RideRear': 'Rear'}[clip], t)['saddle']
    # The horse's nose-down pitch, which the rider's back gives way to.
    down = horse.to_euler().x*180/pi
    lift, lean, sway, look, gaze = Vector(), 3, 0, 0, 0
    if clip == 'Ride':
        lean = 2+1.1*sin(a)
        look = 9*(ease(t, .30, .44)-ease(t, .60, .76))-7*(ease(t, .04, .12)-ease(t, .2, .28))
        gaze = 1.4*sin(a+.6)
    elif clip == 'RideWalk':
        lift = Vector((1.2*sin(2*a+.4), 0, .5*cos(2*a-1.2)))
        lean = 3+2*sin(2*a+.9)
        sway = 2.2*sin(a+.7)
        gaze = -1.2*sin(2*a+.4)
    elif clip == 'RideGallop':
        lift = Vector((-3+2*cos(a-tau*.3), 0, 7+3.2*cos(a-tau*.42)))
        lean = 31+4*cos(a-tau*.36)
        sway = .8*sin(a)
    else:
        high = ease(t, .13, .42)-ease(t, .60, .85)
        land = ease(t, .80, .89)-ease(t, .90, 1)
        lift = Vector((-5*high, 0, 4*high-1.5*land))
        lean = 3-8*high+10*land
        look = 0
    hips = rot(-down*.45+lean*.3, 0, -sway*.5)
    torso = rot(lean-down, 0, sway) if clip != 'RideRear' else rot(lean-down*.86)
    head = rot(-down*.9+gaze+(8 if clip == 'RideGallop' else 0), look)
    pose = {'Hips': hips.to_quaternion(), 'Torso': (hips.transposed() @ torso).to_quaternion(), 'Head': (torso.transposed() @ head).to_quaternion()}
    for s, side in ((-1, '0'), (1, '1')):
        m = flip if s < 0 else Matrix.Identity(3)
        h, b = m @ hips @ m, m @ torso @ m
        # Boots stay in the irons and hands on the reins, both of which belong to the saddle.
        ankle = Vector((2, 38.5, 86.5+12-172))-m @ lift
        heel = rot(-9, -12)
        got = limb((Vector((0, 11, 0)), ankle, heel), 'leg', h, b)
        hand = Vector((create.grip.y, create.grip.x, create.grip.z-172))-m @ lift
        got.update(limb((b @ Vector((0, 17, 39)), hand), 'arm', h, b))
        for part, q in got.items():
            pose[part+side] = mirror(q) if s < 0 and part in ('Arm', 'Thigh') else q
    return pose, lift


def main():
    magic, _, parts, fps, *grip = struct.unpack_from('<4s3i4f', (voxels/'Heir/motion.bin').read_bytes())
    assert magic == b'HMO1' and parts == len(order) and fps == 30
    book = {'Ride': 'Idle', 'RideWalk': 'Walk', 'RideGallop': 'Gallop', 'RideRear': 'Rear'}
    out = bytearray(struct.pack('<4s3i4f', magic, len(book), parts, fps, *grip))
    for name, beast in book.items():
        count = clips[beast]
        speed = strides.get(beast, 0)/((count-1)/fps)
        out += struct.pack('<32si2fi', name.encode(), count, speed, -1, beast != 'Rear')
        last = {}
        for k in range(count):
            pose, lift = frame(name, k/(count-1))
            for part in order:
                q = pose[part]
                if part in last and q.dot(last[part]) < 0:
                    q = -q
                last[part] = q
                out += struct.pack('<4f', q.x, q.y, q.z, q.w)
            out += struct.pack('<3f', *lift)
        print(f'{name}: {count} frames, {speed:.0f} cm/s')
    (voxels/'Heir/riding.bin').write_bytes(out)


main()
