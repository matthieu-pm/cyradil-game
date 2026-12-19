"""Bind the traveler FBXs to existing clips, skeletons and 4K base textures."""

from pathlib import Path
import unreal as ue

root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
folder = '/Game/Art/Showcase'
stage = root / '.artifacts/showcase'
assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
tools = ue.AssetToolsHelpers.get_asset_tools()
edit = ue.MaterialEditingLibrary


def fabric(base):
    name = f'M_Traveler{base.removeprefix("Adventurer") or "Male"}'
    path = f'{folder}/{name}'
    mat = (
        assets.load_asset(path)
        if assets.does_asset_exist(path)
        else tools.create_asset(name, folder, ue.Material, ue.MaterialFactoryNew())
    )
    edit.delete_all_material_expressions(mat)

    def node(kind, x, y):
        return edit.create_material_expression(mat, kind, x, y)

    def link(a, b, slot, output=''):
        assert edit.connect_material_expressions(a, output, b, slot)

    tex = node(ue.MaterialExpressionTextureSample, -1120, -350)
    tex.set_editor_property('texture', assets.load_asset(f'{folder}/T_{base}'))
    tint = node(ue.MaterialExpressionVertexColor, -1080, 110)
    painted = node(ue.MaterialExpressionMultiply, -800, 100)
    link(tint, painted, 'A')
    link(tint, painted, 'B')
    original = node(ue.MaterialExpressionMultiply, -780, -300)
    original.set_editor_property('const_b', 25.0)
    link(tex, original, 'A', 'RGB')
    # Alpha distinguishes textured source geometry from newly modeled seams and locks.
    mask = node(ue.MaterialExpressionLinearInterpolate, -540, -260)
    mask.set_editor_property('const_a', 1.0)
    link(original, mask, 'B')
    link(tint, mask, 'Alpha', 'A')
    result = node(ue.MaterialExpressionMultiply, -340, -120)
    link(mask, result, 'A')
    link(painted, result, 'B')
    ambient = node(ue.MaterialExpressionMultiply, -160, 80)
    ambient.set_editor_property('const_b', 0.28)
    link(result, ambient, 'A')
    rough = node(ue.MaterialExpressionConstant, -175, 240)
    rough.set_editor_property('r', 0.84)
    for output, slot in [(result, 'BASE_COLOR'), (ambient, 'EMISSIVE_COLOR'), (rough, 'ROUGHNESS')]:
        assert edit.connect_material_property(output, '', getattr(ue.MaterialProperty, 'MP_' + slot))
    mat.set_editor_property('used_with_skeletal_mesh', True)
    mat.set_editor_property('two_sided', True)
    edit.recompile_material(mat)
    assert assets.save_loaded_asset(mat, False)
    return mat


def import_mesh(name, skeleton, mat):
    options = ue.FbxImportUI()
    options.automated_import_should_detect_type = False
    options.mesh_type_to_import = ue.FBXImportType.FBXIT_SKELETAL_MESH
    options.import_as_skeletal = True
    options.import_mesh = True
    options.import_materials = False
    options.import_textures = False
    options.import_animations = False
    options.create_physics_asset = False
    options.skeleton = skeleton
    data = options.skeletal_mesh_import_data
    data.set_editor_property('vertex_color_import_option', ue.VertexColorImportOption.REPLACE)
    data.set_editor_property('normal_import_method', ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    task = ue.AssetImportTask()
    task.filename = str(stage / f'SK_{name}.fbx')
    task.destination_path = folder
    task.automated = True
    task.replace_existing = True
    task.save = True
    task.options = options
    tools.import_asset_tasks([task])
    mesh = assets.load_asset(f'{folder}/SK_{name}')
    assert task.imported_object_paths and mesh and mesh.get_editor_property('skeleton') == skeleton, name
    slots = mesh.get_editor_property('materials')
    assert len(slots) == 1, name
    slot = slots[0].copy()
    slot.set_editor_property('material_interface', mat)
    mesh.set_editor_property('materials', [slot])
    assert assets.save_loaded_asset(mesh, False)


ue.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
rows = (root / 'Content/Voxels/Showcase/Travelers.txt').read_text().splitlines()
for field, base in enumerate(('Adventurer', 'AdventurerFemale'), 1):
    skeleton = assets.load_asset(f'{folder}/SK_{base}_Skeleton')
    assert skeleton
    mat = fabric(base)
    for line in rows:
        import_mesh(line.split()[field], skeleton, mat)
