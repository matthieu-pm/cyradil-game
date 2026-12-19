from pathlib import Path

import unreal as ue

stage = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())) / '.artifacts/meshy'
folder = '/Game/Art/Ember'
assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
tools = ue.AssetToolsHelpers.get_asset_tools()
edit = ue.MaterialEditingLibrary


def load(filename, options=None):
    task = ue.AssetImportTask()
    task.filename = str(stage / filename)
    task.destination_path = folder
    task.automated = True
    task.replace_existing = True
    task.save = True
    if options:
        task.options = options
    tools.import_asset_tasks([task])
    ue.log(str(task.imported_object_paths))
    asset = assets.load_asset(folder + '/' + Path(filename).stem)
    assert asset, filename
    return asset


texture = load('T_Ember.jpg')
material = (
    assets.load_asset(folder + '/M_Ember')
    if assets.does_asset_exist(folder + '/M_Ember')
    else tools.create_asset('M_Ember', folder, ue.Material, ue.MaterialFactoryNew())
)
edit.delete_all_material_expressions(material)
color = edit.create_material_expression(material, ue.MaterialExpressionTextureSample, -580, -180)
color.set_editor_property('texture', texture)
ambient = edit.create_material_expression(material, ue.MaterialExpressionMultiply, -280, 80)
ambient.set_editor_property('const_b', 0.28)
assert edit.connect_material_property(color, 'RGB', ue.MaterialProperty.MP_BASE_COLOR)
assert edit.connect_material_expressions(color, 'RGB', ambient, 'A')
assert edit.connect_material_property(ambient, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
material.set_editor_property('used_with_skeletal_mesh', True)
material.set_editor_property('two_sided', True)
edit.recompile_material(material)
assert assets.save_loaded_asset(material, False)

ue.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
options = ue.FbxImportUI()
options.automated_import_should_detect_type = False
options.mesh_type_to_import = ue.FBXImportType.FBXIT_SKELETAL_MESH
options.import_as_skeletal = True
options.import_mesh = True
options.import_materials = False
options.import_textures = False
options.import_animations = False
options.create_physics_asset = False
options.skeletal_mesh_import_data.set_editor_property(
    'normal_import_method', ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
)
mesh = load('SK_Ember.fbx', options)
assert isinstance(mesh, ue.SkeletalMesh)
slots = mesh.get_editor_property('materials')
names = {str(slot.get_editor_property('material_slot_name')) for slot in slots}
ue.log(f'Ember slots {names}')
assert names == {'EmberBody', 'EmberCoat', 'EmberGloves', 'EmberBoots', 'EmberCape'}
assert assets.save_loaded_asset(mesh.get_editor_property('skeleton'), False)
for i in range(len(slots)):
    slot = slots[i].copy()
    slot.set_editor_property('material_interface', material)
    slots[i] = slot
mesh.set_editor_property('materials', slots)
assert assets.save_loaded_asset(mesh, False)
