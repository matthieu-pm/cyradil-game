"""Generate the cartoon, additive and solid passes used by the spell renderer."""
from pathlib import Path

import unreal as ue

assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
edit = ue.MaterialEditingLibrary


def build(name, filename, blend):
    solid = blend == ue.BlendMode.BLEND_MASKED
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
    if solid:
        material.set_editor_property('opacity_mask_clip_value', 0.5)

    def node(kind, x, y, **settings):
        expression = edit.create_material_expression(material, kind, x, y)
        for key, value in settings.items():
            expression.set_editor_property(key, value)
        return expression

    tint = node(ue.MaterialExpressionVertexColor, -1120, -340)
    rgba = node(ue.MaterialExpressionAppendVector, -920, -340)
    assert edit.connect_material_expressions(tint, '', rgba, 'A')
    assert edit.connect_material_expressions(tint, 'A', rgba, 'B')
    sources = {
        'Tint': rgba,
        'ShapeUV': node(ue.MaterialExpressionTextureCoordinate, -920, -140),
        'Style': node(ue.MaterialExpressionTextureCoordinate, -920, 30, coordinate_index=1),
        'Phase': node(ue.MaterialExpressionTextureCoordinate, -920, 200, coordinate_index=2),
        'Extra': node(ue.MaterialExpressionTextureCoordinate, -920, 370, coordinate_index=3),
    }
    if not solid:
        sources['SoftDepth'] = node(ue.MaterialExpressionDepthFade, -920, 540, fade_distance_default=12.0)
    inputs = []
    for key in sources:
        pin = ue.CustomInput()
        pin.set_editor_property('input_name', key)
        inputs.append(pin)
    shader = node(ue.MaterialExpressionCustom, -500, 10, description=name,
                  output_type=ue.CustomMaterialOutputType.CMOT_FLOAT4, inputs=inputs,
                  code=Path(__file__).with_name('spell_common.usf').read_text() + Path(__file__).with_name(filename).read_text())
    for key, source in sources.items():
        assert edit.connect_material_expressions(source, '', shader, key), key
    opacity = ue.MaterialProperty.MP_OPACITY_MASK if solid else ue.MaterialProperty.MP_OPACITY
    for alpha, target in [(False, ue.MaterialProperty.MP_EMISSIVE_COLOR), (True, opacity)]:
        mask = node(ue.MaterialExpressionComponentMask, -185, 140 if alpha else 10,
                    r=not alpha, g=not alpha, b=not alpha, a=alpha)
        assert edit.connect_material_expressions(shader, '', mask, '')
        assert edit.connect_material_property(mask, '', target)
    edit.recompile_material(material)
    assert assets.save_loaded_asset(material, only_if_is_dirty=False)


build('M_Spell', 'spell.usf', ue.BlendMode.BLEND_TRANSLUCENT)
build('M_SpellLight', 'spell_light.usf', ue.BlendMode.BLEND_ADDITIVE)
build('M_SpellSolid', 'spell_solid.usf', ue.BlendMode.BLEND_MASKED)
