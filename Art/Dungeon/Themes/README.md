# Seeded dungeons

[90-piece kit](Kit.png) · [Blender library](Themes.blend) · [Original vault](../README.md)

From the repository root, choose a theme and an integer seed. The seed defaults to 47. Launching with just `-Dungeon` still loads the Watchers’ Vault.

```sh
Tools/mac.sh play -Dungeon -DungeonTheme=Forest -DungeonSeed=47
```

| Theme and gameplay capture | Route | Landmarks |
| --- | --- | --- |
| [Desert](Desert.png) | Follow the ring in either direction and check the outer shrines. | Sandstone sun gates, turquoise obelisks, palms and cacti |
| [Forest](Forest.png) | Follow branching paths and double back from clearings. | Vine arches, old trees, toadstools and firefly-green beacons |
| [Mountain](Mountain.png) | Climb the switchbacks and check the spur at the first landing. | Snow-covered firs, cairns, ice and red lanterns |
| [Mine](Mine.png) | Cross between two long galleries and explore the sidings. | Braced timbers, ore, carts, hoists and amber lamps |
| [Tomb](Tomb.png) | Descend the central stairways and search the side crypts. | Effigies, sarcophagi, skull niches and blue-green fire |

Open all the chests to clear the map. Gold squares mark rooms with closed chests. The white square tracks the heir. Use WASD or arrows to move, Shift to run and the wheel to zoom. Press E at the entrance lever to disarm or rearm the spikes. E at a chest opens or closes it. The count tracks currently open chests.

Walk around the centre of rooms with open shafts. Falling or pressing R returns you to the start and keeps the current chests and lever state. Press N to rebuild the same theme with the next seed and start over. These standalone previews use a temporary heir and leave character saves untouched.

## Assembly

[DungeonPlan.h](../../../Source/Cyradil/DungeonPlan.h) builds the room graph. A four-bit mask records north, east, south and west openings in that order. [Dungeon.cpp](../../../Source/Cyradil/Dungeon.cpp) places the geometry, collision boxes, mechanisms and lights. Each connection is built once, from its southern or western end.

[themes.py](themes.py) shares the vault’s voxel exporter. Each theme has 18 meshes in [Content/Voxels/Dungeon/Themes](../../../Content/Voxels/Dungeon/Themes). Use the theme prefix followed by the role, for example `ForestArch`. Blender uses metres. Generator coordinates are centimetres with +Y north and +X east, which the exporter swaps for Unreal.

- Rooms are 900 cm square on 1,500 cm centres. Floor origins sit on the walking surface. Use six 150 cm tiles per side. Omit the middle four for a 300 cm shaft and centre `PitRim` on it.
- Centre three 300 cm wall sections on each edge. Replace the middle section with `Arch` at an opening. Rotate clockwise in quarter turns from the north edge. The decorated face points into the room.
- A 600 cm connection takes two level spans or one stair flight and a level span. `Stairs` rises north by 120 cm over ten 30 cm treads. Its pivot is at the horizontal centre at the lower floor height.
- Place `Beacon` and `Glow` at the same pivot. The generator supplies the matching point light. Chests, lids, spikes, switches and mine carts reuse the original vault meshes.

## Rebuild and test

The first command replaces the staged theme meshes. The Blender command regenerates the library and kit render, so save manual edits separately.

```sh
python3 Art/Dungeon/Themes/themes.py
blender -b --factory-startup --python-exit-code 1 -P Art/Dungeon/Themes/library.py -- Kit
python3 Tests/dungeon_themes.py
python3 Tests/dungeon.py
clang++ -std=c++17 -ISource/Cyradil Tests/dungeon.cpp -o /tmp/cyradil-dungeons && /tmp/cyradil-dungeons
for theme in Desert Forest Mountain Mine Tomb; do
    Tools/mac.sh play -Dungeon -DungeonTheme="$theme" -DungeonSeed=47 -CyradilSmoke -unattended
done
```

The graph test checks 1,000 seeds per theme. The Unreal smoke run disarms the spikes, walks to the first chest, opens it, places the heir above a pit, checks the return to the entrance and advances the seed. Look for `CYRADIL DUNGEON PASS` with the theme name in the game log.
