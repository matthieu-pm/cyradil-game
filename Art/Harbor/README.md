# Cyradil · Harbor and fleet

[Day](Harbor.png) · [Dusk](Dusk.png) · [Catalog](Catalog.png) · [Blender scene](Harbor.blend) · [GLB archive](Harbor-GLB.zip) · [Game meshes](../../Content/Voxels/Harbor)

The first 30 models follow the reference in reading order. The second 30 add a cutter, cargo barge, skiff, more dock sections, a dye merchant, fishing gear, shore life and customs buildings. All 60 appear together in the port. The catalog fits each model to its own frame and reports its full bounding box in metres, including trim, rigging and parts below the waterline.

## Using the kit

Open Harbor.blend in Blender. The ten named asset collections hold one original of each mesh, marked for the Asset Browser. The Linked instances collection repeats those meshes around the scene. The tidal flats and festival flags belong to the assembled scene. The day and dusk images use the same camera. The Blender file opens with daylight lighting.

Blender units are centimetres. The water surface is at Z 0. Quay tiles and pier sections meet at Z 90 in the scene. Their origins are at deck level. Straight sections are 400 cm long and 240 cm wide. Quay tiles are 400 cm square. Set floating hull origins to the waterline and rotate around Z to change heading.

The GLB archive contains Harbor.glb and 60 separate models at their local origins, in metres. Use a viewer or shader that displays vertex colors. The GLBs carry geometry and colors. The lighting and emissive materials live in Blender. The VXM2 exports use Cyradil’s north, east, up axes and centimetres. This is a static art kit without gameplay, navigation or collision.

## Editing and rebuilding

Edit the original mesh in Edit Mode. Keep a flat Pigment color on each face. Save the Blender file, then export its local geometry and regenerate the GLB archive.

```sh
blender -b Art/Harbor/Harbor.blend --python-exit-code 1 -P Art/Harbor/build.py
blender -b Art/Harbor/Harbor.blend --python-exit-code 1 -P Art/Harbor/portable.py
python3 Tests/harbor.py
```

[build.py](build.py) lists the models in catalog order. [fleet.py](fleet.py) builds the hulls and rigging, [quay.py](quay.py) builds waterfront structures and [dressing.py](dressing.py) builds props and plants. [harbor.py](harbor.py) places them. The generators share timber, plaster, roof tiles, metalwork and the crest with the Kingdom and Medieval sets.

To regenerate everything from source, run these commands from the repository root. This replaces hand edits. The catalog uses Pillow, Georgia and Arial on macOS.

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Harbor/build.py -- --preview
blender -b --factory-startup --python-exit-code 1 -P Art/Harbor/build.py -- --catalog
uv run --no-project --with pillow python Art/Harbor/catalog.py
blender -b Art/Harbor/Harbor.blend --python-exit-code 1 -P Art/Harbor/portable.py
python3 Tests/harbor.py
```
