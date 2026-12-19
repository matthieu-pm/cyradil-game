import sys
from functools import partial
from pathlib import Path
from random import seed

import bpy
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
art = here.parent
sys.path[:0] = list(map(str, [here, art / "Kingdom", art / "Medieval", art]))
from export import save

folder = art.parent / "Content/Voxels/Harbor"
folder.mkdir(exist_ok=True, parents=True)
temp = art.parent / ".artifacts"
temp.mkdir(exist_ok=True)


def library():
    import dressing as d
    import fleet as f
    import quay as q

    ship = lambda name: (name, partial(f.ship, name))
    pier = lambda name: (name, partial(q.pier, name))
    return {
        "Port and fleet": [
            ship("CorsairGalleon"),
            ship("GuildSloop"),
            ship("Rowboat"),
            ("RumTavern", q.tavern),
            ("HarborWarehouse", q.warehouse),
            ("Lighthouse", q.lighthouse),
        ],
        "Waterfront": [
            ("FortBattery", q.battery),
            ("GovernorManor", q.mansion),
            ("StiltHut", q.stilt),
            ("FishMarket", d.stall),
            ("Slipway", q.slipway),
            ("Lookout", q.lookout),
        ],
        "Docks and defense": [
            pier("PierStraight"),
            pier("LandingSteps"),
            ("DockCrane", q.crane),
            ("Bollards", d.bollards),
            ("TreasureChest", d.treasure),
            ("DeckCannon", q.cannon),
        ],
        "Quayside": [
            ("PowderKeg", d.powder),
            ("ShipAnchor", d.anchor),
            ("RumBarrels", d.rum),
            ("CargoCrates", d.cargo),
            ("DryingNet", d.net),
            ("LanternPost", d.pole),
        ],
        "Castaways": [
            ("BlackFlag", partial(d.pole, True)),
            ("TallPalm", d.palm),
            ("TwinPalms", d.palms),
            ("BeachShells", d.shells),
            ("Hibiscus", d.bushes),
            ship("Shipwreck"),
        ],
        "Shipyard": [
            ship("PearlCutter"),
            ship("SaltBarge"),
            ship("ReefSkiff"),
            ("ShipsWheel", f.helm),
            pier("RopePier"),
            pier("PierCorner"),
        ],
        "Trade": [
            ("FishTray", d.catch),
            ("DyeMerchant", partial(d.stall, True)),
            ("LobsterPot", d.trap),
            ("OarStand", d.oars),
            ("SailRolls", d.sailcloth),
            ("TimberStack", d.timber),
        ],
        "Rigging and signals": [
            ("Hawser", d.coil),
            ("Capstan", d.capstan),
            ("ShipsBell", d.bell),
            ("ChannelBuoy", d.buoy),
            ("DockLadder", partial(q.ladder, 63, 215)),
            ("Gangway", q.gangway),
        ],
        "Tide pools": [
            ("FanCoral", d.coral),
            ("MarshReeds", d.reeds),
            ("Driftwood", d.driftwood),
            ("HerringGull", d.gull),
            ("SoaringGull", partial(d.gull, True)),
            ("SignalFire", q.brazier),
        ],
        "Customs": [
            ("SeaGate", q.gate),
            ("QuayTile", q.paving),
            ("Breakwater", q.breakwater),
            ("Wayfinder", q.sign),
            ("WaterCask", partial(d.barrel, water=True)),
            ("SpiceSacks", partial(d.storage, "SackStack")),
        ],
    }


def export(scene):
    with (folder / "catalog.txt").open("w") as stream:
        for group in scene.collection.children:
            if group.get("kit"):
                print("[" + group.name + "]", file=stream)
                for obj in group.objects:
                    save(obj, folder)
                    print(obj.name, file=stream)


def group(scene, name):
    g = bpy.data.collections.new(name)
    scene.collection.children.link(g)
    return g


def studio(scene, atlas):
    scene.world = bpy.data.worlds.new("Gulf")
    scene.world.color = (0.52, 0.62, 0.83)
    for pos, power, tint in [
        ((-3, 5, 6) if atlas else (-4, -5, 7), 3.12, (1, 0.86, 0.7)),
        ((4, 2, 3) if atlas else (4, 1, 5), 1.1, (0.74, 0.92, 1)),
        ((1, 5, -2) if atlas else (1, 5, 2), 2.3, (1, 0.92, 0.78)),
    ]:
        lamp = bpy.data.lights.new("Sun", "SUN")
        lamp.energy = power
        lamp.angle = 0.23
        lamp.color = tint
        obj = bpy.data.objects.new("Sun", lamp)
        scene.collection.objects.link(obj)
        obj.rotation_euler = Vector(pos).to_track_quat("Z", "Y").to_euler()
    camera = bpy.data.objects.new("View", bpy.data.cameras.new("View"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.clip_end = 50000
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 10
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = atlas
    return camera


def catalog(scene, models):
    camera = studio(scene, True)
    camera.location.z = 5000
    camera.data.ortho_scale = 3000
    for i, (name, obj) in enumerate(models.items()):
        angle = Vector((0.65, -1, 0.64))
        if name in ("CorsairGalleon", "PearlCutter", "GuildSloop"):
            angle = Vector((0.55, -1, 0.38))
        if name in (
            "QuayTile",
            "PierStraight",
            "LandingSteps",
            "PierCorner",
            "RopePier",
            "Gangway",
            "Rowboat",
        ):
            angle.z = 1.04
        rot = angle.to_track_quat("Z", "Y").inverted().to_matrix().to_4x4()
        bounds = list(zip(*(rot @ v.co for v in obj.data.vertices)))
        center = Vector([(max(a) + min(a)) / 2 for a in bounds])
        scale = 264 / max(max(a) - min(a) for a in bounds[:2])
        pos = Vector(((i % 6 - 2.5) * 300, (4.5 - i // 6) * 300, 0))
        obj.matrix_world = (
            Matrix.Translation(pos) @ Matrix.Scale(scale, 4) @ Matrix.Translation(-center) @ rot
        )
    size = 174 if "--quick" in sys.argv else 420
    scene.render.resolution_x = size * 6
    scene.render.resolution_y = size * 10
    scene.cycles.samples = 3 if "--quick" in sys.argv else 12
    scene.render.filepath = str(temp / "Harbor.png")
    bpy.ops.render.render(write_still=True)


def build():
    from blocks import mesh, scene
    from lights import dusk, lanterns

    scene.name = "Harbor"
    models = {}
    for title, items in library().items():
        collection = group(scene, title)
        collection["kit"] = True
        for name, make in items:
            seed(name)
            make()
            obj = mesh(name)
            lanterns(obj)
            obj.asset_mark()
            collection.objects.link(obj)
            scene.collection.objects.unlink(obj)
            models[name] = obj
    if "--catalog" in sys.argv:
        return catalog(scene, models)
    from harbor import assemble

    assemble(scene, models, studio(scene, False), group)
    export(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(here / "Harbor.blend"), compress=True)
    if "--preview" in sys.argv:
        scene.render.filepath = str(here / "Harbor.png")
        bpy.ops.render.render(write_still=True)
        dusk(scene)
        scene.render.filepath = str(here / "Dusk.png")
        bpy.ops.render.render(write_still=True)


if bpy.context.scene.name == "Harbor":
    export(bpy.context.scene)
else:
    build()
