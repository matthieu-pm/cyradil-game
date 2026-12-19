"""Generate the surface and additive passes used by the spell renderer."""
from pathlib import Path

import unreal as ue

assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
edit = ue.MaterialEditingLibrary


def build(name, filename, blend):
    path = '/Game/Art/' + name
    if assets.does_asset_exist(path):
        material = assets.load_asset(path)
        edit.delete_all_material_expressions(material)
    else:
        material = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            name, '/Game/Art', ue.Material, ue.MaterialFactoryNew())
    material.set_editor_property('blend_mode', blend)
    material.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    material.set_editor_property('two_sided', True)

    def node(kind, x, y, **settings):
        expression = edit.create_material_expression(material, kind, x, y)
        for key, value in settings.items():
            expression.set_editor_property(key, value)
        return expression

    sources = {
        'Tint': node(ue.MaterialExpressionVertexColor, -920, -340),
        'ShapeUV': node(ue.MaterialExpressionTextureCoordinate, -920, -140),
        'Style': node(ue.MaterialExpressionTextureCoordinate, -920, 30, coordinate_index=1),
        'Phase': node(ue.MaterialExpressionTextureCoordinate, -920, 200, coordinate_index=2),
        'SoftDepth': node(ue.MaterialExpressionDepthFade, -920, 370, fade_distance_default=12.0),
    }
    inputs = []
    for key in sources:
        pin = ue.CustomInput()
        pin.set_editor_property('input_name', key)
        inputs.append(pin)
    shader = node(ue.MaterialExpressionCustom, -500, 10, description=name,
                  output_type=ue.CustomMaterialOutputType.CMOT_FLOAT4, inputs=inputs,
                  code=Path(__file__).with_name(filename).read_text())
    for key, source in sources.items():
        assert edit.connect_material_expressions(source, '', shader, key), key
    for alpha, target in [(False, ue.MaterialProperty.MP_EMISSIVE_COLOR), (True, ue.MaterialProperty.MP_OPACITY)]:
        mask = node(ue.MaterialExpressionComponentMask, -185, 140 if alpha else 10,
                    r=not alpha, g=not alpha, b=not alpha, a=alpha)
        assert edit.connect_material_expressions(shader, '', mask, '')
        assert edit.connect_material_property(mask, '', target)
    edit.recompile_material(material)
    assert assets.save_loaded_asset(material, only_if_is_dirty=False)


build('M_Spell', 'spell.usf', ue.BlendMode.BLEND_TRANSLUCENT)
build('M_SpellLight', 'spell_light.usf', ue.BlendMode.BLEND_ADDITIVE)
