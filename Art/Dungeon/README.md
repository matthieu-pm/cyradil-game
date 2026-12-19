# The Watchers’ Vault

Run `Tools/mac.sh play -Dungeon` from the project root. This standalone Unreal preview opens on the stone bridge with a fresh Cyradil heir. It does not read or write a character save.

Move with WASD or the arrow keys to leave the opening shot. Hold Shift to run, scroll to zoom, and press R to return to the bridge. E toggles the nearest chest, door, gate or spike lever. The spikes knock the hero back. Treasure and loose items are decorative.

[Unreal gameplay](Gameplay.png) · [Bridge](Causeway.png) · [Level overview](Overview.png) · [Treasury](Treasury.png) · [Prison](Prison.png) · [Garden](Garden.png) · [Quarters](Quarters.png) · [Armory](Armory.png)

- Head north to the red carpet. Walk around the raised chest to reach the rear stairs and double doors.
- Take the west rope bridge to the mine and cells. The lever beside the spikes controls all three plates. The southern crossing leads to the garden.
- Take the east rope bridge to the quarters. Go south between the wardrobes to reach the armory.

## Seeded alternatives

[Desert, Forest, Mountain, Mine and Tomb](Themes/README.md) use the same voxel scale and interactions. Run `Tools/mac.sh play -Dungeon -DungeonTheme=Desert -DungeonSeed=47` to explore a generated layout.

## Rebuild

The models are reconstructions from the supplied views. The count includes variants and individual components such as lids. The generator does not require the Unity package.

[kit.py](kit.py) defines reusable meshes in centimetres. [level.py](level.py) places them with east, north, elevation, yaw, uniform scale and an optional interaction. The export swaps east and north for Unreal and reverses yaw. Move collision boxes and point lights with their props when editing the layout.

Run these from the project root. The first command rewrites the staged meshes and manifests in [Content/Voxels/Dungeon](../../Content/Voxels/Dungeon). The last command replaces [Dungeon.blend](Dungeon.blend) and the named renders. Save manual Blender edits separately.

```sh
python3 Art/Dungeon/level.py
python3 Tests/dungeon.py
Tools/mac.sh play -Dungeon -CyradilSmoke -unattended
blender -b --factory-startup --python-exit-code 1 -P Art/Dungeon/render.py -- Causeway Overview Treasury Quarters Prison Garden Armory
```

The Python test compares a temporary export against the checked-in files and samples the box heights on the main routes. The Unreal smoke test walks the heir to the altar, opens the chest, then moves the heir directly to the lever and a prison gate to test them. Look for `CYRADIL DUNGEON PASS` in the game log.

The Blender scene uses linked mesh data and Cycles lighting. The player, HUD and working mechanisms are in [Dungeon.cpp](../../Source/Cyradil/Dungeon.cpp).
