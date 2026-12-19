# Wolves

| Model | Mob | Rank |
| --- | --- | --- |
| Timber | Wolf | Base |
| Brindle | Alpha Wolf | Elite |

Open [Wolves.html](Wolves.html) in a WebGL 2 browser. The file contains both models and their animation data and works offline.

Drag to orbit both wolves together. Select a wolf or press 1 or 2 for a closer look. Scroll to zoom in this view. The arrow keys cycle through the wolves and Escape returns to the lineup. Scrub the timeline to pause on a frame.

[Wolves.blend](Wolves.blend) contains a collection per wolf, with keyed transforms on 22 rigid mesh parts per collection. Each collection stores the mob name and rank as custom properties. The models use centimetres and face −Y. The timeline runs at 30 fps.

| Motion | Blender frames |
| --- | --- |
| Idle | 1–97 |
| Run in place | 98–118 |
| Attack (bite) | 119–155 |
| Hit | 156–180 |
| Death | 181–233 |

The first four clips include a duplicate closing pose. Death holds its final pose before the viewer restarts the clip.

To regenerate the Blender scene, viewer and Unreal assets from the repository root with Blender 5.3, run the following command. This replaces any manual edits to the Blender scene or generated viewer.

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Wolves/build.py
```

Each wolf's Python file defines its anatomy, coat and individual motion accents. Shared movement lives in [motion.py](motion.py). Edit [viewer.html](viewer.html) to change the viewer.

To export manual edits from the saved scene to Unreal without rebuilding the viewer, run this from the repository root.

```sh
blender -b Art/Wolves/Wolves.blend --python-exit-code 1 -P Art/export.py
python3 Tests/wolves.py
```

[Content/Voxels/Wolves](../../Content/Voxels/Wolves) contains the part meshes and animation data. Each model's text file lists the frame rate, five clip lengths including endpoints, and the part names in playback order. Each frame in the matching `.poses` file stores translation XYZ, quaternion XYZW and scale XYZ as ten little-endian floats per part. The exporter removes the collection's horizontal lineup offset.
