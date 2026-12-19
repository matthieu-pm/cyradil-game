# Dojo

Open [Dojo.blend](Dojo.blend) in Blender 5.3. The timeline switches between the [equipment](Equipment.png) at frame 1, [outfits](Outfits.png) at frame 2 and [bamboo sword](Bamboo.png) at frame 3. The [fit preview](Fit.png) borrows the existing hero's head, hands and thighs from [Cyradil.blend](../Cyradil.blend) at render time.

The three outfit collections contain linked copies. Edit the mesh in Edit Mode to change every copy. The hidden kosode, hakama and footwear collections contain the source pieces, including both body cuts. Object placement in the studio has no effect on the exported vertices. Use flat faces and one Pigment color per face.

| Outfit | Jacket and sleeves | Sash and panels | Footwear |
| --- | --- | --- | --- |
| Snow | Snow | Snow | Tabi and Zori |
| Reed | Snow | Ink | Tabi and Zori |
| Indigo | Indigo | Ink | Tabi and Zori |

## Attachments

[Game meshes](../../Content/Voxels/Dojo) use the VXM2 format. Load by relative name, e.g. `Dojo/KasaReed`. The table uses Unreal coordinates in centimetres, with `s` equal to −1 or +1 for each side. The body suffix is 0 or 1. Mirror the negative side of the sleeve and thigh on local Y. The cuff and footwear inherit that mirror.

| Mesh | Parent | Relative position |
| --- | --- | --- |
| Kasa*, Tunic and Obi by body | Torso | (0, 0, 0) |
| Sleeve | Torso | (0, s × (18 − body), 140) |
| Cuff | Sleeve, alongside the hero's glove | (−2, 5, −29) |
| Panel0 and Panel1 | Model | (−10, 0, 104) for each half |
| Tabi | Hero thigh | (0, 0, −48) |
| Zori | Tabi | (0, 0, −42) |

The two training posts pivot at floor level. The handheld meshes pivot at the grip and extend along +Z. Matching swords and scabbards share a pivot. The bow includes its string. The arrow runs from the nock along +X. This pack leaves the playable loadout unchanged.

## Export

To export edits from the saved scene, run these commands from the repository root.

```sh
blender -b Art/Dojo/Dojo.blend --python-exit-code 1 -P Art/Dojo/build.py
python3 Tests/dojo.py
```

To regenerate everything from the Python sources, use the following command. This replaces manual edits to the Blender file.

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Dojo/build.py -- --preview
```
