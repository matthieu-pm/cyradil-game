from pathlib import Path

import unreal as ue

animated = globals().get('showcase', False)
stage = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())) / '.artifacts' / ('showcase' if animated else 'meshy')
name = globals()['character']
costume = not animated and name.startswith(('Ember', 'Ash')) and name not in ('Ember', 'Ash')
recruit = name in ('Sera', 'Juniper', 'Bastian', 'Nyx', 'Orla')
assert animated or costume or recruit or name in ('Ash', 'Ember', 'HumanFemale', 'HumanMale', 'ElfFemale', 'ElfMale')
has_cape = name in ('Ash', 'Ember')
appearance = 'Showcase' if animated else name.removesuffix('Female').removesuffix('Male')
if costume:
    appearance = 'Ember' if name.startswith('Ember') else 'Ash'
if recruit:
    appearance = 'Recruits'
folder = f'/Game/Art/{appearance}'
assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
tools = ue.AssetToolsHelpers.get_asset_tools()
edit = ue.MaterialEditingLibrary


def load(filename, options=None, destination=None):
    task = ue.AssetImportTask()
    task.filename = str(stage / filename)
    task.destination_path = folder
    if destination:
        task.destination_name = destination
    task.automated = True
    task.replace_existing = True
    task.save = True
    if options:
        task.options = options
    tools.import_asset_tasks([task])
    ue.log(str(task.imported_object_paths))
    asset = assets.load_asset(folder + '/' + (destination or Path(filename).stem))
    assert asset, filename
    return asset


texture = load(f'T_{name}.jpg' if costume else f'T_{name}.png')
material = (
    assets.load_asset(folder + f'/M_{name}')
    if assets.does_asset_exist(folder + f'/M_{name}')
    else tools.create_asset(f'M_{name}', folder, ue.Material, ue.MaterialFactoryNew())
)
edit.delete_all_material_expressions(material)
color = edit.create_material_expression(material, ue.MaterialExpressionTextureSample, -580, -180)
color.set_editor_property('texture', texture)
ambient = edit.create_material_expression(material, ue.MaterialExpressionMultiply, -280, 80)
ambient.set_editor_property('const_b', 0.28)
assert edit.connect_material_property(color, 'RGB', ue.MaterialProperty.MP_BASE_COLOR)
assert edit.connect_material_expressions(color, 'RGB', ambient, 'A')
assert edit.connect_material_property(ambient, '', ue.MaterialProperty.MP_EMISSIVE_COLOR)
if not has_cape:
    roughness = edit.create_material_expression(material, ue.MaterialExpressionConstant, -280, 280)
    roughness.set_editor_property('r', 0.82)
    assert edit.connect_material_property(roughness, '', ue.MaterialProperty.MP_ROUGHNESS)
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
mesh = load(f'SK_{name}.fbx', options)
assert isinstance(mesh, ue.SkeletalMesh)
slots = mesh.get_editor_property('materials')
names = {str(slot.get_editor_property('material_slot_name')) for slot in slots}
ue.log(f'{name} slots {names}')
parts = ['Body'] if animated or costume or recruit else ['Body', 'Coat', 'Gloves', 'Boots']
if has_cape:
    parts.append('Cape')
assert names == {name + part for part in parts}
assert assets.save_loaded_asset(mesh.get_editor_property('skeleton'), False)
for i in range(len(slots)):
    slot = slots[i].copy()
    slot.set_editor_property('material_interface', material)
    slots[i] = slot
mesh.set_editor_property('materials', slots)
assert assets.save_loaded_asset(mesh, False)
if animated:
    options = ue.FbxImportUI()
    options.automated_import_should_detect_type = False
    options.mesh_type_to_import = ue.FBXImportType.FBXIT_ANIMATION
    options.import_mesh = False
    options.import_animations = True
    options.skeleton = mesh.get_editor_property('skeleton')
    options.anim_sequence_import_data.set_editor_property('use_default_sample_rate', True)
    animation = load(f'SK_{name}.fbx', options, f'A_{name}')
    assert isinstance(animation, ue.AnimSequence)
    assert assets.save_loaded_asset(animation, False)
