"""Everything the wide world needs outside its towns: camps, mines, lairs, arenas, ruins, ships and guild posts.

    blender -b --factory-startup --python-exit-code 1 -P Art/World/sites.py [-- [--sheets] [Piece or sheet name ...]]

Writes Content/Voxels/World/Sites: one mesh per piece, a glowing one beside it where something shines, and kit.txt in the
building kits' format. With names, only those pieces are rebuilt and the other rows of kit.txt are kept.
"""
import random
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from Sites import arenas, camps, delves, lairs, relics, ways
from Sites import sheets, tools
from Sites.tools import mesh, colors, faces, verts, root
from export import save

folder = root/'Content/Voxels/World/Sites'
folder.mkdir(parents=True, exist_ok=True)
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
names = [a for a in args if not a.startswith('--')]
groups = [g for module in (camps, delves, lairs, arenas, relics, ways) for g in module.pieces]
number = lambda v: f'{v:.0f}' if abs(v) >= .5 else '0'


def build(name, make, fixed):
    """Returns the piece's objects and its rows for kit.txt."""
    random.seed(name)
    make()
    both = verts+tools.glowing[0]
    lo, hi = [min(p[i] for p in both) for i in range(3)], [max(p[i] for p in both) for i in range(3)]
    # Pieces that must line up with a road, a wall or the water keep the origin they were drawn around.
    dx, dy = (0, 0) if fixed else ((lo[0]+hi[0])/2, (lo[1]+hi[1])/2)
    move = lambda points: [(x-dx, y-dy, z) for x, y, z in points]
    verts[:] = move(verts)
    made = [mesh(name)]
    if tools.glowing[0]:
        verts[:], faces[:], colors[:] = move(tools.glowing[0]), tools.glowing[1], tools.glowing[2]
        made.append(mesh(name+'Glow'))
    at = tools.doors[0] if tools.doors else ((lo[0]+hi[0])/2, lo[1], 0)
    rows = [('piece', name, hi[1]-lo[1], hi[0]-lo[0], hi[2], at[1]-dy, at[0]-dx)]
    for corners in tools.solids:
        a, b = [min(p[i] for p in corners) for i in range(3)], [max(p[i] for p in corners) for i in range(3)]
        mid, half = [(p+q)/2 for p, q in zip(a, b)], [(q-p)/2 for p, q in zip(a, b)]
        rows.append(('box', name, mid[1]-dy, mid[0]-dx, mid[2], half[1], half[0], half[2]))
    for p, c in tools.lights:
        rows.append(('light', name, p.y-dy, p.x-dx, p.z, c))
    for used in (*tools.glowing, tools.solids, tools.lights, tools.doors):
        used.clear()
    return made, [' '.join(v if isinstance(v, str) else number(v) for v in row) for row in rows]


kit = folder/'kit.txt'
old = {}
if names and kit.exists():
    for row in kit.read_text().splitlines():
        old.setdefault(row.split()[1], []).append(row)
rows, shown = [], []
for title, pieces in groups:
    chosen = []
    for name, make, *flags in pieces:
        if names and name not in names and title not in names:
            rows += old.get(name, [])
            continue
        made, lines = build(name, make, 'fixed' in flags)
        rows += lines
        boxes = sum(len(o.data.loop_triangles) or sum(len(p.vertices)-2 for p in o.data.polygons) for o in made)/12
        for obj in made:
            save(obj, folder)
        chosen.append((name, made, lines[0].split()[2:5], boxes))
        print(f'{name:14} {boxes:6.0f} boxes  {" x ".join(f"{int(v)/100:.1f}" for v in lines[0].split()[2:5])} m')
    if chosen:
        shown.append((title, chosen))
kit.write_text('\n'.join(rows)+'\n')
if '--sheets' in args:
    for title, chosen in shown:
        sheets.sheet(title, chosen, here/f'Sites{title.title().replace(" ", "")}.png')
