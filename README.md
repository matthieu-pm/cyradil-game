# Cyradil

An angled top-down fantasy RPG about inheriting a guild hall from a grandfather you never met.

The first scene lets you create an heir and practice attacks inside the abandoned guild hall. Pick a body, race, class, hair style, hair color and skin tone. Every class can wear any headgear, cloak, torso piece, gloves and boots. Equipment changes attack damage, recovery and movement speed.

Each armor slot has its starter pieces plus 32 more, and each weapon kind has its starter plus 32 more. New gear comes in four tiers, eight items each: common, rare, epic and legendary. The Equipment tab colors item names by tier: parchment, blue, violet and orange.

| Class | Default weapon | Alternate weapon |
| --- | --- | --- |
| Mage | Ash staff | Sun scepter |
| Warrior | Longsword | Dirk |
| Priest | Sun scepter | Ash staff |
| Assassin | Dirk | Yew bow |
| Archer | Yew bow | Dirk |

The weapon arrows step through every staff, sword, scepter, dirk or bow your class can use, starting with the default kind. Changing class keeps your equipped weapon when the new class can use its kind. Otherwise the game selects the default shown above. The same rule applies to older saves.

Each basic attack randomly picks one of five motions for the equipped weapon. Consecutive attacks can repeat. The weapon sets the range and the physical attack type. The class supplies base damage and recovery. Mages cast Ember bolt and priests cast Sunstrike with either magical weapon.

The prototype uses one auto-targeted dummy. The full starter wardrobe is available immediately. Guild management, quests, equipment progression, jobs and recruitment are future work.

## Briarwell

From the guild hall, follow the carpet north to the double doors and press **E**. Outside, the hall stands at the north end of the square. The well marks its center. The ruined market is southwest and the garden is east.

Briarwell spans 450 metres east to west and 350 metres north to south. Follow the road east past the garden and cross the stone arch bridge into the apple orchards. The river also has four shallow crossings, two on either side of the bridge. Look for pale stones in the water. Deep water blocks travel. The river flows south, with foam along the banks and ripples and splashes as your boots enter the shallows.

The lanes lead to farmland, wooded hills and 120 level building plots. Step between the teal and gold stakes to see the plot number and dimensions. Sizes range from 10 × 10 to 20 × 16 metres. Construction is reserved for a later version.

All five buildings have interiors. Approach the front door on the south side to enter. Use the door at the top of each room to go back out. The Vale family lives in the northeast cottage. The western cottage has lost part of its roof, the smithy is west of the well, and the abandoned bakery is in the southeast.

Tess carries water from the well, Mira tends the beans, and Oren works between the anvil and forge. Their routines repeat while you explore the village. Approach them for a short conversation. Combat practice stays inside the guild hall.

## Play on Apple Silicon

For a packaged local build, open **Builds/Mac/Cyradil.app**. This directory is generated and excluded from Git.

### Run from source

Install Unreal Engine 5.9, Xcode with the Metal toolchain, and the macOS platform tools. Run the following from the repository root.

```sh
Tools/mac.sh play
```

The script uses the Epic Games Launcher path by default. For a custom installation, set `UE_ROOT` to the directory containing `Engine`. The first run builds the C++ module and creates the vertex color material if missing. The game builds the room when play starts, so the editor viewport initially shows the empty Entry map.

| Control | Action |
| --- | --- |
| Arrow keys | Move relative to the camera, including diagonally |
| Hold Left Shift while moving | Sprint |
| Scroll | Zoom |
| Click or Space | Basic attack against the dummy when in range |
| E | Use a door, talk, advance dialogue or say goodbye |
| Escape | Leave a conversation early |
| C | Return to the creator and reset the room |

Your weapon rides on your back while idle, walking or sprinting. The dirk hangs at your belt. Attacking draws your weapon, and each successful attack restarts the 1.6-second delay before you put it away.

Enter the hall to save your current name and appearance locally. On launch the creator loads the most recent heir. Entering again replaces the same save. Movement and target health reset each visit.

## Art

Open [Village.blend](Art/Village.blend) to edit [Briarwell](Art/Village.png). The four smaller interiors sit south of the outdoor map in the Blender scene. Export edits with `blender -b Art/Village.blend --python-exit-code 1 -P Art/export.py`. The Village scene exports into `Content/Voxels/Village`. Running `blender -b --factory-startup --python-exit-code 1 -P Art/village.py -- --preview` regenerates the source scene, meshes and preview, replacing manual edits.

[Highlands](Art/highlands.py) lays out the landscape in metres east and north of the well. It generates the walkable terrain and bridge, river, survey stakes, crops and trees. The Blender exporter writes plot centres and half extents to `plots.txt` and vertex instance positions to `groves.txt` in Unreal coordinates (centimetres, north then east). The game uses those positions to share meshes for repeated vegetation. The terrain and bridge deck supply their own collision surfaces.

The river uses [a custom Unreal material](Tools/river.usf) for animated currents, depth coloring, foam and screen-space reflections. [The material script](Tools/river.py) embeds the shader in `Content/Art/M_River.uasset`. Running `Tools/mac.sh play` regenerates it when the script or shader changes. Blender uses static glints for the preview. The game reads the separate water surface and rocks from `River.vxm` and `Banks.vxm`, and uses the animated boot positions to trigger wakes.

See the [character turnaround](Art/Turnaround.png) and [sage equipment](Art/Sage.png). Open [Cyradil.blend](Art/Cyradil.blend) in Blender 5.3. The visible character wears the forest hood and quiver cloak. Alternate parts are hidden in the Outliner. The game assembles the chosen pieces at runtime.

Save edits and export with `blender -b Art/Cyradil.blend --python-exit-code 1 -P Art/export.py`. Use flat faces with a uniform Pigment color per face. Apply mesh changes in Edit Mode. The game sets part transforms from their pivots. Barrier empties supply axis-aligned collision boxes. The exporter swaps X and Y and stores each triangle as three float32 positions followed by four linear color bytes. Units are centimeters.

Running `blender -b --factory-startup --python-exit-code 1 -P Art/create.py -- --preview` **replaces the Blender file** from the original generation scripts, exports the geometry, and renders the [room](Art/Hall.png) and [character](Art/Hero.png).

To render the three-view sheet from the saved model, run `blender -b Art/Cyradil.blend --python-exit-code 1 -P Art/turnaround.py`.

### Gear

Each slot's extra gear lives in its own script under [Art/gear](Art/gear): `head`, `cloak`, `torso`, `hands`, `feet`, `staff`, `longsword`, `scepter`, `dirk` and `bow`. `hero.py` runs every script, so `create.py` builds them with the rest of the hero. Stats and names live in matching `Source/Cyradil/Gear/*.inl` files, one line per item in mesh order. An item's position in its list is also its mesh number, so add new items at the end only.

To rebuild a single slot, export its meshes and render its contact sheet, run:

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/gear/sheet.py -- head
```

The sheet is saved as `Art/gear/head.png`, one tier per row. Add `--focus 12` to render item 12 from three angles into `/tmp/cyradil-gear` without exporting. For torso pieces, add `--body 1` to preview the female body.

## Development

```sh
Tools/mac.sh editor
Tools/mac.sh play -CyradilSmoke -unattended
Tools/mac.sh package
python3 Tests/art.py
python3 Tests/village.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/training.cpp -o /tmp/cyradil-training
/tmp/cyradil-training
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/stride.cpp -o /tmp/cyradil-stride
/tmp/cyradil-stride
```

Packaging produces a local development build under Builds. Distribution signing and notarization are separate.
