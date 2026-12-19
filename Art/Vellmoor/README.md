# Cyradil · Vellmoor

[Dusk](Dusk.png) · [Market](Market.png) · [Harbor](Harbor.png) · [Blender scene](Vellmoor.blend) · [Game meshes](../../Content/Voxels/Vellmoor)

Vellmoor is a walled harbour city at dusk. An oval wall with round towers and dark spires surrounds more than 80 timber houses with red roofs and lit windows. The market plaza sits at the centre, under the clock spire. The white Cathedral of Saint Vell stands on a raised terrace to the north-east, reached by a stair. One river splits around a wooded fishing island in the north-west, hugs the walls and opens into a bay in the south-east. The west crossing has two spans with a junction on the island road. Three timber piers run east from the narrow quay beside the warehouse and crane. A cutter passes the moored ships and gulls circle overhead in the game. A wooded hill rises to the north-east corner, with a switchback path, three cottages and a woodcutters' clearing.

## Layout

[plan.py](plan.py) holds the ground plan in centimetres: the wall ellipse, gates, streets, plaza, terrace, stairs, river, island, bridges, piers and hill path. The 200 m map is framed so the city fills it the way it does in the reference picture. Blender X runs east and Y north. The game reads north, east and up.

- [terrain.py](terrain.py) builds 100 ground chunks, the water sheet, the forest floor and loose dressing.
- [buildings.py](buildings.py) builds the houses, landmarks and fortifications.
- [props.py](props.py) builds the stalls, lamps, bridges, piers, trees and carried tools.
- [rooms.py](rooms.py) builds the seven interiors: the guild hall, tavern, cathedral and four shops. Each room exits through the middle of its north wall. The south wall stays low for the camera.
- [town.py](town.py) places everything and writes the collision boxes, lights, named spots and townsfolk routes.
- [kit.py](kit.py) shares the geometry helpers.

Townsfolk walk straight lines between route spots and then walk back. Each leg must stay clear of every collision box, and each spot must leave room for a standing figure. [Tests/vellmoor.py](../../Tests/vellmoor.py) checks this for every route, so run it after you move a building, prop or spot.

## Rebuilding

Run these from the repository root. The generator replaces Vellmoor.blend and clears and rewrites the meshes in Content/Voxels/Vellmoor, so make edits in the Python sources, not in the Blender file.

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Vellmoor/create.py
python3 Tests/vellmoor.py
```

Add `-- --preview` to also render Dusk.png, Market.png and Harbor.png. The scene reads the shared ships from [Harbor](../../Content/Voxels/Harbor) and shows the moving cutter at `sail6`. Blender renders reflections in Cycles. The game uses the dusk parameter of [the river shader](../../Tools/river.usf) for animated ripples and screen-space reflections.

The export writes these files to Content/Voxels/Vellmoor:

| File | Rows |
| --- | --- |
| `*.vxm` | VXM2 meshes in centimetres, on Cyradil's north, east and up axes |
| `map.txt` | `name north east z yaw flags`. Flags: `o` occluder, `w` walkable, `g` glowing windows, `-` none |
| `groves.txt` | `name north east z yaw scale` for each tree |
| `lights.txt` | `north east z radius colour strength` |
| `collision.txt` | `north east zcentre halfnorth halfeast halfheight` |
| `places.txt` | `spot name north east z yaw` and `route name spot spot …` |

The game code is in [Vellmoor.cpp](../../Source/Cyradil/Vellmoor.cpp). The townsfolk list, the shopkeepers and the guild's contract board are defined there. The shop rules are in [Trade.h](../../Source/Cyradil/Trade.h).
