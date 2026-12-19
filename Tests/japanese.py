"""Check the Japanese library, placements, and both bridge crossings."""

import math
import struct
import sys
from itertools import combinations
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / "Art/Japanese"), str(root / "Art")]
from buildings import buildings
from props import props
from town import barriers, layout
from waterfront import terrain

folder = root / "Content/Voxels/Japanese"
models = {m.name: m for m in [*buildings(), *props(), *terrain()]}
assert len(models) == 56
names = set()
for name, model in models.items():
    for suffix in ("", "Glow"):
        parts = [p for p in model.parts if not suffix or p[-1]]
        if not parts:
            continue
        names.add(name + suffix)
        raw = (folder / (name + suffix + ".vxm")).read_bytes()
        assert raw[:4] == b"VXM2" and len(raw) == 4 + 480 * len(parts), name
        faces = struct.iter_unpack("<9f4B", raw[4:])
        for (x, y, z), dims, angles, tint, lit in parts:
            corners = set()
            for _ in range(12):
                face = next(faces)
                triangle = {face[i : i + 3] for i in (0, 3, 6)}
                assert len(triangle) == 3 and face[-1] == 255 and all(map(math.isfinite, face)), name
                corners.update(triangle)
            assert len(corners) == 8, name
            for values, center in zip(zip(*corners), (y, x, z)):
                assert abs(sum(values) / 8 - center) < 0.001, name
assert {p.stem for p in folder.glob("*.vxm")} == names

rows = (folder / "map.txt").read_text().splitlines()
assert len(rows) == len(list(layout()))
placed = set()
solid = []
for row, (name, x, y, turn) in zip(rows, layout()):
    key, north, east, yaw, glow = row.split()
    assert key == name and tuple(map(int, (north, east, yaw))) == (y, x, -turn * 90)
    assert int(glow) == int(name + "Glow" in names)
    placed.add(name)
    w, d = models[name].footprint
    if w and d:
        if turn % 2:
            w, d = d, w
        solid.append((name, x, y, w, d))
assert set(models) - placed == {
    "Chopsticks",
    "SoupBowl",
    "TeaCup",
    "CookingPot",
    "Bottle",
    "WaveCurtain",
    "PaperLantern",
}
for first, second in combinations(solid, 2):
    name, x, y, w, d = first
    other, u, v, a, b = second
    assert abs(x - u) * 2 >= w + a or abs(y - v) * 2 >= d + b, (first, second)

boxes = [tuple(map(float, line.split())) for line in (folder / "collision.txt").read_text().splitlines()]
assert sorted(boxes) == sorted((y, x, z, d / 2, w / 2, h / 2) for x, y, z, w, d, h in barriers(models))
for x in (-1400, 1400):
    last = 0
    for y in range(-500, 501, 5):
        heights = [z + c for v, u, z, b, a, c in boxes if abs(x - u) <= a and abs(y - v) <= b]
        assert heights and abs(max(heights) - last) < 5, (x, y)
        last = max(heights)
        assert not any(
            z + c > 45 and abs(x - u) < a + 40 and abs(y - v) < b + 40 for v, u, z, b, a, c in boxes
        )
print(
    f"{len(models)} models, {len(names) - len(models)} glow meshes, {len(rows)} placements, {len(boxes)} collision boxes"
)
