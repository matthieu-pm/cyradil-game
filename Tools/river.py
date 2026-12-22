import unreal as ue
from pathlib import Path

assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
edit = ue.MaterialEditingLibrary
path = '/Game/Art/M_River'
if assets.does_asset_exist(path):
    river = assets.load_asset(path)
    edit.delete_all_material_expressions(river)
else:
    river = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        'M_River', '/Game/Art', ue.Material, ue.MaterialFactoryNew())
river.set_editor_property('blend_mode', ue.BlendMode.BLEND_TRANSLUCENT)
river.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)


def node(kind, x, y, **settings):
    expression = edit.create_material_expression(river, kind, x, y)
    for key, value in settings.items():
        expression.set_editor_property(key, value)
    return expression


sources = {
    'Dusk': node(ue.MaterialExpressionScalarParameter, -920, -580, parameter_name='Dusk', default_value=0.0),
    'Meters': node(ue.MaterialExpressionAdd, -920, -430),
    'Stream': node(ue.MaterialExpressionTextureCoordinate, -920, -280, coordinate_index=1),
    'Seconds': node(ue.MaterialExpressionTime, -920, -130),
    'Depth': node(ue.MaterialExpressionDepthFade, -920, 0, fade_distance_default=140.0),
    'Bed': node(ue.MaterialExpressionSceneColor, -920, 170),
}
for i in range(4):
    name = f'Wake{i}'
    sources[name] = node(ue.MaterialExpressionVectorParameter, -920, 360+i*205,
                         parameter_name=name, default_value=ue.LinearColor(0,0,-100,0))
# Coordinates are stored in half precision, so far-off water splits its metres into a near part and a round one.
for index, pin in [(0, 'A'), (2, 'B')]:
    part = node(ue.MaterialExpressionTextureCoordinate, -1150, -430+index*70, coordinate_index=index)
    assert edit.connect_material_expressions(part, '', sources['Meters'], pin)
inputs = []
for name in sources:
    pin = ue.CustomInput()
    pin.set_editor_property('input_name', name)
    inputs.append(pin)
shader = node(ue.MaterialExpressionCustom, -500, 10, description='Briarwell River',
              output_type=ue.CustomMaterialOutputType.CMOT_FLOAT4, inputs=inputs,
              code=Path(__file__).with_suffix('.usf').read_text())
for name, source in sources.items():
    assert edit.connect_material_expressions(source, '', shader, name), name
for opacity, target in [(False, ue.MaterialProperty.MP_EMISSIVE_COLOR), (True, ue.MaterialProperty.MP_OPACITY)]:
    mask = node(ue.MaterialExpressionComponentMask, -185, 140 if opacity else 10,
                r=not opacity, g=not opacity, b=not opacity, a=opacity)
    assert edit.connect_material_expressions(shader, '', mask, '')
    assert edit.connect_material_property(mask, '', target)
edit.recompile_material(river)
assert assets.save_loaded_asset(river, only_if_is_dirty=False)
