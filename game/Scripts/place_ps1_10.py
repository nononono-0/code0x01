# Slice 10. Replace greybox props with the Blender kit. Not gameplay code.
import os
import traceback

import unreal

FBX_DIR = r"c:\cursor\code0x01\art\ps1\fbx"
MESH_DIR = "/Game/Meshes/Ps1"
MATERIAL_PATH = "/Game/Materials/M_VertexUnlit"
LEVEL_PATH = "/Game/Maps/Apartment"

# The static mesh is the actor root, so a relative offset moves the actor.
# Photo-target meshes keep their origin at the old cube center (see
# art/ps1/shift_origins.py). Everything else has its origin on the bottom
# and is placed on the surface it stands on.
PHOTO = "PhotoTargets"
SET = "Set"


def log(text):
    unreal.log("PS1 " + text)


def ensure_material():
    if unreal.EditorAssetLibrary.does_asset_exist(MATERIAL_PATH):
        return unreal.EditorAssetLibrary.load_asset(MATERIAL_PATH)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    material = tools.create_asset(
        "M_VertexUnlit", "/Game/Materials", unreal.Material, unreal.MaterialFactoryNew()
    )
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    color = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionVertexColor, -280, 0
    )
    unreal.MaterialEditingLibrary.connect_material_property(
        color, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR
    )
    unreal.MaterialEditingLibrary.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    log("created M_VertexUnlit")
    return material


def import_meshes():
    os.makedirs  # keep linters calm if the path is missing
    tasks = []
    names = []
    for filename in sorted(os.listdir(FBX_DIR)):
        if not filename.lower().endswith(".fbx"):
            continue
        name = os.path.splitext(filename)[0]
        task = unreal.AssetImportTask()
        task.filename = os.path.join(FBX_DIR, filename)
        task.destination_path = MESH_DIR
        task.destination_name = name
        task.automated = True
        task.replace_existing = True
        task.save = True
        options = unreal.FbxImportUI()
        options.set_editor_property("import_mesh", True)
        options.set_editor_property("import_textures", False)
        options.set_editor_property("import_materials", False)
        options.set_editor_property("import_as_skeletal", False)
        data = options.static_mesh_import_data
        data.set_editor_property("combine_meshes", True)
        data.set_editor_property("generate_lightmap_u_vs", False)
        data.set_editor_property("auto_generate_collision", True)
        try:
            data.set_editor_property(
                "vertex_color_import_option", unreal.VertexColorImportOption.REPLACE
            )
        except Exception as exc:
            log("vertex color option skipped: " + str(exc))
        task.options = options
        tasks.append(task)
        names.append(name)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    meshes = {}
    for name in names:
        path = MESH_DIR + "/" + name
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError("import failed: " + name)
        mesh = unreal.EditorAssetLibrary.load_asset(path)
        meshes[name] = mesh
        bounds = mesh.get_bounds()
        extent = bounds.box_extent
        log(
            "mesh {0} extent {1:.1f} {2:.1f} {3:.1f}".format(
                name, extent.x, extent.y, extent.z
            )
        )
    return meshes


def prepare_mesh(mesh, material):
    mesh.set_material(0, material)
    try:
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.enabled = False
        mesh.set_editor_property("nanite_settings", nanite)
    except Exception as exc:
        log("nanite: " + str(exc))
    try:
        body = mesh.get_editor_property("body_setup")
        body.set_editor_property(
            "collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        )
    except Exception as exc:
        log("collision: " + str(exc))
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)


def actors_by_label():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    found = {}
    for actor in sub.get_all_level_actors():
        found.setdefault(actor.get_actor_label(), actor)
    return sub, found


def place(found, label, mesh, material, yaw, location, folder):
    actor = found[label]
    comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_material(0, material)
    comp.set_simulate_physics(False)
    actor.set_actor_scale3d(unreal.Vector(1.0, 1.0, 1.0))
    actor.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)), False)
    actor.set_actor_location(location, False, True)
    actor.set_folder_path(folder)
    log("placed " + label)


def spawn(sub, found, label, mesh, material, yaw, location, folder, block):
    if label in found:
        place(found, label, mesh, material, yaw, location, folder)
        return found[label]
    actor = sub.spawn_actor_from_class(
        unreal.StaticMeshActor, location, unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
    )
    actor.set_actor_label(label)
    comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_material(0, material)
    comp.set_simulate_physics(False)
    if block:
        comp.set_collision_profile_name("BlockAll")
    else:
        comp.set_collision_profile_name("NoCollision")
    actor.set_folder_path(folder)
    found[label] = actor
    log("spawned " + label)
    return actor


def retire(found, label):
    actor = found.get(label)
    if actor is None:
        return
    for comp in list(actor.get_components_by_class(unreal.ActorComponent)):
        if "Photo" in comp.get_class().get_name():
            comp.destroy_component(actor)
            log("removed PhotoTarget from " + label)
    if isinstance(actor, unreal.StaticMeshActor):
        actor.static_mesh_component.set_collision_profile_name("NoCollision")
        actor.static_mesh_component.set_visibility(False)
    actor.set_actor_hidden_in_game(True)
    actor.set_is_temporarily_hidden_in_editor(True)
    actor.set_folder_path("Set/Retired")
    log("retired " + label)


def main():
    material = ensure_material()
    meshes = import_meshes()
    vhs = meshes["Vhs"].get_bounds().box_extent
    if vhs.z < 2.0 or vhs.z > 20.0:
        raise RuntimeError("Vhs half-height {0:.2f} cm, expected about 5".format(vhs.z))
    for mesh in meshes.values():
        prepare_mesh(mesh, material)
    sub, found = actors_by_label()

    # Photo targets. Actor pivot stays at the old cube center.
    place(found, "Vhs", meshes["Vhs"], material, 0, unreal.Vector(36.0, 69.0, 45.0), PHOTO)
    place(found, "Tape", meshes["Tape"], material, 0, unreal.Vector(40.0, 174.0, 44.0), PHOTO)
    place(found, "Radio", meshes["Radio"], material, 180, unreal.Vector(552.0, 200.0, 90.0), PHOTO)
    place(found, "Frame", meshes["Frame"], material, 90, unreal.Vector(247.0, 20.0, 167.0), PHOTO)
    place(found, "Phone", meshes["Phone"], material, 0, unreal.Vector(377.0, 30.0, 53.0), PHOTO)
    place(found, "Kettle", meshes["Kettle"], material, 0, unreal.Vector(424.0, 542.0, 93.6), PHOTO)
    place(found, "Mug", meshes["Mug"], material, 0, unreal.Vector(480.0, 400.0, 77.5), PHOTO)
    place(found, "Mirror", meshes["Mirror"], material, -90, unreal.Vector(52.5, 588.0, 117.5), PHOTO)
    place(found, "Silhouette_Body", meshes["Silhouette"], material, 90, unreal.Vector(1607.0, 400.0, -452.5), PHOTO)

    place(found, "TvStand", meshes["TvStand"], material, 0, unreal.Vector(31.0, 117.5, 0.0), SET)
    place(found, "Tv", meshes["Tv"], material, 0, unreal.Vector(20.0, 120.0, 36.0), SET)
    place(found, "Sofa", meshes["Sofa"], material, 90, unreal.Vector(275.0, 52.5, 0.0), SET)
    place(found, "Shelf", meshes["Shelf"], material, 90, unreal.Vector(250.0, 23.0, 149.0), SET)
    place(found, "Nightstand", meshes["Nightstand"], material, 0, unreal.Vector(376.0, 33.0, 0.0), SET)
    place(found, "Desk", meshes["Desk"], material, 90, unreal.Vector(407.5, 292.5, 0.0), SET)
    place(found, "Chair", meshes["Chair"], material, 180, unreal.Vector(404.0, 234.0, 0.0), SET)
    place(found, "Monitor", meshes["Monitor"], material, -90, unreal.Vector(415.0, 309.0, 75.0), SET)
    place(found, "PcCase", meshes["PcCase"], material, 90, unreal.Vector(492.5, 326.0, 0.0), SET)
    place(found, "Lamp", meshes["Lamp"], material, 0, unreal.Vector(448.0, 300.0, 75.0), SET)
    place(found, "KitchenCounter", meshes["KitchenCounter"], material, -90, unreal.Vector(442.5, 555.0, 0.0), SET)
    place(found, "Stove", meshes["Stove"], material, -90, unreal.Vector(527.5, 555.0, 0.0), SET)
    place(found, "Fridge", meshes["Fridge"], material, -90, unreal.Vector(347.5, 555.0, 0.0), SET)
    place(found, "KitchenTable", meshes["KitchenTable"], material, 0, unreal.Vector(497.0, 393.0, 0.0), SET)
    place(found, "Door", meshes["Door"], material, 0, unreal.Vector(5.0, 525.0, 0.0), SET)
    place(found, "BathroomDoor", meshes["BathroomDoor"], material, 90, unreal.Vector(227.5, 437.0, 0.0), SET)
    place(found, "StreetLamp", meshes["StreetLamp"], material, 180, unreal.Vector(1661.0, 400.0, -520.0), SET)
    place(found, "Facade", meshes["Facade"], material, 180, unreal.Vector(2347.5, 400.0, -520.0), SET)
    place(found, "Sill_Room", meshes["Sill"], material, 0, unreal.Vector(552.0, 175.0, 78.0), SET)
    place(found, "Sill_Kitchen", meshes["Sill"], material, 0, unreal.Vector(552.0, 470.0, 78.0), SET)
    place(found, "Playground_Bench", meshes["PlaygroundBench"], material, 0, unreal.Vector(1555.0, 353.5, -520.0), SET)
    place(found, "Playground_Slide", meshes["PlaygroundSlide"], material, 0, unreal.Vector(1775.0, 581.0, -520.0), SET)
    place(found, "Playground_Carousel", meshes["PlaygroundCarousel"], material, 0, unreal.Vector(1770.0, 236.0, -520.0), SET)

    spawn(
        sub, found, "WindowFrame", meshes["WindowFrame"], material, 0,
        unreal.Vector(558.0, 175.0, 80.0), SET, False,
    )
    spawn(
        sub, found, "KitchenWindowFrame", meshes["KitchenWindowFrame"], material, 0,
        unreal.Vector(558.0, 470.0, 80.0), SET, False,
    )
    retire(found, "Clock")

    for label in (
        "Sofa_Back", "MonitorScreen", "StreetLamp_Head",
        "Silhouette_Head", "Silhouette_Torso", "Mullion_Room", "Mullion_Kitchen",
    ):
        retire(found, label)
    for label in list(found):
        if label.startswith("FacadeWin_"):
            retire(found, label)

    unreal.EditorLevelLibrary.save_current_level()
    log("saved " + LEVEL_PATH)


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
