# Deepbell Mine

[Cutaway](Deepbell.png) · [Loading bay](LoadingBay.png) · [36 models](Kit.png) · [Blender source](Mines.blend) · [Unreal gameplay](Gameplay.png)

```sh
Tools/mac.sh play -Mine -MineSeed=47
```

Mine every deposit to clear the level. This standalone preview uses a temporary heir. Collected ore stays in the current run and never changes the character save.

| Control | Action |
| --- | --- |
| WASD or arrows | Walk, or choose an open track while stopped in the cart |
| Left Shift / wheel | Run / zoom |
| E | Mine the nearest vein, board the cart or step out at a stop |
| R | Return the heir and cart to the starting platform, keeping collected ore |
| N | Generate the next seed and reset the ore count |

The first **E** mines coal. Wait for the board prompt, press **E** again, then **W** to ride north. The cart follows bends and stops at junctions and buffers. Tap a direction shown at the bottom of the screen to depart. The map shows you in white, the parked cart in blue and remaining ore in amber.

## Assembly

The reference was Kyrise’s Voxel Mines Environment Pack. All the geometry is built from boxes in [mines.py](mines.py). The original archive is unnecessary for rebuilding. The Blender cutaway is a hand-arranged example. Unreal generates a different, single-level layout from the seed using [MinePlan.h](../../Source/Cyradil/MinePlan.h). [Mine.cpp](../../Source/Cyradil/Mine.cpp) places meshes, lights, collision boxes and interactive objects.

Each floor is 600 cm square with its origin at the walking surface. One rail mesh shares that origin. The track gauge is 96 cm between rail centres. Wheels sit 15 cm above the floor. North is Blender +Y and Unreal +X. Rotate clockwise in 90° increments as seen from above.

| Mesh | Open sides at zero rotation |
| --- | --- |
| RailStop | North |
| RailStraight | North and south |
| RailBend | North and east |
| RailSwitch | North, east and south |
| RailCross | All four |

Place walls 260 cm from the tile centre on closed sides. Rotate their north-facing placement to match the side. Each 440 cm span leaves 80 cm at either end for corner piers. Mount a vein 220 cm out against a wall. A gantry spans an open edge. Place a lantern and its flame at the same pivot. The pickaxe pivots at the hand.

## Rebuild and verify

The **Asset library** collection contains one editable master per model. The cutaway shares those meshes. Save manual Blender changes separately. The scripts regenerate both the game files and Blender scene from Python, replacing prior output.

```sh
python3 Art/Mines/mines.py
blender -b --factory-startup --python-exit-code 1 -P Art/Mines/render.py -- Deepbell Kit LoadingBay
python3 Tests/mines.py
clang++ -std=c++17 -ISource/Cyradil Tests/mines.cpp -o /tmp/cyradil-mines && /tmp/cyradil-mines
Tools/mac.sh play -Mine -CyradilSmoke -unattended
```

The Python test compares the game meshes byte for byte and checks the rail ends. The C++ test checks connectivity and cart paths across 1,000 seeds. The Unreal smoke run mines, boards, rides twice, dismounts and generates a new layout. Look for `CYRADIL MINE PASS` in the game log.
