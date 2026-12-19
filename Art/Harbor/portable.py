import json
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import bpy
from mathutils import Matrix

scene = bpy.context.scene
assert scene.name == "Harbor"
here = Path(__file__).resolve().parent
models = [o for o in scene.objects if o.asset_data]
assert len(models) == 60
scene.unit_settings.scale_length = 1
for obj in scene.objects:
    if obj.type == "MESH":
        obj.location *= 0.01
for mesh in bpy.data.meshes:
    mesh.transform(Matrix.Scale(0.01, 4))


def write(archive, directory, name):
    path = Path(directory) / (name + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        use_selection=True,
        export_materials="NONE",
        export_vertex_color="ACTIVE",
        export_animations=False,
    )
    raw = path.read_bytes()
    magic, version, length, size, kind = struct.unpack_from("<4sIII4s", raw)
    assert (magic, version, length, kind) == (b"glTF", 2, len(raw), b"JSON")
    gltf = json.loads(raw[20 : 20 + size])
    for mesh in gltf["meshes"]:
        for primitive in mesh["primitives"]:
            assert "COLOR_0" in primitive["attributes"], name
    archive.writestr(ZipInfo(path.name), raw, compress_type=ZIP_DEFLATED)


with TemporaryDirectory() as temp, ZipFile(here / "Harbor-GLB.zip", "w") as archive:
    bpy.ops.object.select_all(action="DESELECT")
    for obj in scene.objects:
        obj.select_set(obj.type == "MESH")
    write(archive, temp, "Harbor")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in sorted(models, key=lambda o: o.name):
        obj.select_set(True)
        obj.matrix_world = Matrix.Identity(4)
        write(archive, temp, obj.name)
        obj.select_set(False)
