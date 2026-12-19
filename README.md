# Cyradil

An angled top-down fantasy RPG about inheriting a guild hall from a grandfather you never met.

The first scene lets you create an heir and practice attacks inside the abandoned guild hall. Pick a body, race, class, hair style, hair color and skin tone. Every class can wear any headgear, cloak, torso piece, gloves and boots in the catalog. Equipment changes attack damage, recovery and movement speed.

Each armor slot has its starter pieces plus 32 more, and each weapon kind has its starter plus 32 more. The new pieces come in four tiers of eight: Common, Uncommon, Rare and Epic. You can choose these in the creator or find them as loot.

| Class | Default weapon | Alternate weapon |
| --- | --- | --- |
| Mage | Ash staff | Sun scepter |
| Warrior | Longsword | Dirk |
| Priest | Sun scepter | Ash staff |
| Assassin | Dirk | Yew bow |
| Archer | Yew bow | Dirk |

Warriors can also wield the seven legendary swords below. Changing class keeps your equipped weapon when the new class can use it. Otherwise you switch to your best owned weapon for that class. If you own none, you receive a Common copy of the class default shown above.

Each basic attack randomly picks one of five motions for the equipped weapon: library sword cuts for the longsword, thrusts, hooks and slashes for the dirk, and throws, chops, thrusts and sweeps for the staff and scepter. The bow keeps its five hand-made draws. Consecutive attacks can repeat. The weapon sets the range and the physical attack type. The class supplies base damage and recovery. Mages cast Ember bolt and priests cast Sunstrike with either magical weapon.

A new heir starts with the class's default weapon, Hunting leathers, Bracers and Trail boots, and no headgear or cloak. The creator also lets you start with other gear. Guild management, quests, jobs and recruitment are future work.

## Legendary swords

Legendary swords are rare loot. Each Elite kill has a 3% chance to drop one of the seven, raised by Luck like other drops. Any class can carry one, but only warriors can equip it. Each one swings like the longsword, with the same reach, motions and Strength scaling. Every sword has its own stats, glowing runes, a light that follows the blade and a matching hit flash.

| Sword | Power | Haste | Speed |
| --- | --- | --- | --- |
| Voidblade | +16 | −6% | −2% |
| Fate of the Wanderer | +12 | 0% | +4% |
| Tear of the Divine Dragon | +20 | −12% | −4% |
| Revenge of the Phoenix | +15 | −3% | 0% |
| Sword of Forgotten Dreams | +11 | +6% | +1% |
| Twilight Blade | +14 | −2% | +2% |
| Aurora Radiance | +13 | +3% | 0% |

For comparison, the longsword gives +9 power, −9% haste and −3% speed. Legendary swords ride bare on your back.

## Stats and levels

Heirs start at level 1 with 5 stat points and gain 5 more each level, up to level 100. Spend them on the **Stats** tab of the creator. Each stat caps at 100, and the minus button refunds a point at any time. At level 100 you have 500 points, so no heir can max every stat.

| Stat | Each point gives |
| --- | --- |
| Vitality | +5 max HP, on top of 100 base HP |
| Intelligence | +5% spell damage (Ember bolt and Sunstrike) |
| Agility | +1% movement speed and +3% bow damage |
| Strength | +5% melee damage (longsword and dirk) |
| Luck | +5% loot and loot rarity |
| Charm | +5% negotiation strength |

Going from level n to n + 1 takes 100 × n^1.6 XP, rounded. Level 1 needs 100 XP, level 10 needs 3,981 and level 99 needs 155,961. The HUD shows your health and XP. Goblin and wolf kills award XP and save your progress immediately. Negotiation arrives with a later system.

## Guild hall

At level 0, follow the carpet north past the broken tables. Reception and the empty mission board are left of the double doors. The bar is on the right. Stand in front of the board and press **E** to check for missions.

### Combat

Thorn, Bog and Knuckle spawn alongside the training dummy for testing. Press **Space** or click to attack. In range, you automatically face the nearest available target. Otherwise you attack straight ahead. The bottom panel names the nearest available target and shows when your weapon is ready. The dummy grants no XP.

Goblins only fight back once hit. They chase you and swing when close. Step out of reach before the club lands to dodge. Each hit makes you flinch. At zero HP, you collapse for two seconds, then wake at your starting spot in the hall with full health and keep your XP. Surviving goblins reset. Defeated goblins respawn independently after 60 seconds, even if you leave the room.

Each spawn rolls a random level in the range below. Each level above the minimum adds 20% of the starting values, rounded to the nearest integer.

| Goblin | Levels | HP | Damage per hit | XP per kill |
| --- | --- | --- | --- | --- |
| Thorn and Bog | 1–5 | 30–54 | 5–9 | 30–54 |
| Knuckle (Elite) | 4–7 | 100–160 | 12–19 | 150–240 |

## Loot and inventory

Every defeated goblin or wolf leaves a glowing loot bag. The glow takes the color of the rarest gear inside. Walk up and press **E** to open it. The gold goes straight to your purse. Click **Take** on single items, or press **E** again to take everything. Bags vanish after 2 minutes.

| Enemy | Always | Gear chance | Potion chance |
| --- | --- | --- | --- |
| Thorn and Bog | 1–4 gold + level, 1–2 goblin teeth | 8% | 10% |
| Knuckle (Elite) | 8–16 gold + 2 × level, iron band | 50% | 35% |
| Timber wolf | 1–4 gold + level, wolf pelt | 8% | 10% |
| Brindle (Elite alpha) | 8–16 gold + 2 × level, alpha pelt | 50% | 35% |

Elites also have a 3% chance to drop a legendary sword. Legendary swords are always Epic.

Each Luck point raises gold and every drop chance by 5% of its base value. Chances stop at 100%. Luck also makes Uncommon, Rare and Epic gear more likely. Elites roll better rarities.

Gear drops are random pieces from any slot, including weapons for other classes. A piece's tier is the lowest rarity it drops at, so an Epic-tier cloak only ever drops as Epic, while a Common-tier one can drop at any rarity. Rarity adds random stat affixes that count while the item is worn. They stack with spent points and can exceed the 100-point cap.

| Rarity | Color | Affixes | Points per affix |
| --- | --- | --- | --- |
| Common | Parchment | 0 | — |
| Uncommon | Green | 1 | 1–3 |
| Rare | Blue | 2 | 2–4 |
| Epic | Purple | 3 | 3–6 |

Press **I** to open the inventory. The left column shows what you wear. Head and cloak can be removed. The right column lists your pack, with **Equip**, **Drink** and **Drop** buttons. Dropping puts the item in a loot bag at your feet. Worn items can't be dropped. Press **C** and open **Equipment** to browse the full armor catalog and every weapon your class can wield. Click an item name for the list, or use the arrows. The list includes individual copies of gear you own. Entering the hall keeps your final choices, including previously unowned pieces at their base tier. Browsing alone adds nothing to your pack.

You can carry 50 kg plus 1 kg per Strength point, counting worn gear. Above that limit you move 40% slower until you drop something. Plate weighs 18 kg, the longsword 5 kg, a wolf pelt 2 kg and an alpha pelt 3 kg. Gold weighs nothing. Materials have no use yet.

Minor health potions restore 30% of max HP and Greater ones restore 60%. Press **Q** to drink the smallest potion that heals you fully, or your largest if none does. Potions share a 5-second cooldown. You keep your inventory and gold when defeated.

Saves made before the inventory existed keep their look. Each piece the heir was wearing becomes a Common item.

## Briarwell

From the guild hall, follow the carpet north to the double doors and press **E**. Outside, the hall stands at the north end of the square. The well marks its center. The ruined market is southwest and the garden is east.

Briarwell spans 450 metres east to west and 350 metres north to south. Follow the road east past the garden and cross the stone arch bridge into the apple orchards. The river also has four shallow crossings, two on either side of the bridge. Look for pale stones in the water. Deep water blocks travel. The river flows south, with foam along the banks and ripples and splashes as your boots enter the shallows.

The lanes lead to farmland, wooded hills and 120 level building plots. Step between the teal and gold stakes to see the plot number and dimensions. Sizes range from 10 × 10 to 20 × 16 metres. Construction is reserved for a later version.

All five buildings have interiors. Approach the front door on the south side to enter. Use the door at the top of each room to go back out. The Vale family lives in the northeast cottage. The western cottage has lost part of its roof, the smithy is west of the well, and the abandoned bakery is in the southeast.

Tess carries water from the well, Mira tends the beans, and Oren works between the anvil and forge. Their routines repeat while you explore the village. Approach them for a short conversation. They gesture as they talk, and you fold your arms and nod at each new line.

## Wolf pack

Leave the hall and walk north around either side of the building. Two wolves (levels 1 and 3) and an Elite alpha (level 4) wait on the hillside behind it. Click or press **Space** to attack the nearest visible wolf within weapon range. Each wolf fights back only after you hit it. Step out of reach during the wind-up to dodge a bite. Breaking line of sight or moving more than 15 m from a wolf's spawn sends it home at full health.

| Wolf | Level range | Starting HP | Bite damage | XP per kill |
| --- | --- | --- | --- | --- |
| Timber | 1–5 | 50 | 7 | 30 |
| Brindle (Elite alpha) | 4–7 | 120 | 13 | 150 |

The table shows values at the lowest level for each rank. Each additional level adds 20% of the starting value to HP, damage and XP. Round the final result to the nearest integer. Defeated wolves return after 30 seconds with a random level in their range. If you fall, you collapse for two seconds and wake up in the guild hall at full HP with your level and XP intact.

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
| Click or Space | Attack the nearest target in reach, or attack straight ahead anywhere, including indoors |
| R | Draw or stow your weapon without attacking |
| E | Inspect the mission board, open a loot bag, take everything from it, use a door, talk, advance dialogue or say goodbye |
| I | Open or close the inventory |
| Q | Drink a health potion |
| Escape | Close the inventory or a loot bag, or leave a conversation early |
| C | Return to the creator and reset the room |

Press **R** to keep your weapon drawn while exploring and fighting. Press **R** again to put it away. Attacking with a stowed weapon draws it automatically for 1.6 seconds after your last attack. Attacks without a target use the same recovery time and deal no damage.

Enter the hall to save your current name, appearance, level and stats locally. On launch the creator loads the most recent heir. Entering again replaces the same save. Entering from the creator restores your health and resets living targets.

## Mine preview

Run `Tools/mac.sh play -Mine -MineSeed=47` to explore [Deepbell Mine](Art/Mines/README.md). Press **E** to mine, board or get out. Use **WASD** to walk or choose a track at a stop. **R** returns you and the cart to the start. **N** generates the next seed. The preview leaves your character save untouched.

[Cutaway](Art/Mines/Deepbell.png) · [36 models](Art/Mines/Kit.png) · [Unreal gameplay](Art/Mines/Gameplay.png) · [Blender scene](Art/Mines/Mines.blend)

## Dungeon preview

Play one of [five seeded dungeons](Art/Dungeon/Themes/README.md) with `Tools/mac.sh play -Dungeon -DungeonTheme=Forest -DungeonSeed=47`. Choose Desert, Forest, Mountain, Mine or Tomb. Open all the chests to clear a map and press N for the next seed.

Run `Tools/mac.sh play -Dungeon` to try [The Watchers’ Vault](Art/Dungeon/README.md) with a fresh heir. Use WASD or the arrows to move, Shift to run, the wheel to zoom, E to interact and R to return to the bridge. The preview leaves your save untouched.

[Bridge](Art/Dungeon/Causeway.png) · [Level overview](Art/Dungeon/Overview.png) · [Blender scene](Art/Dungeon/Dungeon.blend)

## Medieval map

Run `Tools/mac.sh play -MedievalMap` to explore a separate 64 × 56 m map. You start at the market crossroads facing the gatehouse. Walk straight through the arch to the keep, or turn right and cross the bridge to the windmill and fields. The map uses a temporary heir and leaves your save and Briarwell alone.

Walk up to a door and press **E** to enter. The six village buildings, keep, round tower and square tower face south. The gatehouse door is on the courtyard side of the eastern pier. Both bastion doors face into the courtyard. Press **E** by the ground-floor door to leave.

The keep has four 26 × 18 m interiors behind its original façade. Enter the great hall through its double doors. Walk north up the stairs on the right to reach the armoury, royal chambers and high council chamber. Take the stairs on the left to descend. The change happens automatically halfway along each flight. Each floor has its own activity.

Follow the prompt to a workstation and press **E** to use it. Press again to reverse the change or collect the result. Try serving the tavern feast, milling flour or stoking the forge. Any bed lets you rest until dusk or dawn. Changes last for this visit to the map. Flight takes you outside and switching back returns you to the heir in the room.

| Key | Action |
| --- | --- |
| WASD or arrows | Walk or fly relative to the camera |
| Left Shift | Move faster |
| F | Switch between walking and free flight. Returning to walking takes you back to the heir |
| M | Enter flight with the entire map in view |
| E | Enter or leave a room, use furniture, or climb in flight |
| Click or Space | Attack straight ahead on foot, indoors or outside |
| R | Draw or stow your weapon on foot |
| Q / T | Orbit outdoors on foot. Q descends in flight |
| Mouse | Hold the right button to look around on foot. In flight, move the mouse to steer |
| Scroll | Zoom on foot or move along the viewing direction in flight |
| N / H | Switch between day and night or hide and show controls |

[Day](Art/Medieval/Day.png) · [Night](Art/Medieval/Night.png) · [25 models](Art/Medieval/Models.png) · [20 terrain tiles](Art/Medieval/Tiles.png) · [15 rooms](Art/Medieval/Interiors.png) · [Four keep floors](Art/Medieval/Keep.png)

[Medieval.blend](Art/Medieval/Medieval.blend) contains the assembled town, 45 outdoor assets, 15 rooms and their activity meshes. The interiors sit south of town. Toggle the Activities collection to preview changes. Roads and waterways use 25 cm cells. The 8 m terrain tiles snap together at ground level. The timber framing, masonry, props and foliage use centimetre dimensions to match Briarwell and the heir. Repeated objects share mesh data. Edit in Blender's Edit Mode, save, then run `blender -b Art/Medieval/Medieval.blend --python-exit-code 1 -P Art/export.py` to update the meshes and collision boxes in `Content/Voxels/Medieval`.

[world.py](Art/Medieval/world.py) controls outdoor placement and collision. [rooms.py](Art/Medieval/rooms.py) defines the rooms, furniture and door positions used to generate `rooms.txt`. The game reads each model name, north and east position in centimetres, yaw in degrees and glow flag from `map.txt`. Run `blender -b --factory-startup --python-exit-code 1 -P Art/Medieval/create.py -- --preview` to regenerate the layout, Blender file, game assets and previews. This replaces manual edits.

## Skeleton showcase

[Watch the review](Art/Skeletons/Review.mp4), [open the offline 3D lineup](Art/Skeletons/Skeletons.html) in a WebGL 2 browser or run `Tools/mac.sh play -SkeletonShowcase` in Unreal. The five candidates carry broken swords. The showcase leaves normal encounters and saved characters untouched.

| Key | Skeleton | Weapon and attack |
| --- | --- | --- |
| 1 | Rattle | A chipped shortsword and a quick chop |
| 2 | Skitter | A curved sabre and a low lunging cut |
| 3 | Bastion | A heavy greatsword and an overhead cleave |
| 4 | Veil | A cup-hilt rapier and a fencing thrust |
| 5 | Regent | A gilded blade and a sweeping backhand |

In Unreal, press **0** for the lineup, **Left / Right** to change motion, **R** to repeat the current motion and **Space** to pause. In the browser, drag to orbit, click a skeleton to focus, scroll to zoom and scrub the timeline to compare poses. Press **Escape** to return to the lineup.

[Skeletons.blend](Art/Skeletons/Skeletons.blend) contains a collection per skeleton. Idle, walk, attack, hit and death start at frames 1, 62, 93, 130 and 149 at 30 fps. Walk cycles play in place. Edit the individual [model scripts](Art/Skeletons) to keep changes across rebuilds. The following commands replace the generated Blender scene, viewer and Unreal assets and check all five clips per model.

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Skeletons/create.py
python3 Tests/skeletons.py
```

## Goblin showcase

[Thorn and Bog](Art/Goblins/Melee.gif) are the standard melee goblins. Thorn carries a spiked branch and Bog carries a stone club. **Knuckle** is the **Elite** goblin and carries a heavy iron-banded club. Shard and Kettle remain in the showcase for reference.

[Watch the lineup](Art/Goblins/Review.mp4) or run `Tools/mac.sh play -GoblinShowcase` for the interactive Unreal preview. The showcase loops through idle, walk, attack, hit and death in sync. It skips character creation and leaves your saved heir alone.

| Key | Action |
| --- | --- |
| 1–5 | Focus on Knuckle, Shard, Bog, Kettle or Thorn |
| 0 | Return to the lineup |
| Left / Right | Move to the previous or next motion |
| R | Toggle repeating just the current motion |
| Space | Pause or resume |

[Goblins.blend](Art/Goblins/Goblins.blend) contains a collection for each goblin. Select a mesh to edit its geometry or pose. The timeline markers start at frames 1, 62, 93, 130 and 149. Walk cycles play in place.

Each goblin's Python file defines its meshes, pivots and poses. Run `blender -b --factory-startup --python-exit-code 1 -P Art/Goblins/create.py` to rebuild the Blender scene and Unreal meshes and motion samples from those files. This replaces manual edits to the generated scene. The review video is a separate render.

## Art

[Kingdom & Siege](Art/Kingdom/README.md) contains [283 exhibits](Art/Kingdom/Catalog.png) and 70 animation clips. Run `Tools/mac.sh play -KingdomGallery` to walk the collection. Use Q and E to jump between categories and F to inspect a model.

See [Wolves](Art/Wolves/README.md) for the animated Timber and Brindle models, viewer and Unreal export.

Open [Village.blend](Art/Village.blend) to edit [Briarwell](Art/Village.png). The four smaller interiors sit south of the outdoor map in the Blender scene. Export edits with `blender -b Art/Village.blend --python-exit-code 1 -P Art/export.py`. The Village scene exports into `Content/Voxels/Village`. Running `blender -b --factory-startup --python-exit-code 1 -P Art/village.py -- --preview` regenerates the source scene, meshes and preview, replacing manual edits.

[Highlands](Art/highlands.py) lays out the landscape in metres east and north of the well. It generates the walkable terrain and bridge, river, survey stakes, crops and trees. The Blender exporter writes plot centres and half extents to `plots.txt` and vertex instance positions to `groves.txt` in Unreal coordinates (centimetres, north then east). The game uses those positions to share meshes for repeated vegetation. The terrain and bridge deck supply their own collision surfaces.

The river uses [a custom Unreal material](Tools/river.usf) for animated currents, depth coloring, foam and screen-space reflections. [The material script](Tools/river.py) embeds the shader in `Content/Art/M_River.uasset`. Running `Tools/mac.sh play` regenerates it when the script or shader changes. Blender uses static glints for the preview. The game reads the separate water surface and rocks from `River.vxm` and `Banks.vxm`, and uses the animated boot positions to trigger wakes.

### Ember

Choose **Character → Appearance → Ember** with any class. Change headgear, cloak, torso, gloves, boots and weapon in **Equipment** or from your inventory. Ember keeps her face, hair, horns and tail. **Restore Ember outfit** removes headgear and restores her tunic, cuffs, boots and cape while keeping the weapon. These pieces use the stats and weight of Hunting leathers, Bracers, Trail boots and Crimson cape respectively. Custom characters display the equivalent standard pieces.

Run `Tools/mac.sh play -EmberEquipment` to open the creator on Ember’s Equipment tab. Entering the hall saves the selected character and gear.

[Creator](Art/Ember/Creator.png) · [Equipment](Art/Ember/Equipment.png) · [Bow attack](Art/Ember/Attack.png) · [Portrait](Art/Ember/Ember.png) · [Face](Art/Ember/Face.png) · [Turnaround](Art/Ember/Turnaround.png) · [Cape on and off](Art/Ember/Cape.png) · [Cloaks in game](Art/Ember/CapesInGame.png) · [Blender model](Art/Ember/Ember.blend)

Ember uses the supplied Meshy model with an 18-bone rig, 87,774 triangles and the original 4K base color texture. The creator displays the original pose with the full outfit and a resting pose with mixed gear. The Blender rig has separate material slots for the body, tunic, boots, cuffs and cape. The cape has its own mesh island. Only the torso and cape bones move it, so swapping cloaks leaves the hair and tail intact. The raised hand was fused to the coat, so a mirrored copy of the free sleeve and hand takes its place during play. The heir's motion clips and weapon targets drive the rig.

The game loads the assets in `Content/Art/Ember`. After editing `Art/Ember/Ember.blend`, run these commands from the project root on Mac to update them.

```sh
blender -b -Y Art/Ember/Ember.blend --python-exit-code 1 -P Art/Ember/export_ember.py
editor="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$editor" "$PWD/Cyradil.uproject" -run=pythonscript -script="$PWD/Art/Ember/import_ember.py" -AllowCommandletRendering -unattended -nop4 -nosplash
Tools/mac.sh play -CyradilSmoke -Ember -unattended
```

To rebuild the rig from the original unrigged Meshy file, run `blender -b -Y "$MESHY_BLEND" --python-exit-code 1 -P Art/Ember/create.py` before exporting. This replaces edits in `Ember.blend`. Append `-- --neutral` to write a gameplay pose to `.artifacts/meshy/Neutral.blend` instead.

### Character motion

The heir and villagers move with clips from Quaternius' [Universal Animation Library](https://quaternius.com/animviewer.html) 1 and 2 (CC0), stored in [Art/Heir/Library](Art/Heir/Library). Walk, jog and sprint blend by speed and share one phase so the boots stay planted. Villagers draw water, water the beds, sow, harvest, hammer and kneel at the forge.

[motion.py](Art/Heir/motion.py) retargets the library skeleton onto the voxel parts and writes `Content/Voxels/Heir/motion.bin`. The `CLIPS` and `ATTACKS` tables at the top choose the source clips and attack contact times. Rebuild and preview with:

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Heir/motion.py
blender -b --factory-startup --python-exit-code 1 -P Art/Heir/preview.py -- /tmp/heir Walk Sword0
```

The preview writes one eight-frame sheet per clip. Leave out clip names to render all of them. The libraries have no wolf or bow motion, so wolves and bow draws keep their own animation.

See [Legendary swords](Art/Legendary/README.md) for the sword models and their converter.

See the [character turnaround](Art/Turnaround.png) and [sage equipment](Art/Sage.png). Open [Cyradil.blend](Art/Cyradil.blend) in Blender 5.3. The visible character wears the forest hood and quiver cloak. Alternate parts are hidden in the Outliner. The game assembles the chosen pieces at runtime.

[Windswept and Feathered](Art/Hair.png) are the last two hair styles in the character creator. Set headgear to Bare to see the full cuts. [hair.py](Art/hair.py) builds each cut and its tucked version for headgear.

The loot bag mesh comes from [bag.py](Art/bag.py). Run `python3 Art/bag.py` to rewrite `Content/Voxels/Bag.vxm`. It needs no Blender.

Save edits and export with `blender -b Art/Cyradil.blend --python-exit-code 1 -P Art/export.py`. Use flat faces with a uniform Pigment color per face. Apply mesh changes in Edit Mode. The game sets part transforms from their pivots. Barrier empties supply axis-aligned collision boxes. The exporter swaps X and Y and stores each triangle as three float32 positions followed by four linear color bytes. Units are centimeters.

Running `blender -b --factory-startup --python-exit-code 1 -P Art/create.py -- --preview` **replaces the Blender file** from the original generation scripts, exports the geometry, and renders the [room](Art/Hall.png) and [character](Art/Hero.png).

To render the three-view sheet from the saved model, run `blender -b Art/Cyradil.blend --python-exit-code 1 -P Art/turnaround.py`.

### Gear

Each slot's extra gear lives in its own script under [Art/gear](Art/gear): `head`, `cloak`, `torso`, `hands`, `feet`, `staff`, `longsword`, `scepter`, `dirk` and `bow`. `hero.py` runs every script, so `create.py` builds them with the rest of the hero. Stats and names live in matching `Source/Cyradil/Gear/*.inl` files, one line per item in mesh order. An item's position in its list sets its mesh number, so add new items at the end only. New weapons start at `Weapon12`, after the starters and the legendary swords. Each block of eight lines is one tier, from Common to Epic.

To rebuild a single slot, export its meshes and render its contact sheet, run:

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/gear/sheet.py -- head
```

The sheet is saved as `Art/gear/head.png`, one tier per row. Add `--focus 12` to render item 12 from three angles into `/tmp/cyradil-gear` without exporting. For torso pieces, add `--body 1` to preview the female body.

## Development

```sh
Tools/mac.sh editor
Tools/mac.sh play -CyradilSmoke -unattended
Tools/mac.sh play -CyradilSmoke -CyradilWolves -unattended
Tools/mac.sh package
python3 Tests/art.py
python3 Tests/goblins.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/goblin_combat.cpp -o /tmp/cyradil-goblins
/tmp/cyradil-goblins
Tools/mac.sh play -CyradilCombat -CyradilSmoke -unattended
Tools/mac.sh play -GoblinShowcase -CyradilSmoke -unattended
Tools/mac.sh play -MedievalMap -CyradilSmoke -unattended
python3 Tests/medieval.py
Tools/mac.sh play -CyradilLoot -CyradilSmoke -unattended
python3 Tests/village.py
python3 Tests/wolves.py
python3 Art/Legendary/convert.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/wolves.cpp -o /tmp/cyradil-wolves
/tmp/cyradil-wolves
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/training.cpp -o /tmp/cyradil-training
/tmp/cyradil-training
python3 Tests/heir_motion.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/loot.cpp -o /tmp/cyradil-loot
/tmp/cyradil-loot
```

Packaging produces a local development build under Builds. Distribution signing and notarization are separate.
