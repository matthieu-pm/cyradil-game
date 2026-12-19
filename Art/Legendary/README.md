# Legendary swords

Each folder holds one MagicaVoxel sword export: `model.dae` and its `diffuse.png` color atlas.

| Folder | Game mesh |
| --- | --- |
| Voidblade | Weapon5 |
| FateOfTheWanderer | Weapon6 |
| TearOfTheDivineDragon | Weapon7 |
| RevengeOfThePhoenix | Weapon8 |
| SwordOfForgottenDreams | Weapon9 |
| TwilightBlade | Weapon10 |
| AuroraRadiance | Weapon11 |

Run this from the repository root after changing a model. It needs only Python 3.

```sh
python3 Art/Legendary/convert.py
python3 Tests/art.py
```

The converter splits every face into one-voxel cells, colors each cell from the atlas, then merges same-colored cells back into rectangles. Voxels become 0.48 cm, so the longest sword is about 117 cm. The handle centre lands on the grip pivot, with the blade along +Z like the longsword.

The exports came with empty emissive maps. Instead, cells that are bright, saturated and close to the sword's accent hue go into `Weapon<id>Glow.vxm`, which the game draws with `M_VoxelGlow`.

To add a sword, add its folder and an entry to `SWORDS` in [convert.py](convert.py) with its grip and accent color. Then add a matching entry to `Training::Weapon`. Read the grip off a front view of the model, measured in voxels along its length.
