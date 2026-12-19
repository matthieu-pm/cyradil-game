import unreal as ue

path = '/Game/Art/M_Voxel'
edit = ue.MaterialEditingLibrary
assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
if not assets.does_asset_exist(path):
    material = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        'M_Voxel', '/Game/Art', ue.Material, ue.MaterialFactoryNew())
    color = edit.create_material_expression(material, ue.MaterialExpressionVertexColor, -540, -180)
    ambient = edit.create_material_expression(material, ue.MaterialExpressionMultiply, -280, 80)
    ambient.set_editor_property('const_b', 0.22)
    assert edit.connect_material_property(color, '', ue.MaterialProperty.MP_BASE_COLOR)
    assert edit.connect_material_expressions(color, '', ambient, 'A')
    assert edit.connect_material_property(ambient, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    edit.recompile_material(material)
    assert assets.save_loaded_asset(material)

material = assets.load_asset(path)
if not material.get_editor_property('used_with_instanced_static_meshes'):
    material.set_editor_property('used_with_instanced_static_meshes', True)
    edit.recompile_material(material)
    assert assets.save_loaded_asset(material)

# Legendary sword runes: the vertex color itself glows, bright enough to bloom.
path = '/Game/Art/M_VoxelGlow'
if not assets.does_asset_exist(path):
    material = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        'M_VoxelGlow', '/Game/Art', ue.Material, ue.MaterialFactoryNew())
    color = edit.create_material_expression(material, ue.MaterialExpressionVertexColor, -540, -180)
    glow = edit.create_material_expression(material, ue.MaterialExpressionMultiply, -280, 80)
    glow.set_editor_property('const_b', 3.0)
    assert edit.connect_material_property(color, '', ue.MaterialProperty.MP_BASE_COLOR)
    assert edit.connect_material_expressions(color, '', glow, 'A')
    assert edit.connect_material_property(glow, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
    edit.recompile_material(material)
    assert assets.save_loaded_asset(material)
