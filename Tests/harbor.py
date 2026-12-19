import json
import math
import struct
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
folder = root / "Content/Voxels/Harbor"
names = [n for n in (folder / "catalog.txt").read_text().splitlines() if not n.startswith("[")]
assert len(names) == len(set(names)) == 60
assert {p.stem for p in folder.glob("*.vxm")} == set(names)
assert names[:3] == ["CorsairGalleon", "GuildSloop", "Rowboat"] and names[29] == "Shipwreck"


def read_glb(archive, name):
    data = archive.read(name + ".glb")
    magic, version, length, size, kind = struct.unpack_from("<4sIII4s", data)
    assert (magic, version, length, kind) == (b"glTF", 2, len(data), b"JSON")
    return json.loads(data[20 : 20 + size]), data[28 + size :]


def check(archive, name):
    raw = (folder / (name + ".vxm")).read_bytes()
    assert raw[:4] == b"VXM2" and len(raw) > 4, name
    points = set()
    pigments = set()
    for face in struct.iter_unpack("<9f4B", raw[4:]):
        assert all(math.isfinite(x) for x in face[:9]) and face[-1] == 255, name
        a, b, c = [face[i : i + 3] for i in (0, 3, 6)]
        assert len({a, b, c}) == 3, name
        points.update((a, b, c))
        pigments.add(face[9:])
    gltf, data = read_glb(archive, name)
    assert gltf["nodes"] == [{"name": name, "mesh": 0}], name
    (prim,) = gltf["meshes"][0]["primitives"]
    attrs = prim["attributes"]
    bounds = gltf["accessors"][attrs["POSITION"]]
    for i, axis in enumerate(zip(*((x, z, -y) for y, x, z in points))):
        for key, limit in [("min", min), ("max", max)]:
            assert abs(bounds[key][i] * 100 - limit(axis)) < 0.002, name
    colors = gltf["accessors"][attrs["COLOR_0"]]
    assert colors["count"] == bounds["count"] and colors["componentType"] == 5123 and colors["normalized"]
    view = gltf["bufferViews"][colors["bufferView"]]
    start = view.get("byteOffset", 0)
    palette = {
        tuple(round(c / 257) for c in rgba)
        for rgba in struct.iter_unpack("<4H", data[start : start + view["byteLength"]])
    }
    assert pigments == palette and len(palette) > 1, name
    count = (len(raw) - 4) // 40
    assert gltf["accessors"][prim["indices"]]["count"] == 3 * count, name
    if name in ("PierStraight", "LandingSteps", "PierCorner", "RopePier", "QuayTile"):
        assert (min(p[1] for p in points), max(p[1] for p in points)) == (-200, 200), name
    if name in ("CorsairGalleon", "PearlCutter", "GuildSloop", "ReefSkiff", "SaltBarge", "Rowboat"):
        assert bounds["min"][1] < 0 < bounds["max"][1], name
    return count


with ZipFile(root / "Art/Harbor/Harbor-GLB.zip") as archive:
    assert set(archive.namelist()) == {n + ".glb" for n in names + ["Harbor"]}
    scene, _ = read_glb(archive, "Harbor")
    assert set(names) <= {node["name"] for node in scene["nodes"]}
    triangles = sum(check(archive, name) for name in names)
    print(
        f"{len(names)} models, {triangles:,} triangles, {len(scene['nodes'])} objects in the assembled harbor"
    )
