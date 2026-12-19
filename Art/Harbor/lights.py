import bpy


def lanterns(obj):
    m = obj.data
    attr = m.color_attributes["Pigment"]
    lit = bpy.data.materials.get("Lantern glass")
    if not lit:
        lit = bpy.data.materials.new("Lantern glass")
        lit.use_nodes = True
        shader = lit.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Emission Color"].default_value = (1, 0.55, 0.09, 1)
        shader.inputs["Emission Strength"].default_value = 1.8
    m.materials.append(lit)
    for face in m.polygons:
        r, g, b, _ = attr.data[face.loop_start].color_srgb
        if r > 0.955 and 0.64 < g < 0.84 and b < 0.36:
            face.material_index = 1


def dusk(scene):
    scene.world.color = (0.059, 0.107, 0.233)
    for sun in bpy.data.lights:
        sun.energy *= 0.34
        sun.color = (0.38, 0.56, 1)
    fixtures = {
        "LanternPost": [(0, -112, 205, 1300)],
        "Lighthouse": [(0, -147, 906, 11000), (152, 12, 920, 6500), (-131, -322, 170, 850)],
        "RumTavern": [(-252, -527, 407, 2450), (282, -527, 407, 2450), (0, -410, 690, 1200)],
        "HarborWarehouse": [(0, -430, 222, 2100)],
        "SeaGate": [(s * 236, -189, 111, 1300) for s in (-1, 1)],
        "GovernorManor": [(s * 362, -487, 460, 1750) for s in (-1, 1)],
        "Lookout": [(106, -165, 708, 970)],
        "StiltHut": [(0, -288, 299, 2100)],
        "FishMarket": [(91, -133, 181, 1250)],
        "DyeMerchant": [(91, -133, 181, 1250)],
        "Slipway": [(s * 165, -414, 241, 1850) for s in (-1, 1)],
        "ChannelBuoy": [(0, -18, 96, 610)],
        "SignalFire": [(0, 0, 295, 2500)],
        "CorsairGalleon": [(-822, -257, 401, 1330), (0, -223, 290, 3180), (0, 217, 333, 1880)],
        "GuildSloop": [(-388, -111, 223, 2560)],
        "PearlCutter": [(-310, -110, 205, 1650)],
    }
    for obj in list(scene.objects):
        for x, y, z, power in fixtures.get(obj.name.split(".")[0], []):
            data = bpy.data.lights.new("Amber", "POINT")
            data.energy = 1500 * power
            data.color = (1, 0.38, 0.085)
            data.shadow_soft_size = 49
            point = bpy.data.objects.new("Amber", data)
            scene.collection.objects.link(point)
            point.parent = obj
            point.location = (x, y, z)
