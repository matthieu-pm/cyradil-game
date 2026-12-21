# Cyradil

An angled top-down fantasy RPG about inheriting a guild hall from a grandfather you never met.

The first scene lets you create an heir and practice attacks inside the abandoned guild hall. Choose Human, Elf, Ash or Ember. Human and Elf have a Male/Female body selector. Old Custom saves keep their gear and progress. Humans and dwarves become Human, elves and dark elves become Elf, and demonic characters become Ash or Ember according to body. Every class can wear any headgear, cloak, torso piece, gloves and boots in the catalog. Equipment changes attack damage, recovery and movement speed. Characters keep their original clothing in the creator and during play. Equipped weapons and work tools remain visible.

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

A new heir starts with the Human outfit and the class's default weapon. The creator also lets you start with other gear. Manage the guild at the planning table inside the hall.

## Spells and techniques

In the hall or village, press **K** to open the [spellbook](Art/Spells/Spellbook.png). Pick a spell and click a slot or press **1–5** to assign it. Assigning a spell already on your bar swaps the two slots. Close the book with **K** or **Escape**, then press **1–5** to cast. Your five slots and mastery counts are saved separately for each class. Click and Space still perform the basic attack.

Each class starts with three abilities. Another unlocks at levels 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 21, 24, 28, 32, 36, 40 and 45. Select a locked spell to preview its three ranks. Land 10 successful casts to earn rank II and 30 total to earn rank III. Each cast counts once, including a hit on the training dummy or a successful self-cast. Hitting several enemies or dealing damage over time gives no extra mastery.

Each ability has its own icon, windup and impact. The [casting comparison](Art/Spells/Casting.jpg) shows five abilities mid-cast and on release. The class links below show all 20 rank III effects for each class.

| Class | Resource | Examples |
| --- | --- | --- |
| [Mage](Art/Spells/Mage.jpg) | Mana | Cinder Tongue, Gravity Well, Death of a Star |
| [Warrior](Art/Spells/Warrior.jpg) | Stamina | Raking Cut, Shin Sweep, Iron Tortoise |
| [Priest](Art/Spells/Priest.jpg) | Mana | Prayer of Dawn, Veil of Faith, Final Judgment |
| [Assassin](Art/Spells/Assassin.jpg) | Stamina | Find the Seam, Fan of Razors, Twist the Knife |
| [Archer](Art/Spells/Archer.jpg) | Stamina | Snap Shot, Pinning Shot, Firepot Arrow |

Each resource starts at 100. Regeneration begins one second after casting at 8 mana or 11 stamina per second. Each ability has its own cooldown even if moved to another slot. A cast needs a target in reach unless it affects only the caster. Damage scales with the equipped basic attack. The book displays damage, reach, status effects, costs and cooldowns. [See the five classes in combat](Art/Spells/Combat.jpg).

The game blends the weapon clips with the torso, hand and aim poses in [SpellMotion.h](Source/Cyradil/SpellMotion.h). The same spell always starts from the same clip. The effects in [SpellEffects.cpp](Source/Cyradil/SpellEffects.cpp) follow the cast and recovery timers.

Spell effects use the cartoon style of SquigglyFish's CC0 "Godot 4 Earth, Water & Wind Spells VFX + SFX Sampler": flat light, mid and dark tones with a dark outline. Each spell keeps its own theme and colour. Every frame, [the effect canvas](Source/Cyradil/SpellFx.h) rebuilds one mesh with three materials:
- The [cartoon shader](Tools/spell.usf) draws splashes, swirls, funnels, wisps, leaves, dust, foam, cracks, ripples, puddles, flames and magic circles.
- The [light shader](Tools/spell_light.usf) adds flashes, halos, glowing strokes and glints.
- The [solid shader](Tools/spell_solid.usf) draws faceted rock, ice and crystal that crumbles away with glowing seams.

The shared shader helpers are in [spell_common.usf](Tools/spell_common.usf). The Mac build runs [the material generator](Tools/spell.py) when a shader changes or a material is missing. The building blocks shared by all classes, such as flashes, splashes, funnels, crowns, bolts and particle sprays, are in [SpellKit.h](Source/Cyradil/SpellKit.h). Each class draws its 20 spells in its own file in [Source/Cyradil/Spells](Source/Cyradil/Spells), such as [MageVisuals.inl](Source/Cyradil/Spells/MageVisuals.inl). An effect plays for 1.25 seconds after release, whatever the attack recovery.

The six sampler effects also exist as standalone actors in [PackFx.h](Source/Cyradil/PackFx.h): Boulder, Stone Spikes, Water Impact, Tidal Nova, Tornado and Wind Aura. Spawn one with `ACyradilPackFx::Play(World, EPackFx::TidalNova, Location)`. You can pass a direction, a scale and a colour. One-shot effects free themselves when they end. Boulder and Wind Aura follow the actor and loop until `Stop()`. [See all six effects](Art/Spells/PackFx.jpg).

The spell gallery test saves two views per ability in `Saved/Screenshots/MacEditor`:
- Files starting with `Vfx1_` show the windup.
- Files starting with `Vfx2_` show the impact 0.2 seconds after release.

Files are numbered in class and spellbook order from 00 to 99. Add `-SpellClass=N` (0–4) to capture one class only. `-CyradilPackFx` plays the six standalone effects and saves three views of each as `Pack<effect>_<1-3>.png`.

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

Going from level n to n + 1 takes 100 × n^1.6 XP, rounded. Level 1 needs 100 XP, level 10 needs 3,981 and level 99 needs 155,961. The Guildkeeper HUD shows health, mana, stamina and XP. Goblin and wolf kills award XP and save your progress immediately. Negotiation arrives with a later system.

## Guild hall

At level 0, follow the carpet north past the broken tables. The planning table and mission board are left of the double doors. The bar is on the right. Walk up to the table and press **E** to open the village plan.

At the board, press **E** and click a poster to see the objective and reward. Choose **Accept mission** to start tracking. You can take both posters at once. Gather four new units of the requested goods and keep them in stock, or defeat three wolves or goblins. Open the poster again to deliver or claim. The planning table handles buildings, members and supplies.

Select an adventurer under **Members** to meet them near the training dummy. Talk to an adventurer in the hall or on village patrol with **E**, then choose **Follow me** with **E**. **Esc** cancels. Up to three adventurers travel with you and fight enemies you engage. Talk again to send someone back to patrol. Assigning a workplace also takes them out of your party. Party membership and accepted missions are saved.

The first renovation clears the rubble and repairs the hall furniture. At rank 3, take the stairs on the right with **E** to reach the sleeping quarters. Rank 6 adds a study and rank 9 opens the guildmaster’s suite. Use **E** beside a bed to restore health or at the door to go down one floor. The south wing remains accessible separately.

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

Press **I** to open the inventory. The left column shows equipped items. Head and cloak can be removed. Filter the pack grid by gear, potions or materials. Select a piece to compare its damage, haste and speed with your equipped gear. Use **Equip**, **Drink** or **Drop** on the selected item. Dropping puts the item in a loot bag at your feet. Use **Undo drop** before you close the inventory or the bag vanishes. Worn items can't be dropped. Press **C** and open **Equipment** to browse the full armor catalog and every weapon your class can wield. Click an item name for the list, or use the arrows. The list includes individual copies of gear you own. Entering the hall keeps your final choices, including previously unowned pieces at their base tier. Browsing alone adds nothing to your pack.

You can carry 50 kg plus 1 kg per Strength point, counting worn gear. Above that limit you move 40% slower until you drop something. Plate weighs 18 kg, the longsword 5 kg, a wolf pelt 2 kg and an alpha pelt 3 kg. Gold weighs nothing. Materials have no use yet.

Minor health potions restore 30% of max HP and Greater ones restore 60%. Press **Q** to drink the smallest potion that heals you fully, or your largest if none does. Potions share a 5-second cooldown. You keep your inventory and gold when defeated.

Saves made before the inventory existed keep their look. Each piece the heir was wearing becomes a Common item.

## Briarwell

Leave the hall by the double doors. The path runs south through the flowering court to the well. Turn west for the forge and the hillside lanes, east for the garden, river walk and stone bridge, or south for the ruined market and town hall. The river flows south through the 450 × 350 metre valley. Pale stones mark the four wading routes. Deep water blocks travel.

### Rebuild the village

Use **E** at the hall planning table. The charter chest grants 90 gold once, with 30 wood and 18 ore in store. Choose one of the 23 numbered sites, pick **Guild house**, cycle the eight designs with the arrows and choose **Build**. The first house takes ten seconds. Recruit a member under **Members**, then build a workplace and assign a job. New members patrol until assigned. Press **Esc** to leave the table.

- Every guild parcel is 12 × 12 metres. Houses sleep two, four or six members at levels 1, 2 and 3. Eight fully upgraded houses fit all 48 members and leave room for every workplace and the library. You can swap finished buildings and rehouse occupants when removing a surplus house.
- C1 through C12 are civilian cottages, including the western ruin. Repair one for 6 gold, 2 wood and 1 ore. Two residents return at each level, separate from guild capacity. Members and villagers follow the streets between home and daytime destinations. A game day lasts two minutes.
- The heir runs the guild hall. Recruitment, construction, repairs, upgrades and contracts earn reputation. The hall starts at level 0. Rank N requires 10 × N² reputation and a paid renovation. Each rank adds a gold piece per production cycle and three per contract. Look for the new wing entrance along the south wall after the first renovation. Ranks 3, 6 and 9 each raise the roof by a full storey. Both side wings open out at rank 5 and gain upper galleries at rank 7. Rank 10 crowns the entrance with the guild crest. The town hall, Vale cottage, forge and seed pantry also have upgrades.
- Every 30 seconds the village gathers basic supplies and pays patrol income. Each staffed workshop can make one unit per worker per level per cycle if supplies allow. The storehouse buys wood and ore and sells goods in batches of up to five. Deliver four requested goods or defeat three wolves or goblins to claim a contract.
- Press **E** at a front door to enter. Step away from the exit to use services. Rest in a house, share a meal at a stocked bakery or tavern, or bottle a tonic at the apothecary. Construction, assignments, stock, time and reputation save with the heir. Progress runs during play.

| Job | Workplace | Output or benefit |
| --- | --- | --- |
| Farmer | Farm | Grain |
| Baker | Bakery | Grain into bread |
| Alchemist | Apothecary | Tonics |
| Miner | Ore yard | Ore |
| Smith | Smithy | Ore into tools |
| Lumberjack | Lumberyard | Wood |
| Builder | Builder's shop | Faster construction |
| Jeweler | Jeweler | Ore into gems |
| Tailor | Tailor | Hides into cloth |
| Cook | Tavern | Fish into meals |
| Hunter | Hunting lodge | Hides |
| Fisherman | Fishery | Fish |
| Enchanter | Enchanter | Gems into runes |
| Merchant | Market | Better prices and gold income |

The library improves patrol earnings. The Vale garden and pantry supply grain, Oren's forge provides ore, and the town hall improves sale prices.

From the market, pass under the pennants and follow the stone path past the long table to the town hall bell tower. Press **E** beside Mayor Alden on the left of the steps to talk about the Vales. Use **E** at the double doors to explore the council room.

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
| Scroll | Zoom in for a close-up or out for an overview. Steps get finer as you approach your character. |
| Click or Space | Attack the nearest target in reach, or attack straight ahead anywhere, including indoors |
| R | Draw or stow your weapon without attacking |
| M | Browse the world map and location levels. Press M or Escape to close. |
| K | Open or close your class spellbook |
| 1–5 | Cast a spell, or assign the selected spell while the book is open |
| E | Inspect the mission board, open a loot bag, take everything from it, use a door, talk, advance dialogue or say goodbye |
| I | Open or close the inventory |
| Q | Drink a health potion |
| Escape | Close the spellbook, inventory or a loot bag, or leave a conversation early |
| C | Return to the creator and reset the room |

Staff and scepter attacks cost 12 mana. Bow, sword and dirk attacks cost 8 stamina. Sprinting drains 15 stamina per second. At zero stamina you walk until you recover 20. After a basic attack or sprint, the spent resource starts recovering after 0.65 seconds at 10 mana or 20 stamina per second. Spells draw from the same pools and use the recovery rates listed above. The five numbered slots show your equipped spells, cooldowns and level requirements.

Press **R** to keep your weapon drawn while exploring and fighting. Press **R** again to put it away. Attacking with a stowed weapon draws it automatically for 1.6 seconds after your last attack. Attacks without a target use the same recovery time and deal no damage.

The creator loads the most recent heir. Drag the model to rotate it, or use the arrows and **Close-up** to inspect your appearance. **Enter hall** saves your edits locally and restores health, mana and stamina. **Back to hall** discards your edits. **New heir** starts a level 1 draft with five stat points and starter gear. Replacing an existing save requires a separate confirmation when you enter the hall.

## Mine preview

Run `Tools/mac.sh play -Mine -MineSeed=47` to explore [Deepbell Mine](Art/Mines/README.md). Press **E** to mine, board or get out. Use **WASD** to walk or choose a track at a stop. **R** returns you and the cart to the start. **N** generates the next seed. The preview leaves your character save untouched.

[Cutaway](Art/Mines/Deepbell.png) · [36 models](Art/Mines/Kit.png) · [Unreal gameplay](Art/Mines/Gameplay.png) · [Blender scene](Art/Mines/Mines.blend)

## Dungeon preview

Play one of [five seeded dungeons](Art/Dungeon/Themes/README.md) with `Tools/mac.sh play -Dungeon -DungeonTheme=Forest -DungeonSeed=47`. Choose Desert, Forest, Mountain, Mine or Tomb. Open all the chests to clear a map and press N for the next seed.

Run `Tools/mac.sh play -Dungeon` to try [The Watchers’ Vault](Art/Dungeon/README.md) with a fresh heir. Use WASD or the arrows to move, Shift to run, the wheel to zoom, E to interact and R to return to the bridge. The preview leaves your save untouched.

[Bridge](Art/Dungeon/Causeway.png) · [Level overview](Art/Dungeon/Overview.png) · [Blender scene](Art/Dungeon/Dungeon.blend)

## Harbor and fleet

[Day](Art/Harbor/Harbor.png) · [Dusk](Art/Harbor/Dusk.png) · [60 models](Art/Harbor/Catalog.png) · [Blender scene](Art/Harbor/Harbor.blend) · [GLB pack](Art/Harbor/Harbor-GLB.zip)

The [harbor kit](Art/Harbor/README.md) includes six boats, a wreck, waterfront buildings, modular docks, market goods and shore vegetation. The assembled port is a static Blender scene. Individual VXM2 meshes live in [Content/Voxels/Harbor](Content/Voxels/Harbor).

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

## Vellmoor

[Dusk](Art/Vellmoor/Dusk.png) · [Market](Art/Vellmoor/Market.png) · [Harbor](Art/Vellmoor/Harbor.png) · [Art notes](Art/Vellmoor/README.md)

Run `Tools/mac.sh play -Vellmoor` to visit Vellmoor, a walled harbour city at dusk, ringed by a river that opens into a bay. You arrive across the south bridge as Wanderer, a temporary heir with 300 gold, some spare gear and pelts to sell. Nothing you do in Vellmoor is saved, and your real heir is untouched. If you fall, you wake at the south gate.

More than 90 townsfolk keep the city busy. Guards patrol the walls, porters work the piers, stallholders call out in the market and pilgrims climb to the cathedral. Walk up to anyone and press **E** to talk. Press **E** at a door to go in, and again by the exit to go back out.

| Place | What you can do |
| --- | --- |
| Hollin's Apothecary | Buy Minor and Greater healing potions |
| Brask & Daughters, armourers | Buy weapons and armour, and sell your gear |
| The Vellmoor Trading Post | Sell pelts, teeth and other materials, and buy basic supplies |
| Saltmarsh Imports, in the harbour warehouse | Buy rare and epic gear at a premium, sometimes a legendary |
| The Tidewardens' guildhall | Meet a rival guild, its guildmaster and members, and read their contract board |
| The Drowned Lantern | A busy tavern |
| The Cathedral of Saint Vell | Worshippers at the pews and the altar |

Talk to a shopkeeper to trade. Each point of Charm takes 5 % off what you pay, up to 40 %, and adds 5 % to what you earn, up to 50 %. Shops restock each time you walk in. Press **Esc** to leave a shop or the board.

## Model showcase

Run `Tools/mac.sh play -ModelShowcase` to open the viewer. It leaves gameplay and saved characters untouched.

The originals page includes the [Adventurer](Art/Showcase/Adventurer.blend), [Female Adventurer](Art/Showcase/AdventurerFemale.blend), [Rimeclaw Bear](Art/Showcase/Rimeclaw.blend) and [Volcanic Hydra](Art/Showcase/Hydra.blend). The [portrait comparison](Art/Showcase/Portraits.jpg) shows the previous reduction, the current rig and the source FBX from left to right.

Use **Up / Down** to cycle between the originals and [four pages of travelers](Art/Showcase/Travelers.jpg). The two male pages and two female pages follow the same order of ten professions. Each traveler's clothing and hair are part of the skinned mesh. The [portrait sheet](Art/Showcase/TravelerFaces.jpg) places matching pairs in the same column. The [Blender scenes](Art/Showcase/Travelers) contain five named meshes per armature. Use the Outliner to switch the visible mesh.

Use **1–5** to focus a model, **0** for its lineup, **Left / Right** to change motion, **Space** to pause, **R** to repeat and **A / D** to turn a focused model. Page changes keep the current focus slot when available. The originals share idle, walk, attack, hit and death. The adventurers use Sword2 for attack and HitChest for hit. Focus either original adventurer or open any traveler page to browse all 33 bare-handed heir motions.

Each base scene includes the texture and a 30 fps action with timeline markers. Unreal reads clip boundaries from `Content/Voxels/Showcase`. To regenerate the Blender files from the four Meshy FBX archives, run the following from the project root. This replaces manual edits.

```sh
blender -b -Y --factory-startup --python-exit-code 1 -P Art/Showcase/prepare.py -- ~/Downloads
blender -b -Y --factory-startup --python-exit-code 1 -P Art/Showcase/create.py
blender -b -Y --factory-startup --python-exit-code 1 -P Art/Showcase/travelers.py
```

To import the checked-in rigs or your own edits, keep the same clip and mesh names. Append `-- --all-frames` to the Blender test command to check every frame of every traveler motion.

```sh
Tools/mac.sh build
for file in Art/Showcase/*.blend; do
    blender -b -Y "$file" --python-exit-code 1 -P Art/Showcase/create.py -- export
done
for file in Art/Showcase/Travelers/*.blend; do
    blender -b -Y "$file" --python-exit-code 1 -P Art/Showcase/travelers.py -- --export
done
editor="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$editor" "$PWD/Cyradil.uproject" -run=pythonscript -script="$PWD/Art/Showcase/import_models.py" -AllowCommandletRendering -unattended -nop4 -nosplash
"$editor" "$PWD/Cyradil.uproject" -run=pythonscript -script="$PWD/Art/Showcase/import_travelers.py" -AllowCommandletRendering -unattended -nop4 -nosplash
blender -b -Y --factory-startup --python-exit-code 1 -P Tests/showcase.py
Tools/mac.sh play -ModelShowcase -CyradilSmoke -unattended
```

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

[Japanese canal town](Art/Japanese/README.md) includes 56 editable voxel models, Cyradil meshes and a staged waterfront in [daylight](Art/Japanese/Day.png) and [at night](Art/Japanese/Night.png).

[Kingdom & Siege](Art/Kingdom/README.md) contains [283 exhibits](Art/Kingdom/Catalog.png) and 70 animation clips. Run `Tools/mac.sh play -KingdomGallery` to walk the collection. Use Q and E to jump between categories and F to inspect a model.

See [Wolves](Art/Wolves/README.md) for the animated Timber and Brindle models, viewer and Unreal export.

Open [Village.blend](Art/Village.blend) to edit [Briarwell](Art/Village.png). The five original smaller interiors sit south of the outdoor map. [Renewal](Art/renewal.py) builds the hidden modular facades, furnishings, rooms and hall stages. Plot markers have stable numeric IDs. The first 23 belong to the guild and the next 11 hold civilian cottages. The western ruin supplies C12. Export edits with `blender -b Art/Village.blend --python-exit-code 1 -P Art/export.py`. The Village scene exports into `Content/Voxels/Village`. The restored interior and stairs export separately with `blender -b --factory-startup --python-exit-code 1 -P Art/create.py -- --restored`. Running `blender -b --factory-startup --python-exit-code 1 -P Art/village.py -- --preview` regenerates the source scene, meshes and preview, replacing manual edits.

[Highlands](Art/highlands.py) lays out the landscape in metres east and north of the well. It generates the walkable terrain and bridge, river, survey stakes, crops and trees. The Blender exporter writes plot centres and half extents to `plots.txt` and vertex instance positions to `groves.txt` in Unreal coordinates (centimetres, north then east). The game uses those positions to share meshes for repeated vegetation. The terrain and bridge deck supply their own collision surfaces.

The river uses [a custom Unreal material](Tools/river.usf) for animated currents, depth coloring, foam and screen-space reflections. [The material script](Tools/river.py) embeds the shader in `Content/Art/M_River.uasset`. Running `Tools/mac.sh play` regenerates it when the script or shader changes. Blender uses static glints for the preview. The game reads the separate water surface and rocks from `River.vxm` and `Banks.vxm`, and uses the animated boot positions to trigger wakes.

### Elf

Choose **Appearance → Elf** and switch **Body** between **Male** and **Female**. Both high elves keep their pointed ears, pale blond hair and blue eyes when you change gear. **Reset Elf gear** equips the sapphire and ivory tunic, cuffs and boots, clears the head and cloak slots and keeps your weapon. Entering the hall saves the body and current gear.

Run `Tools/mac.sh play -Elf` to open the creator on Elf with your current save.

[Male creator](Art/Elf/MaleCreator.png) · [Female creator](Art/Elf/FemaleCreator.png) · [Male rig](Art/Elf/ElfMale.blend) · [Female rig](Art/Elf/ElfFemale.blend)

The approved Ash and Ember adaptations and Meshy T2.5 GLBs are in `Art/Elf/Source`. The fitted rigs use N1 base color textures, the same 17 joints as Ash and Cyradil’s gameplay animations. The male fitting script removes two stray connections in the source GLB. The female fitting script extends the neck under alternate tunics.

### Human

Choose **Appearance → Human** and set **Body** to **Male** or **Female**. Switching bodies keeps the equipped items. The **Equipment** tab offers the full catalog, subject to weapon class restrictions. **Reset Human gear** equips the starter tunic, cuffs and boots, clears the head and cloak slots and keeps your weapon. Entering the hall saves the body and gear.

Run `Tools/mac.sh play -Human` to open the character tab on Human with your current save.

[Male creator](Art/Human/MaleCreator.png) · [Female creator](Art/Human/FemaleCreator.png) · [Male rig](Art/Human/HumanMale.blend) · [Female rig](Art/Human/HumanFemale.blend)

The two T-pose references in `Art/Human/Source` are human adaptations of the Ash and Ember images. Meshy generated the GLBs using T2.5 geometry and N1 base color textures. The models share Ash's 17-bone rig and Cyradil's movement and combat animations. Hair and ears stay on the body mesh when gear changes.

### Updating Human and Elf

Set `heir` to `Elf` or `Human` in the project root. Skip the two Blender rebuild commands to preserve manual changes to the rigs.

```sh
heir=Elf
blender -b -Y --factory-startup --python-exit-code 1 -P Art/$heir/create.py -- Art/$heir/Source/Male.glb
blender -b -Y --factory-startup --python-exit-code 1 -P Art/$heir/create.py -- Art/$heir/Source/Female.glb --female
```

Export both rigs, import the assets into Unreal and run the outfit tests with a separate save slot.

```sh
Tools/mac.sh build
for body in Male Female; do
    blender -b -Y "Art/$heir/$heir$body.blend" --python-exit-code 1 -P Art/Heir/export_meshy.py
done
editor="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$editor" "$PWD/Cyradil.uproject" -run=pythonscript -script="$PWD/Art/$heir/import_$(printf '%s' "$heir" | tr '[:upper:]' '[:lower:]').py" -AllowCommandletRendering -unattended -nop4 -nosplash
Tools/mac.sh play -CyradilSmoke -OutfitCheck "-$heir" -unattended
Tools/mac.sh play -CyradilSmoke -OutfitCheck "-$heir" -Female -unattended
```

### Ash and Ember

Choose **Appearance → Ash** or **Ember** with any class. Use the **Costume** arrows to switch looks without changing gear, stats or class. **Enter hall** saves each character’s choice separately. Use **Equipment** to browse the full catalog, including items you haven't looted. Class restrictions apply to weapons. Entering the hall saves the gear you're wearing. During play, change gear from your inventory.

**Reset Ash gear** and **Reset Ember gear** restore the original armor stats and remove headgear while keeping the weapon. The original armor uses the stats and weight of Hunting leathers, Bracers, Trail boots and Crimson cape. Changing armor leaves the character’s costume visible.

Run `Tools/mac.sh play -AshEquipment` or `Tools/mac.sh play -EmberEquipment` to open the corresponding Equipment tab.

#### Ash

[Original creator view](Art/Ash/Creator.png) · [Bow attack](Art/Ash/Attack.png) · [Portrait](Art/Ash/Ash.png) · [Face](Art/Ash/Face.png) · [Turnaround](Art/Ash/Turnaround.png) · [T-pose](Art/Ash/TPose.png) · [Blender model](Art/Ash/Ash.blend)

**Basic Adventurer** is the default for new and existing Ash saves without a costume selection. It has a single curved tail. Select **Original** for Ash’s previous outfit.

| Costume | Source | Triangles |
| --- | --- | ---: |
| [Basic Adventurer](Art/Ash/AshBasicCreator.png) | Costume 1 | 536,513 |
| [Apprentice Adventurer](Art/Ash/AshApprenticeCreator.png) | Costume 2 | 539,999 |
| [Original](Art/Ash/Creator.png) | Voxel Elf | 438,430 |
| [Divine Angel](Art/Ash/AshDivineCreator.png) | Costume 4 | 540,000 |
| [Arcane Sovereign](Art/Ash/AshArcaneCreator.png) | Costume 5 | 540,779 |

Ash’s original outfit uses the supplied high-detail Meshy T-pose. The generated FBX has 1,688,466 triangles and no texture coordinates. The fitting script transfers the UVs and 4K base color from the matching textured remesh. The finished Blender model has 438,430 triangles and keeps both original arms and hands. The creator and gameplay use the same 17-bone rig and Cyradil’s movement, combat and weapon targets. The collar belongs to the coat. Equipping items leaves Ash’s original clothing, hair, horns and tail intact.

#### Ember

[Creator](Art/Ember/Creator.png) · [Equipment](Art/Ember/Equipment.png) · [Bow attack](Art/Ember/Attack.png) · [Portrait](Art/Ember/Ember.png) · [Face](Art/Ember/Face.png) · [Turnaround](Art/Ember/Turnaround.png) · [Blender model](Art/Ember/Ember.blend)

**Angel Elf** remains the default. Existing Ember costume selections are preserved.

| Costume | Source | Triangles |
| --- | --- | ---: |
| [Angel Elf](Art/Ember/Creator.png) | Voxel Angel Elf | 586,066 |
| [Wayfarer](Art/Ember/EmberWayfarerCreator.png) | Costume 1 | 539,999 |
| [Celestial](Art/Ember/EmberCelestialCreator.png) | Costume 5 | 539,999 |
| [Swimwear](Art/Ember/EmberSwimwearCreator.png) | Bikini Short Hair | 540,000 |
| [Adventurer](Art/Ember/EmberAdventurerCreator.png) | Adventurer T-pose | 539,999 |

All five models share a 17-bone rig and use their original 4K base colors. Angel Elf has rebuilt shoulders and one pair of ears. The Celestial bell sleeves follow the arms and the central embroidery moves with both legs.

#### Updating the character assets

Edit the rigged Blender model in `Art/Ash` or `Art/Ember`. Set `heir` to `Ash` or `Ember` and run the following from the project root on Mac.

```sh
heir=Ash
blender -b -Y "Art/$heir/$heir.blend" --python-exit-code 1 -P Art/Heir/export_meshy.py
editor="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
script="import_$(printf '%s' "$heir" | tr '[:upper:]' '[:lower:]').py"
"$editor" "$PWD/Cyradil.uproject" -run=pythonscript -script="$PWD/Art/$heir/$script" -AllowCommandletRendering -unattended -nop4 -nosplash
Tools/mac.sh play -CyradilSmoke "-$heir" -unattended
```

Rebuilding a rig replaces edits in the corresponding Blender file. For Ash, set `ASH_HIGH` to `Meshy_AI_Male_Voxel_Elf_T_Pose_20261219_generate.fbx` and `ASH_TEXTURED` to the FBX extracted from `Meshy_AI_Male_Voxel_Elf_T_Pose_Remeshed_20261219_texture_remesh_tri_fbx.zip`. For Ember, extract `Meshy_AI_Voxel_Angel_Elf_T_Pose_20261220_image-to-3d-texture_fbx.zip` and set `EMBER_FBX` to the extracted FBX. Keep the matching base color PNG beside it. Run the relevant command before exporting.

```sh
blender -b -Y --factory-startup --python-exit-code 1 -P Art/Ash/create.py -- "$ASH_HIGH" "$ASH_TEXTURED"
blender -b -Y --factory-startup --python-exit-code 1 -P Art/Ember/create.py -- "$EMBER_FBX"
```

For a gameplay pose in `.artifacts/meshy`, append `--neutral` to either command.

The Ember build reduces the source mesh to keep `SK_Ember.uasset` below GitHub’s 100 MiB file limit. Append `--full` to the Ember command to save the fitted full-resolution model in `.artifacts/meshy/full/Ember.blend`. This local master stays outside Git.

To refit an additional costume, set `source` to its original textured Meshy Blender file and run the first command with the matching model name. To reimport all eight additional costumes, run the loop and the Unreal command with `editor` set as above.

```sh
blender -b -Y --factory-startup --python-exit-code 1 -P Art/Heir/costumes.py -- EmberWayfarer "$source"
for model in Art/Ash/Ash{Basic,Apprentice,Divine,Arcane} Art/Ember/Ember{Wayfarer,Celestial,Swimwear,Adventurer}; do
    blender -b -Y "$model.blend" --python-exit-code 1 -P Art/Heir/export_meshy.py
done
"$editor" "$PWD/Cyradil.uproject" -run=pythonscript -script="$PWD/Art/Heir/import_costumes.py" -AllowCommandletRendering -unattended -nop4 -nosplash
Tools/mac.sh play -CyradilSmoke -CostumeCheck -RenderOffscreen -unattended -benchmark -fps=30
Tools/mac.sh play -CyradilSmoke -Ember -ZoomCheck -RenderOffscreen -unattended -benchmark -fps=30
```

### Character motion

The heir and villagers move with clips from Quaternius' [Universal Animation Library](https://quaternius.com/animviewer.html) 1 and 2 (CC0), stored in [Art/Heir/Library](Art/Heir/Library). Walk, jog and sprint blend by speed and share one phase so the boots stay planted. Villagers draw water, water the beds, sow, harvest, hammer and kneel at the forge.

[motion.py](Art/Heir/motion.py) retargets the library skeleton onto the voxel parts and writes `Content/Voxels/Heir/motion.bin`. The `CLIPS` and `ATTACKS` tables at the top choose the source clips and attack contact times. Rebuild and preview with:

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Heir/motion.py
blender -b --factory-startup --python-exit-code 1 -P Art/Heir/preview.py -- /tmp/heir Walk Sword0
```

The preview writes one eight-frame sheet per clip. Leave out clip names to render all of them. The libraries have no wolf or bow motion, so wolves and bow draws keep their own animation.

See [Legendary swords](Art/Legendary/README.md) for the sword models and their converter.

The original mannequin in [Cyradil.blend](Art/Cyradil.blend) is an authoring aid. Its head, hairstyles and old equipment are excluded from game exports.

The loot bag mesh comes from [bag.py](Art/bag.py). Run `python3 Art/bag.py` to rewrite `Content/Voxels/Bag.vxm`. It needs no Blender.

Save edits and export with `blender -b Art/Cyradil.blend --python-exit-code 1 -P Art/export.py`. Use flat faces with a uniform Pigment color per face. Apply mesh changes in Edit Mode. The game sets part transforms from their pivots. Barrier empties supply axis-aligned collision boxes. The exporter swaps X and Y and stores each triangle as three float32 positions followed by four linear color bytes. Units are centimeters.

Running `blender -b --factory-startup --python-exit-code 1 -P Art/create.py -- --preview` **replaces the Blender file** from the original generation scripts, exports the geometry, and renders the [room](Art/Hall.png) and [character](Art/Hero.png).

To render the three-view sheet from the saved model, run `blender -b Art/Cyradil.blend --python-exit-code 1 -P Art/turnaround.py`.

### Gear

The creator and inventory use the wearable meshes for item icons. Equipping an item in the head, cloak, torso, hands or feet slot updates the loadout while the selected character mesh stays intact.

The five wearable slots each contain 35 designs. Head and cloak also have an empty option. [tailor.py](Art/gear/tailor.py) fits each pattern in local joint coordinates before export. The 388 components include two tunic cuts, independent panels, moving cape trains and separate foot and shin pieces. To rebuild just the wearables and verify them, run

```sh
blender -b -Y --factory-startup --python-exit-code 1 -P Art/gear/rebuild.py
python3 Tests/art.py
Tools/mac.sh play -CyradilSmoke -GearGallery -NoTextureStreaming -unattended
```

The development gallery writes 60 creator screenshots to `Saved/Screenshots/MacEditor` using the smoke save. Run with `-CyradilSmoke -OutfitCheck` to verify the original clothing across all six bodies, weapon attachments and save migration. Use `-Equipment` on its own to open your current character in Equipment.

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
Tools/mac.sh play -CyradilSmoke -CyradilSpells -unattended
Tools/mac.sh play -CyradilSmoke -CyradilSpells -CyradilSpellGallery -unattended -benchmark -fps=30
Tools/mac.sh play -CyradilSmoke -CyradilSpells -CyradilPackFx -unattended -benchmark -fps=30
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/spells.cpp -o /tmp/cyradil-spells
/tmp/cyradil-spells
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
Tools/mac.sh play -CyradilGuildkeeper -CyradilSmoke -unattended
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/resources.cpp -o /tmp/cyradil-resources
/tmp/cyradil-resources
python3 Tests/village.py
clang++ -std=c++20 Tests/briarwell.cpp -o /tmp/briarwell && /tmp/briarwell
Tools/mac.sh play -CyradilSmoke -BriarwellCheck -unattended
python3 Tests/vellmoor.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/trade.cpp -o /tmp/cyradil-trade
/tmp/cyradil-trade
Tools/mac.sh play -Vellmoor -CyradilSmoke -unattended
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
