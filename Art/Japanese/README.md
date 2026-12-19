# Japanese canal town

Open [Japanese.blend](Japanese.blend) in Blender 5.3. Use frame **1** for [day](Day.png) or **2** for [night](Night.png). Render with F12 to see the light from the windows and lanterns. The [shopfront lineup](StreetRow.png) shows five buildings together at their actual relative sizes. The [quayside](LanternStreet.png) and [market](Market.png) show the smaller details.

![Canal town at night](Night.png)

## Kit

The Asset Browser's Current File library contains 56 models. Each catalog picture fits the model to its cell.

| Sheet | Models | Contents |
| --- | ---: | --- |
| [Buildings](Buildings.png) | 10 | Two four-storey pagodas, shrine, temple hall, riverside inn, two rice shop variants, machiya, townhouse and double shop |
| [Props](Props.png) | 38 | Market stalls, carts, produce, cases, baskets, tableware, lights, banners, curtains, temple screen, tree and bamboo |
| [Waterfront](Waterfront.png) | 8 | Bridge, wharf, quay wall, canal water, earth, moss, stepping stones and fence |

The models are exterior reconstructions based on the supplied views. Hidden faces, dimensions and sign lettering were inferred. Edit a mesh in Edit Mode to change all linked copies. The hidden **Loose details** collection holds the standalone paper lantern, wave curtain, bottle, bowl, cup, chopsticks and cooking pot. **Night lights** contains the matching emissive overlays and Blender point lights.

## Cyradil

[Japanese](../../Content/Voxels/Japanese) contains 56 VXM2 models and 15 matching glow meshes. Object names are relative to the voxel directory, for example `Japanese/JadePagoda` and `Japanese/JadePagodaGlow`. Use the glow material for the second mesh. Point lights and water reflections are Blender preview effects.

The staged town has 375 placements. Each row of `map.txt` gives the model name, north and east in centimetres, yaw in degrees and glow flag. The 208 boxes in `collision.txt` use north, east, height and three half extents. Terrain tiles are 4 m square. Both bridges span the 8 m canal. Building collision uses solid footprints. This pack leaves the game's playable maps unchanged.

## Editing and rebuilding

To export mesh and collision edits from the saved scene, run from the project root.

```sh
blender -b Art/Japanese/Japanese.blend --python-exit-code 1 -P Art/export.py
```

[Buildings](buildings.py), [props](props.py) and [waterfront](waterfront.py) share [kit.py](kit.py). Edit [town.py](town.py) to change placements or collision. The following commands regenerate the Blender file, game exports, placement list and previews, replacing manual edits. Omit `-- --preview` to skip rendering.

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Japanese/create.py -- --preview
python3 Tests/japanese.py
```
