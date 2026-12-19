from pathlib import Path
import math
import struct

folder = Path(__file__).resolve().parents[1] / 'Content/Voxels/Wolves'
for name in ['Timber','Brindle']:
    header, *parts = (folder / (name+'.txt')).read_text().splitlines()
    fps, *frames = map(int,header.split())
    assert fps==30 and frames==[97,21,37,25,53]
    assert len(set(parts))==len(parts)==22
    for part in parts:
        assert part.startswith(name+'.')
        data = (folder / (part+'.vxm')).read_bytes()
        assert data[:4]==b'VXM2' and len(data)>4
        for face in struct.iter_unpack('<9f4B',data[4:]):
            assert all(map(math.isfinite,face)) and face[-1]==255
            assert len({face[i:i+3] for i in (0,3,6)})==3,part

    data = (folder / (name+'.poses')).read_bytes()
    stride = 40*len(parts)
    assert len(data)==sum(frames)*stride
    for pose in struct.iter_unpack('<10f',data):
        assert all(map(math.isfinite,pose))
        assert abs(math.hypot(*pose[3:7])-1)<1e-5
        assert min(pose[7:])>0
    start = 0
    for count in frames:
        clip = [data[i*stride:(i+1)*stride] for i in range(start,start+count)]
        assert len(set(clip))>count/2
        if start+count<sum(frames):
            for a,b in zip(struct.iter_unpack('<10f',clip[0]),struct.iter_unpack('<10f',clip[-1])):
                assert math.dist(a[:3],b[:3])<.001 and math.dist(a[7:],b[7:])<.001
                assert abs(sum(x*y for x,y in zip(a[3:7],b[3:7])))>.99999
        start += count
    print(name,len(parts),'parts and',len(frames),'animations passed')
