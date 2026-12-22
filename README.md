# Cyradil

An angled top-down fantasy RPG about inheriting a guild hall from a grandfather you never met.

The first scene lets you create an heir and practice attacks inside the abandoned guild hall. Choose Human, Elf, Ash or Ember. Human and Elf have a Male/Female body selector. Humans and dwarves become Human, elves and dark elves become Elf, and demonic characters become Ash or Ember according to body. Every class can wear any headgear, cloak, torso piece, gloves and boots in the catalog. Equipment changes attack damage, recovery and movement speed. Characters keep their original clothing in the creator and during play. Equipped weapons and work tools remain visible.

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

At the board, press **E** and click a poster to read the mission and its reward. Choose **Accept mission** to track it, and come back to the board to claim. See [Missions](#missions).

Select an adventurer under **Members** to meet them near the training dummy. Talk to an adventurer in the hall or on village patrol with **E**, then choose **Follow me** with **E**. **Esc** cancels. Up to four adventurers travel with you and fight the enemies you engage with their class's techniques. They have their own health, so watch the bar over their heads. Priests heal. Talk again to send someone back to patrol. Assigning a workplace also takes them out of your party. The eight [named adventurers](#adventurers) join the same way once you have helped them.

The first renovation clears the rubble and repairs the hall furniture. At rank 3, take the stairs on the right with **E** to reach the sleeping quarters. Rank 6 adds a study and rank 9 opens the guildmaster’s suite. Use **E** beside a bed to restore health or at the door to go down one floor. The south wing remains accessible separately.

### Missions

The board starts with two posters and gains one for every six people living in Briarwell, up to twelve. Families returning to cottages and guild members both count. You can hold five missions. A finished or dropped poster is replaced after about two minutes, and papers nobody takes change each game day. Rewards grow with the mission level and the rank of the hall.

| Poster | What it asks |
| --- | --- |
| Bounty | Thin out one family of beasts |
| Wanted | Bring down a named elite |
| Gathering | Bring blue clay, moor herbs, tallow wax, honeycomb or brambleberries |
| Delivery | Carry a parcel to Fen, Hazel, Barnaby or Corporal Dace |
| Supply | Hand over grain, ore or wood from the storehouse |
| Missing | Find a lost villager and walk them home |
| Delve | Light the furnaces, clear the rooms or beat the Keeper in The Buried Oven |

Accepted missions are listed at the top right with their distance. The numbered markers point the way.

### Guild members

Press **G** anywhere in the vale to open the guild. Every member has a class, a role, a level from 1 to 100, two traits, gear and a mood.

| Tab | What it does |
| --- | --- |
| Members | Sort the roster, give gear from your pack, change a role or job, treat a wound, invite someone along or let them go |
| Missions | Send one to five people on a contract. It shows the odds, what moves them, and the risk of wounds and death |
| Raid | Choose a target, their level, up to 15 fighters in four squads, and supplies |
| Reports | What each party and raid came home with |
| Memorial | Everyone the guild has lost |

Scaling ladders, fire pots and ram heads are siege supplies. Carry them and turn on **Siege supplies** under **Raid** before marching on a fort or guild post. Each kind makes the defenders 12% weaker, and one of each is used up.

Monsters turn on whoever is near and hurts them most. A tank's blows count four times over, so tanks keep them off the others.

Contracts take 2 to 12 minutes and several parties can be out at once. They keep going while the game is closed. A death risk only appears on perilous work, and always before you send anyone. Wounded members rest until they heal, and a tonic halves what is left.

You lead raids yourself. **Tab** picks a squad or everyone, then **F1** attacks, **F2** holds, **F3** follows and **F4** falls back. A member at zero health is down for 40 seconds. Help them up with **E** or leave it to a healer. After that they are gone for good. If you lose, anyone still on the ground may be lost too. A raid is not saved halfway: loading puts everyone back at home.

The dead get a stone in the graveyard on the east bank, south of the village lane. Press **E** to read a name. A numbered member's bed goes to the next recruit, and the eight named adventurers do not come back.

### Combat

Press **Space** or click to attack. In range, you automatically face the nearest available target. Otherwise you attack straight ahead. The dummy in the hall grants no XP.

Most beasts attack when they see you. Thornboars wait until you hit them. Step out of reach during the wind-up to dodge a blow. Leave their ground or break line of sight and they go home at full health. At zero HP, you collapse for two seconds, then wake in the hall with full health and keep your XP.

## Loot and inventory

Every defeated beast leaves a glowing loot bag. The glow takes the color of the rarest gear inside. Walk up and press **E** to open it. The gold goes straight to your purse. Click **Take** on single items, or press **E** again to take everything. Bags vanish after 2 minutes.

| Enemy | Always | Gear | Potion | Legendary sword |
| --- | --- | --- | --- | --- |
| Common | 1–4 gold + level, and what its kind leaves behind | 8% | 10% | — |
| Elite | 8–16 gold + 2 × level, and a trophy | 50% | 35% | 3% |
| The Oven Keeper | 8–16 gold + 2 × level, and its brand | 100% | 35% | 25% |

Wolves leave pelts, goblins teeth, boars tusks, briarlings briarwood, crabs shells, claykin fired clay, wicks tallow wax and cinderlings cinder hearts. Legendary swords are always Epic.

Each Luck point raises gold and every drop chance by 5% of its base value. Chances stop at 100%. Luck also makes Uncommon, Rare and Epic gear more likely. Elites roll better rarities.

Gear drops are random pieces from any slot, including weapons for other classes. A piece's tier is the lowest rarity it drops at, so an Epic-tier cloak only ever drops as Epic, while a Common-tier one can drop at any rarity. Rarity adds random stat affixes that count while the item is worn. They stack with spent points and can exceed the 100-point cap.

| Rarity | Color | Affixes | Points per affix |
| --- | --- | --- | --- |
| Common | Parchment | 0 | — |
| Uncommon | Green | 1 | 1–3 |
| Rare | Blue | 2 | 2–4 |
| Epic | Purple | 3 | 3–6 |

Press **I** to open the inventory. The left column shows equipped items. Head and cloak can be removed. Filter the pack grid by gear, potions, materials or other goods. Select a piece to compare its damage, haste and speed with your equipped gear. Use **Equip**, **Drink** or **Drop** on the selected item. Dropping puts the item in a loot bag at your feet. Use **Undo drop** before you close the inventory or the bag vanishes. Worn items can't be dropped. Press **C** and open **Equipment** to browse the full armor catalog and every weapon your class can wield. Click an item name for the list, or use the arrows. The list includes individual copies of gear you own. Entering the hall keeps your final choices, including previously unowned pieces at their base tier. Browsing alone adds nothing to your pack.

You can carry 50 kg plus 1 kg per Strength point, counting worn gear. Above that limit you move 40% slower until you drop something. Plate weighs 18 kg, the longsword 5 kg, a wolf pelt 2 kg and an alpha pelt 3 kg. Gold weighs nothing. Sell materials to Marta at the planning table once the market square is restored, or spend them on gathering missions.

Minor health potions restore 30% of max HP and Greater ones restore 60%. Press **Q** to drink the smallest potion that heals you fully, or your largest if none does. Potions share a 5-second cooldown. You keep your inventory and gold when defeated.

Heirs from before the western vale start over. Their old save file, `GuildHeir`, stays on disk untouched.

## Briarwell

Briarwell sits on both banks of the river, with the guild hall on the island between them. Leave the hall by the double doors and follow the path to the well. The town hall and shrine are south of the square and the ruined mill stands by the west channel. Both bridges are down when you arrive. You can wade across at the fords upstream and downstream, but mending the west bridge opens the short way to the market, the forge and the wild country.

### Rebuild the village

Use **E** at the hall planning table. The charter chest grants 90 gold once, with 20 wood and 10 ore in store. Mend the west bridge first. Then choose one of the 23 numbered sites, pick **Guild house**, cycle the eight designs with the arrows and choose **Build**. The first house takes ten seconds. Recruit a member under **Members**, then build a workplace and assign a job. New members patrol until assigned. Press **Esc** to leave the table.

- Every guild parcel is 12 × 12 metres. Houses sleep two, four or six members at levels 1, 2 and 3. Eight fully upgraded houses fit all 48 members and leave room for every workplace and the library. You can swap finished buildings and rehouse occupants when removing a surplus house.
- Red squares are the eight ruined landmarks. Each stands again in the village once restored, and each one helps:

| Landmark | Gold | Reputation | Benefit |
| --- | --- | --- | --- |
| West bridge | 10 | 0 | Opens the road to the west |
| East bridge | 25 | 0 | Opens the east bank, 2 more gold per cycle |
| Water mill | 45 | 15 | 2 more grain per cycle, and farmers bring in double |
| River docks | 40 | 15 | 2 fish per cycle |
| Moon shrine | 35 | 20 | Pray for health and a day's blessing |
| Market square | 60 | 30 | Sales pay 2 more gold, and Marta buys your finds |
| Street lamps | 50 | 40 | Patrolling adventurers bring in 1 more gold |
| Watchtower | 70 | 60 | Elite beasts appear on your map |

- C1 through C12 are civilian cottages, including the western ruin. Families already live in C1 and C2. Repair another for 6 gold, 2 wood and 1 ore. Two residents return at each level, separate from guild capacity. Members and villagers follow the streets between home and daytime destinations. A game day lasts two minutes.
- The heir runs the guild hall. Recruitment, construction, repairs, upgrades and contracts earn reputation. The hall starts at level 0. Rank N requires 10 × N² reputation and a paid renovation. Each rank adds a gold piece per production cycle and three per contract. Look for the new wing entrance along the south wall after the first renovation. Ranks 3, 6 and 9 each raise the roof by a full storey. Both side wings open out at rank 5 and gain upper galleries at rank 7. Rank 10 crowns the entrance with the guild crest. The town hall, Vale cottage, forge and seed pantry also have upgrades.
- Every 30 seconds the village gathers basic supplies and pays patrol income. Each staffed workshop can make one unit per worker per level per cycle if supplies allow. The storehouse buys wood and ore and sells goods in batches of up to five.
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

Fifteen people keep their own routines around the village and the vale. Approach one and press **E** for a short conversation. Many of them hint at where to go next.

## Trades

Press **B** for the trades window. You and every guild member have thirteen trades, each from level 1 to 100.

| Gathering | Tool | | Making | Bench | Where in Briarwell |
| --- | --- | --- | --- | --- | --- |
| Mining | Pick | | Smithing | Forge and anvil | Oren's Forge from the start, Smithy |
| Woodcutting | Axe | | Tailoring | Tailor's table | Tailor |
| Herbalism | Sickle | | Alchemy | Alchemist's still | Apothecary |
| Fishing | Fishing rod | | Cooking | Kitchen hearth | Seed Pantry from the start, Bakery, Tavern |
| Hunting | Skinning knife | | Jewelling | Jeweler's bench | Jeweler |
| Farming | Sickle | | Enchanting | Rune table | Enchanter |
| | | | Carpentry | Carpenter's bench | Lumberyard, Builder's shop |

**Gathering.** Press **E** at a patch and stand still. A second press inside the notch on the ring brings one more. Spots that sparkle are rich and give half as much again. To fish, wait for the bite, press **E**, then press again each time the hand crosses the green. Tools come in iron, steel, cobalt and starmetal; the best one you carry is used. Beasts with hides, tusks or shells give more, and sometimes sinew, as Hunting rises. Rare finds such as rough gems, amber, pearls and moonseed grow with trade level and Luck.

**Making.** Press **E** in a workshop. The bench uses your pack and the village stores. **Make one** has a timing step: strike with **E**, **Space** or the mouse when the marker crosses the bright band. Each bench has its own rhythm. Good timing raises rarity, bonuses and yield, and cuts flawless gems. **Make many** skips the timing at plain quality. City benches use only your pack.

| Band | Trade level | Materials | Gear |
| --- | --- | --- | --- |
| 1 | 1 | Vale iron, boards, homespun, leather | Common |
| 2 | 10 | Bronze, steel, oak, linen | Uncommon |
| 3 | 25 | Silver, cedar, fine cotton, cured leather | Gems and the first rune |
| 4 | 40 | Cobalt steel, gold, silk, warded leather | Rare |
| 5 | 58 | Obsidian, ironwood, crystal | Epic |
| 6 | 78 | Star alloy, dreamweave | Starforged Epic |

Meals raise stats for 8 to 15 minutes, one at a time. Draughts fill stamina or mana, and brews of might, stoneskin, swiftness and fortune last one to five minutes. Select a gem or rune in the pack to set it in worn gear, one per piece. Arrows, saddles and harness have their own button there.

**Guild members** with a workplace work on their own every 30 seconds. Gatherers fill the stores. Makers fill the order book: choose a recipe at a bench in Briarwell and order any number, then set its priority or let it repeat. Each building level lets its workers handle two more bands. Collect finished work under **Stores** in the trades window. Named recruits can take a workplace under **Members**.

The rules are in [Trades.h](Source/Cyradil/Trades.h) with [recipes](Source/Cyradil/Recipes.inl) and [materials](Source/Cyradil/Goods/Materials.inl) as tables, checked by [a test](Tests/trades.cpp). [The item models](Art/trades.py) are written with `python3 Art/trades.py`. Run the game with `-CyradilSmoke -SmokeTrades` to check gathering, benches, orders and saves.
### The realms

Press **N** to open the realms: a map of who rules what, letters, your holdings and the guild halls of 24 cities. Eleven realms trade, ally, fight and take land from each other whether you watch or not. The world moves once the hall's charter is found, and a day lasts two minutes.

- Open a realm to see its rulers, its mood and every reason for it. Gifts, treaties, demands, spies and war each show how likely a yes is and why.
- Letters may want an answer before a deadline. Silence counts as a refusal. Unread letters show under your portrait, and an envoy waits at the desk in the great hall.
- Places you rule pay gold each day. Set their tax, garrison and governor, or they rise against you. Capitals can fall, and a fallen realm stands again if you give its seat back.
- A guild that hates you sends a warning, then raiders two or three days later. Pay them, call for aid or fight. They come in up to three waves, rob the stores and set buildings alight. Press **E** at a burning house to put it out. If they win, you lose gold, stock and building levels, and members who fell may die. The hall, the landmarks and the family cottages are spared.
- Raids only come once the hall has been renovated and the guild has two members.

The rules are in [Realms.h](Source/Cyradil/Realms.h), with the letters in [RealmsLetters.h](Source/Cyradil/RealmsLetters.h). [Tools/realms.py](Tools/realms.py) writes the borders and the map from the atlas.

## The western vale

The vale is the open country around the village, for levels 1 to 9. Press **M** and choose **The vale** to see it. Only interiors and The Buried Oven are separate rooms.

| Place | Levels | What is there |
| --- | --- | --- |
| Bramble Kiln | 2–3 | Fen's bottle kiln, briarlings and blue clay |
| Mirror Mere | 2–3 | A still lake, moor herbs and boars |
| Barnaby's Bees | 2–3 | Hives and honeycomb |
| Old Tower | 2–3 | A ruin on the hill |
| Quarry Yard | 3–5 | Claykin among the old diggings |
| Swallow Pit | 3–6 | Clay seams, nesting swallows and the pit golem |
| Crock Meadow | 3–7 | Kiln crabs in buried jars, and the Glazeback |
| Toll Camp | 2–6 | Goblin tents, a cage and Knuckle |
| Fallen Chapel | 4–6 | Wicks that never burn out |
| Tallow Copse | 4–8 | Wolves among pale candle trees |
| The Buried Oven | 5–9 | The dungeon |
| Lone Oak | 5–6 | A great tree and its boars |
| Standing Stones | 6–7 | An old riddle |
| White Muzzle's Den | 6–9 | The oldest wolf in the vale |
| Hazel's Hut | 5 | Hazel, and advice about furnaces |

Look for eleven caches hidden off the paths. Gather a clay seam, herb patch, hive, bush or shoal of fish with **E**. It grows back after a while.

### Beasts

| Beast | HP | Damage | XP | |
| --- | --- | --- | --- | --- |
| Wolf | 50 | 7 | 30 | |
| Thornboar | 64 | 6 | 32 | Leaves you alone until hit |
| Briarling | 36 | 5 | 24 | |
| Kiln crab | 58 | 7 | 34 | |
| Claykin | 52 | 7 | 32 | |
| Wick | 42 | 8 | 33 | |
| Cinderling | 44 | 8 | 34 | |
| Thorn, Bog, Shard and Kettle | 36–56 | 6–8 | 30–34 | |
| Alpha wolf | 120 | 13 | 150 | Elite, from level 4 |
| Knuckle | 120 | 13 | 150 | Elite, from level 4 |
| Glazeback | 210 | 16 | 260 | Elite, from level 5 |
| Pit golem | 250 | 18 | 280 | Elite, from level 5 |
| White Muzzle | 230 | 21 | 420 | Elite, from level 7 |
| The Oven Keeper | 720 | 25 | 1200 | Boss, level 9 |

These are the values at level 1, or at the first level listed. Each level above adds 20% up to level 12. Common beasts return after 1 minute and elites after 3.

### Creatures of the wide world

Outside the vale live about 80 more creatures, the soldiers of eleven realms and five world bosses, up to level 100. Their strength follows [one curve](Source/Cyradil/Creatures.h) that keeps pace with your points, gear and affixes: a common creature falls in one to five seconds and an elite takes about fifteen. [Habitats.h](Source/Cyradil/Habitats.h) says who lives where.

- Archers, gunners, casters and a few others shoot. Shots fly straight at where you stood, so step aside or put a wall between you.
- Big elites and world bosses announce their strongest blows. A mark spreads over the ground and the blow lands when it reaches the edge. Get out of the ring or lane first.
- World bosses expect a raid of sixteen and take three to four minutes. The Kite Mother is level 90. The Rime Auditor, the Cloud Ray, the Archivore and the Walking Kiln are level 100.
- When several people fight one creature, it goes for the nearest, or for whoever hurts it most.

Past level 12, loot gets rarer and its bonuses larger. At level 100 a single bonus can reach 30 points instead of 6.

### The Buried Oven

Go through the door in the hillside northwest of the village. Three cold furnaces are stamped with one, two and three bars. Light them in that order to open the gate to the Keeper. A mistake puts them all out. The Keeper calls cinderlings to its side as it weakens. The dungeon resets each time you enter.

### Adventurers

Eight adventurers are waiting around the vale. Talk to them, do what they ask, then talk again to bring them into the guild.

| Name | Class | Where | Asks for |
| --- | --- | --- | --- |
| Sera Holt | Warrior | Toll Camp | Defeat Knuckle |
| Juniper Vane | Archer | Tallow Copse | Defeat 3 wolves |
| Bastian Crook | Priest | Fallen Chapel | Defeat 3 wicks |
| Nyx Marrow | Assassin | Crock Meadow | Defeat the Glazeback |
| Orla Finch | Mage | Bramble Kiln | Bring 4 blue clay |
| Tobb Ironkettle | Warrior | Quarry Yard | Defeat 4 claykin |
| Ilse Mere | Mage | Mirror Mere | Bring 4 moor herbs |
| Wren Ashdown | Archer | Lone Oak | Defeat 3 thornboars |

## The wide world

Three roads lead out of the vale, north, east and south, into [the atlas](Atlas/README.md) built at full size: 139 more places on four continents, about 30 km across. It loads around you as you go, with no loading screens between regions.

| Kind of place | What to do there |
| --- | --- |
| 10 capitals and 17 towns, ports and villages | Talk, trade, craft at city benches, sleep at the inn, take work, and visit the realm's court and its guild |
| Forts and guild posts | Guards in peace, a garrison in war. Beat the garrison and the place is yours |
| Mines and dungeons | Their own rooms below ground, with chests, elites and a way deeper |
| Dens, wilds, ruins, shrines and quest camps | Beasts, gathering, notes and work |
| 5 world bosses | Bring a raid |
| Passes and secrets | Ways through, and things nobody marked |

Each realm builds in its own style, from the timber towns of the Vale to the canals and pagodas in the far east. The kits are in [Art/World](Art/World).

**Work.** Innkeepers, camp folk and city boards hand out bounties, deliveries, escorts, gathering, scouting and raids. Track one to see the way. It also shows on the map.

**Shops.** Eight kinds of shop sell different goods and restock every other day. Prices follow what the city's rulers think of you.

**Getting around**

| Way | How |
| --- | --- |
| Horse | Press **H** outdoors. Hold **Left Shift** to gallop, about three times as fast as running. Attacking or going inside dismounts you |
| Ship | Press **E** at a pier and choose a port |
| Tunnel | Seven old galleries link far places. Press **E** at the mouth |
| Map | Press **M**, choose a place you have visited, then **Travel here**. Not while something is hunting you. **Mark on the way** shows the direction to any place |

Time passes on every journey, so letters, orders and raids move on too. Leave the game anywhere and you wake up in the same spot.

**Raids abroad.** Choose a world boss, fort or guild post under **Raid** in the guild window. The band makes camp a short walk from it. Members told to attack march on the enemy from across the field, and step out of marked ground, though now and then one is too slow.

[Terra.h](Source/Cyradil/Terra.h) shapes the land and [Town.h](Source/Cyradil/Town.h) plans the towns. [Tools/World](Tools/World) turns the atlas into `Content/World`. `-CyradilWide` checks cities (`-WideStops=Tokai+Isken` picks some), `-CyradilTravel` rides, sails, shops and conquers, `-TravelRaid` adds a far raid, and `-CyradilDelve` goes down every mine and dungeon.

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
| M | Open the map, travel to places you know, or mark one. Press M or Escape to close. |
| H | Mount or dismount your horse outdoors |
| N | Open the realms |
| G | Open the guild |
| Tab, F1–F4 | In a raid: pick a squad, then attack, hold, follow or fall back |
| K | Open or close your class spellbook |
| 1–5 | Cast a spell, or assign the selected spell while the book is open |
| E | Inspect the mission board, open a loot bag, take everything from it, use a door, talk, advance dialogue or say goodbye |
| I | Open or close the inventory |
| Q | Drink a health potion |
| B | Open or close the trades window |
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

[Thorn and Bog](Art/Goblins/Melee.gif) are the standard melee goblins. Thorn carries a spiked branch and Bog carries a stone club. **Knuckle** is the **Elite** goblin and carries a heavy iron-banded club. Shard and Kettle fight beside them at the Toll Camp.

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

[Works](Art/works.py) models the eight landmarks in ruins and restored, and [Wilds](Art/wilds.py) builds the places outside the village with their dens, caches and gathering spots. Add `--wide` to the preview for [the whole region](Art/Region.png), or use `--chart` to redraw the in-game map.

The wide world's creatures share [one set of rigs](Art/Monsters/rigs.py): [beasts](Art/Monsters/beasts.py), [insects, birds and shore life](Art/Monsters/swarm.py), [spirits and giants](Art/Monsters/spirits.py), [world bosses](Art/Monsters/titans.py), [soldiers](Art/Monsters/soldiers.py), and [what they drop and throw](Art/Monsters/trophies.py). Add `-- --preview` to redraw a script's line-up sheet.

[Monsters](Art/Monsters/create.py), [villagers](Art/Folk/create.py) and [The Buried Oven](Art/Oven/create.py) each have a script that rebuilds the Blender scene and the game files. Sera, Juniper, Bastian, Nyx and Orla start from generated models in `Art/Recruits/Source`, which [create.py](Art/Recruits/create.py) fits to the heir's skeleton. Tobb, Ilse and Wren are built with the villagers.

[The horse](Art/Horse/create.py) comes in [three coats](Art/Horse/HorseCoats.png). `blender -b --factory-startup --python-exit-code 1 -P Art/Horse/create.py` rebuilds it, and [ride.py](Art/Horse/ride.py) run the same way rebuilds the hero's riding pose.

[Highlands](Art/highlands.py) lays out the landscape in metres east and north of the well. It generates the walkable terrain, river, roads, survey stakes, crops and trees. The Blender exporter writes plot centres and half extents to `plots.txt` and vertex instance positions to `groves.txt` in Unreal coordinates (centimetres, north then east). The game uses those positions to share meshes for repeated vegetation. The terrain and bridge decks supply their own collision surfaces. `roads.txt` holds the road network villagers walk and `spots.txt` places people, dens, chests and lamps.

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
Tools/mac.sh play -CyradilSmoke -CyradilVale -unattended
Tools/mac.sh play -CyradilSmoke -CyradilOven -unattended
Tools/mac.sh play -CyradilSmoke -CyradilLight -LightOnly=Vale+Nodes+Plants+Room2 -unattended
blender -b --factory-startup --python-exit-code 1 -P Art/World/nature.py
Tools/mac.sh play -CyradilSmoke -CyradilSpells -unattended
Tools/mac.sh play -CyradilSmoke -CyradilSpells -CyradilSpellGallery -unattended -benchmark -fps=30
Tools/mac.sh play -CyradilSmoke -CyradilSpells -CyradilPackFx -unattended -benchmark -fps=30
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/spells.cpp -o /tmp/cyradil-spells
/tmp/cyradil-spells
Tools/mac.sh package
python3 Tests/art.py
python3 Tests/goblins.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/creatures.cpp -o /tmp/cyradil-creatures
/tmp/cyradil-creatures
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/quests.cpp -o /tmp/cyradil-quests
/tmp/cyradil-quests
Tools/mac.sh play -CyradilCombat -CyradilSmoke -unattended
Tools/mac.sh play -CyradilSmoke -CyradilBeasts -unattended
Tools/mac.sh play -CyradilSmoke -CyradilBeasts -BeastsFights -unattended
Tools/mac.sh play -CyradilSmoke -CyradilBeasts -BeastsBosses -unattended
Tools/mac.sh play -GoblinShowcase -CyradilSmoke -unattended
Tools/mac.sh play -MedievalMap -CyradilSmoke -unattended
python3 Tests/medieval.py
Tools/mac.sh play -CyradilLoot -CyradilSmoke -unattended
Tools/mac.sh play -CyradilGuildkeeper -CyradilSmoke -unattended
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/resources.cpp -o /tmp/cyradil-resources
/tmp/cyradil-resources
python3 Tests/village.py
python3 Tests/kits.py
python3 Tests/sites.py
python3 Tests/folk.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/briarwell.cpp -o /tmp/briarwell && /tmp/briarwell
Tools/mac.sh play -CyradilSmoke -BriarwellCheck -unattended
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/members.cpp -o /tmp/cyradil-members && /tmp/cyradil-members
Tools/mac.sh play -CyradilSmoke -SmokeMembers -unattended
blender -b --factory-startup --python-exit-code 1 -P Art/graveyard.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/realms.cpp -o /tmp/realms && /tmp/realms
Tools/mac.sh play -CyradilSmoke -SmokeRealms -unattended
python3 Tests/vellmoor.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/trade.cpp -o /tmp/cyradil-trade
/tmp/cyradil-trade
Tools/mac.sh play -Vellmoor -CyradilSmoke -unattended
python3 Tests/wolves.py
python3 Art/Legendary/convert.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/training.cpp -o /tmp/cyradil-training
/tmp/cyradil-training
python3 Tests/heir_motion.py
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/loot.cpp -o /tmp/cyradil-loot
/tmp/cyradil-loot
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/trades.cpp -o /tmp/cyradil-trades
/tmp/cyradil-trades
Tools/mac.sh play -SmokeTrades -CyradilSmoke -unattended
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/town.cpp -o /tmp/cyradil-town && /tmp/cyradil-town Content
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/contracts.cpp -o /tmp/cyradil-contracts && /tmp/cyradil-contracts Content
xcrun clang++ -std=c++20 -I Source/Cyradil Tests/stores.cpp -o /tmp/cyradil-stores && /tmp/cyradil-stores
Tools/mac.sh play -CyradilSmoke -CyradilWide -unattended
Tools/mac.sh play -CyradilSmoke -CyradilTravel -TravelRaid -unattended
Tools/mac.sh play -CyradilSmoke -CyradilDelve -unattended
```

Add `-SmokeRun=name` to give a scripted run its own save, so two can run at once.

Packaging produces a local development build under Builds. Distribution signing and notarization are separate.
