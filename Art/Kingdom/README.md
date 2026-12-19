# Cyradil · Kingdom & Siege

[Rendered catalog](Catalog.png) · [Before and after](Comparison.png) · [Animation reel](Motion.mp4) · [Blender scene](Kingdom.blend) · [Game meshes and clips](../../Content/Voxels/Kingdom) · [Exhibit order](../../Content/Voxels/Kingdom/catalog.txt)

The pack contains 269 static models and 14 animated characters. Catalog numbers follow the gallery order. Measurements are the bounds of the exported geometry in the first pose. They include weapons and decorative trim. The 2 m floor grid follows the reference. Props and characters use Cyradil proportions, so their dimensions can differ from the thumbnails in the supplied sheet.

The detail pass uses shaped edges and flat vertex colors for masonry, timber and metal. The comparison sheet shows 18 examples across all 15 collections. Both the studio lighting and the geometry changed between renders. The VXM2 exports contain 493,544 triangles across 494 meshes, excluding repeated gallery stands and flooring.

## Walk the gallery

Run `Tools/mac.sh play -KingdomGallery` from the project root. The gallery loads all 283 exhibits at once and starts at the character row. It uses a temporary heir and leaves campaign progress alone.

| Keys | Action |
| --- | --- |
| WASD or arrows | Walk, hold Shift to sprint |
| Q / E | Jump to the previous or next collection |
| F | Inspect the highlighted exhibit or return to walking |
| Left / Right in inspection | Previous or next exhibit |
| A / D and W / S in inspection | Rotate the model and tilt the camera |
| Mouse wheel | Zoom |
| 1 through 5 | Play Idle, Run, Attack, Hit or Death for all characters |
| R | Repeat the selected motion or resume the sequence |
| Space | Pause or resume the cast |

The gallery displays models and motions. Traps, shops and doors are props. Open and closed variants are separate meshes. The gallery adds point lights at lit fixtures.

## Character animation sources

All 14 characters use in-place actions from Quaternius’ Universal Animation Library 1 and 2, Standard editions. Both archives include a [CC0 1.0 dedication](https://creativecommons.org/publicdomain/zero/1.0/). The Blender collection for each character records its source actions in five custom properties named `UAL Idle` through `UAL Death`. The library is baked into the existing part tracks, so Unreal plays the poses without loading a mannequin.

| Slot | Source actions and fitting |
| --- | --- |
| Idle | Standing, talking, torch, head shake or sword stance |
| Run | Sprint or forward jog, with foot clearance from the source ankle and toe markers |
| Attack, swords | The paladin uses Sword Attack. The king uses Regular A and its recovery. |
| Attack, staff and scepter | Spell Simple Enter, Shoot and Exit |
| Attack, ranged and polearms | Pistol Shoot supplies the aiming pose and recoil. The bow has a custom two-handed draw and release. A jab drives the spear thrust. |
| Attack, axe and tools | Tree Chopping drives the executioner, blacksmith and engineer. |
| Attack, civilian gestures | The innkeeper raises a mug with Consume. The jester dances. |
| Hit and Death | Head or chest reaction, followed in the next slot by Death01 |

`retarget.py` maps the selected actions to the character proportions, fits cloth and weapons, and resamples to the shared gallery timeline. The compressed motion data in `ual.json.gz` is sufficient for a normal rebuild. To refresh it from the supplied archives, run this command from the project root and regenerate the scene.

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Kingdom/import_ual.py -- \
  "$HOME/Downloads/Universal Animation Library[Standard].zip" \
  "$HOME/Downloads/Universal Animation Library 2[Standard].zip"
```

## Edit and export

Open the scene in Blender 5.3. The 15 collections correspond to the catalog sections. Select an object and use Frame Selected to inspect it. Edit static meshes in Edit Mode. The gallery ignores their scene positions. Preserve the flat faces and the `Pigment` corner color attribute. One Blender unit equals one centimetre.

Animated exhibits have a nested collection with a stored lineup origin. The timeline keys each rigid part in world space at 30 fps. Keep the collection origin and part names intact. The archer uses two animated string segments and a separate arrow.

| Clip | Frames |
| --- | --- |
| Idle | 1–97 |
| Run | 98–118 |
| Attack | 119–155 |
| Hit | 156–180 |
| Death | 181–233 |

The first four motions include a closing frame. Death holds its last pose. The motion text file starts with the frame rate and sample counts, then lists parts in playback order. Each frame in the paired `.poses` file stores three translation floats, quaternion XYZW and three scale floats per part in Unreal coordinates. Load a static asset with a relative name such as `Kingdom/WallKeepStraight`. The gallery uses `FVoxelMotion` for the multipart models.

Export manual edits and test the resulting files from the repository root.

```sh
blender -b Art/Kingdom/Kingdom.blend --python-exit-code 1 -P Art/Kingdom/build.py
python3 Tests/kingdom.py
Tools/mac.sh play -KingdomGallery -CyradilSmoke -unattended
```

Regenerating from the Python sources replaces manual edits in the scene and exported meshes. It uses the existing hero meshes in `Content/Voxels`. The preview renders an atlas into `.artifacts` after saving the scene. The typesetting step uses Pillow and the macOS Arial and Georgia fonts.

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Kingdom/build.py -- --preview
uv run --with pillow python Art/Kingdom/catalog.py
```

To refresh the catalog from the edited scene, append `-- --preview` to the manual export command and run the same typesetting step.
