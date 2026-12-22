"""Generate the block, leaf, ground and cloud materials from their shaders."""
from pathlib import Path

import unreal as ue

assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
edit = ue.MaterialEditingLibrary
F1, F3 = ue.CustomMaterialOutputType.CMOT_FLOAT1, ue.CustomMaterialOutputType.CMOT_FLOAT3
BASE, GLOW = ue.MaterialProperty.MP_BASE_COLOR, ue.MaterialProperty.MP_EMISSIVE_COLOR


def world_state():
    """What the game tells every material each frame. Kept once made, since materials know its entries by id."""
    path = '/Game/Art/WorldState'
    state = assets.load_asset(path) if assets.does_asset_exist(path) else ue.AssetToolsHelpers.get_asset_tools().create_asset(
        'WorldState', '/Game/Art', ue.MaterialParameterCollection, ue.MaterialParameterCollectionFactoryNew())
    known = list(state.get_editor_property('vector_parameters'))
    if all(str(entry.get_editor_property('parameter_name')) != 'Hero' for entry in known):
        hero = ue.CollectionVectorParameter()
        hero.set_editor_property('parameter_name', 'Hero')
        hero.set_editor_property('default_value', ue.LinearColor(0, 0, 0, 0))
        state.set_editor_property('vector_parameters', known+[hero])
        assert assets.save_loaded_asset(state, only_if_is_dirty=False)
    return state


state = world_state()


class Sheet:
    def __init__(self, name):
        path = '/Game/Art/'+name
        if assets.does_asset_exist(path):
            self.material = assets.load_asset(path)
            edit.delete_all_material_expressions(self.material)
        else:
            self.material = ue.AssetToolsHelpers.get_asset_tools().create_asset(
                name, '/Game/Art', ue.Material, ue.MaterialFactoryNew())
        self.row = -900

    def node(self, kind, **settings):
        self.row += 150
        expression = edit.create_material_expression(self.material, getattr(ue, 'MaterialExpression'+kind), -900, self.row)
        for key, value in settings.items():
            expression.set_editor_property(key, value)
        return expression

    def link(self, source, target, pin='', out=''):
        assert edit.connect_material_expressions(source, out, target, pin), pin

    def place(self):
        """World position without the sway, small enough for shader arithmetic."""
        spot = self.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
        return self.short(spot)

    def short(self, wide):
        cut = self.node('TruncateLWC')
        self.link(wide, cut)
        return cut

    def root(self):
        """Where this instance stands."""
        zero = self.node('Constant3Vector')
        spot = self.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE,
                         transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
        self.link(zero, spot)
        return self.short(spot)

    def shader(self, file, sources, shape=F3, outputs=(), common=True):
        folder = Path(__file__).parent
        pins = []
        for name in sources:
            pin = ue.CustomInput()
            pin.set_editor_property('input_name', name)
            pins.append(pin)
        extra = []
        for name in outputs:
            out = ue.CustomOutput()
            out.set_editor_property('output_name', name)
            out.set_editor_property('output_type', F3)
            extra.append(out)
        code = ((folder/'nature_common.usf').read_text() if common else '')+(folder/file).read_text()
        custom = self.node('Custom', description=file, output_type=shape, inputs=pins, additional_outputs=extra, code=code)
        for name, source in sources.items():
            source, out = source if isinstance(source, tuple) else (source, '')
            self.link(source, custom, name, out)
        return custom

    def part(self, source, out='', **channels):
        some = self.node('ComponentMask', **{key: key in channels for key in 'rgba'})
        self.link(source, some, '', out)
        return some

    def opening(self):
        """Lets the hero show through whatever stands before the camera."""
        camera = self.node('CameraPositionWS')
        hero = self.node('CollectionParameter', collection=state, parameter_name='Hero')

        def seen(spot):
            away = self.node('Subtract')
            self.link(spot, away, 'A')
            self.link(camera, away, 'B')
            return self.short(away)
        custom = self.shader('opening.usf', {
            'Spot': seen(self.node('WorldPosition')), 'Hero': seen(self.part(hero, r=1, g=1, b=1)),
            'Strength': self.part(hero, a=1)}, shape=F1, common=False)
        self.material.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
        self.material.set_editor_property('opacity_mask_clip_value', .5)
        self.paint(custom, ue.MaterialProperty.MP_OPACITY_MASK)

    def paint(self, custom, target, out=''):
        assert edit.connect_material_property(custom, out, target), str(target)

    def save(self, **settings):
        for key, value in settings.items():
            self.material.set_editor_property(key, value)
        edit.recompile_material(self.material)
        assert assets.save_loaded_asset(self.material, only_if_is_dirty=False)


def solid(name, file, common=True, **sources):
    """An opaque material whose shader returns pigment, with the unlit part in Shade."""
    sheet = Sheet(name)
    make = {'Tint': lambda: sheet.node('VertexColor'), 'Facing': lambda: sheet.node('VertexNormalWS'),
            'Meters': lambda: sheet.node('TextureCoordinate'), 'Kind': lambda: sheet.node('TextureCoordinate', coordinate_index=1),
            'Base': lambda: sheet.node('TextureCoordinate', coordinate_index=2)}
    pins = {key: make[key]() for key in ('Tint', 'Facing')+tuple(sources.pop('pins', ()))}
    pins.update({key: value(sheet) for key, value in sources.items()})
    custom = sheet.shader(file, pins, outputs=('Shade',), common=common)
    sheet.paint(custom, BASE, 'return')
    sheet.paint(custom, GLOW, 'Shade')
    return sheet, pins


def top(sheet):
    bounds = sheet.node('PreSkinnedLocalBounds')
    height = sheet.node('ComponentMask', r=False, g=False, b=True, a=False)
    sheet.link(bounds, height, '', 'Max')
    return height


solid('M_Voxel', 'voxel.usf', common=False)[0].save(used_with_instanced_static_meshes=True)

sheet = solid('M_Stand', 'voxel.usf', common=False)[0]
sheet.opening()
sheet.save(used_with_instanced_static_meshes=True)

# M_VoxelGlow with the same opening.
sheet = Sheet('M_StandGlow')
tint, bright = sheet.node('VertexColor'), sheet.node('Multiply', const_b=3.0)
sheet.link(tint, bright, 'A')
sheet.paint(tint, BASE)
sheet.paint(bright, GLOW)
sheet.opening()
sheet.save(used_with_instanced_static_meshes=True)

sheet, pins = solid('M_Leaf', 'leaf.usf', Place=Sheet.place, Root=Sheet.root, Top=top)
sway = sheet.shader('sway.usf', {'Place': pins['Place'], 'Root': pins['Root'], 'Top': pins['Top'], 'Seconds': sheet.node('Time')})
sheet.paint(sway, ue.MaterialProperty.MP_WORLD_POSITION_OFFSET)
sheet.opening()
sheet.save(used_with_instanced_static_meshes=True)

solid('M_Ground', 'ground.usf', pins=('Meters', 'Kind', 'Base'))[0].save(used_with_instanced_static_meshes=True)

sheet = Sheet('M_Clouds')
sheet.material.set_editor_property('material_domain', ue.MaterialDomain.MD_LIGHT_FUNCTION)
clouds = sheet.shader('clouds.usf', {'Place': sheet.place(), 'Seconds': sheet.node('Time'),
                                     'Edge': sheet.node('ScalarParameter', parameter_name='Edge', default_value=90000.0)}, shape=F1)
sheet.paint(clouds, GLOW)
sheet.save()
