# One-shot editor script for slice 02. Not gameplay.
import csv
import traceback

import unreal

CSV_PATH = r"c:\cursor\code0x01\docs\changes\archive\02-greybox-apartment\layout-ue.csv"
MATERIAL_DIR = "/Game/Materials"
MASTER_PATH = MATERIAL_DIR + "/M_FlatUnlit"
MAP_PATH = "/Game/Maps/Apartment"

HEX = {
    "Wall": "3E3834",
    "Floor": "2A2624",
    "FloorHall": "241F1C",
    "FloorKitchen": "34302B",
    "BathFloor": "1C1917",
    "Ceil": "4A453F",
    "Furn": "5C5148",
    "Door": "B08948",
    "Monitor": "161616",
    "Screen": "7D9A78",
    "Sill": "6D645C",
    "Lamp": "F0D060",
    "Silhouette": "0C0C0C",
    "Mirror": "9EB4BC",
    "TrueItem": "C5D2B0",
    "FalseItem": "B08A98",
    "Yard": "D5DDE4",
    "Facade": "5A6974",
    "OwnFacade": "4C5964",
    "WinDark": "1A2128",
    "WinLit": "D7B16A",
    "Play": "667068",
}

CUBE = "/Engine/BasicShapes/Cube"
CYLINDER = "/Engine/BasicShapes/Cylinder"


def srgb_hex(text):
    raw = int(text, 16)
    channels = [((raw >> 16) & 255) / 255.0, ((raw >> 8) & 255) / 255.0, (raw & 255) / 255.0]

    def linear(value):
        if value <= 0.04045:
            return value / 12.92
        return ((value + 0.055) / 1.055) ** 2.4

    return unreal.LinearColor(linear(channels[0]), linear(channels[1]), linear(channels[2]), 1.0)


def ensure_master():
    if unreal.EditorAssetLibrary.does_asset_exist(MASTER_PATH):
        return unreal.EditorAssetLibrary.load_asset(MASTER_PATH)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    material = tools.create_asset("M_FlatUnlit", MATERIAL_DIR, unreal.Material, unreal.MaterialFactoryNew())
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    color = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionVectorParameter, -350, 0
    )
    color.set_editor_property("parameter_name", "Color")
    color.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1.0))
    unreal.MaterialEditingLibrary.connect_material_property(color, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    unreal.MaterialEditingLibrary.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material


def ensure_instances(master):
    instances = {}
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    for key, hex_color in HEX.items():
        path = "{0}/MI_{1}".format(MATERIAL_DIR, key)
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            instance = unreal.EditorAssetLibrary.load_asset(path)
        else:
            instance = tools.create_asset(
                "MI_{0}".format(key), MATERIAL_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()
            )
        unreal.MaterialEditingLibrary.set_material_instance_parent(instance, master)
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(instance, "Color", srgb_hex(hex_color))
        unreal.MaterialEditingLibrary.update_material_instance(instance)
        unreal.EditorAssetLibrary.save_loaded_asset(instance)
        instances[key] = instance
    return instances


def load_rows():
    with open(CSV_PATH, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def clear_old_geometry(actors):
    extra = {"Window", "KitchenWindow", "Silhouette", "Lamp", "Playground_Carousel"}
    for actor in list(actors.get_all_level_actors()):
        label = actor.get_actor_label()
        if isinstance(actor, unreal.StaticMeshActor) or label in extra:
            actors.destroy_actor(actor)


def place_mesh(actors, mesh, name, location, scale, material, block):
    actor = actors.spawn_actor_from_class(unreal.StaticMeshActor, location, unreal.Rotator(0.0, 0.0, 0.0))
    actor.set_actor_label(name)
    actor.set_actor_scale3d(scale)
    component = actor.static_mesh_component
    component.set_static_mesh(mesh)
    component.set_material(0, material)
    # The engine cube keeps the BlockAll profile. Setting only CollisionEnabled
    # does not survive load: every mesh comes back as Query and Physics.
    if block:
        component.set_collision_profile_name("BlockAll")
    else:
        component.set_collision_profile_name("NoCollision")
    return actor


def place_empty(actors, name, location):
    actor = actors.spawn_actor_from_class(unreal.Actor, location, unreal.Rotator(0.0, 0.0, 0.0))
    actor.set_actor_label(name)
    root = actor.root_component
    if root is not None:
        root.set_mobility(unreal.ComponentMobility.STATIC)
    return actor


def collision_mismatches(actors, rows):
    by_label = {actor.get_actor_label(): actor for actor in actors.get_all_level_actors()}
    miss = []
    for row in rows:
        actor = by_label.get(row["Name"])
        if actor is None or not isinstance(actor, unreal.StaticMeshActor):
            miss.append(row["Name"])
            continue
        enabled = actor.static_mesh_component.get_collision_enabled()
        if row["Collision"] == "Block" and enabled == unreal.CollisionEnabled.NO_COLLISION:
            miss.append(row["Name"])
        if row["Collision"] == "None" and enabled != unreal.CollisionEnabled.NO_COLLISION:
            miss.append(row["Name"])
    for name in ("Lamp", "Playground_Carousel"):
        actor = by_label.get(name)
        if actor is None or not isinstance(actor, unreal.StaticMeshActor):
            miss.append(name)
            continue
        if actor.static_mesh_component.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION:
            miss.append(name)
    return miss


def place_player_start(actors):
    location = unreal.Vector(270.0, 175.0, 100.0)
    rotation = unreal.Rotator(0.0, 0.0, 0.0)
    found = None
    for actor in actors.get_all_level_actors():
        if isinstance(actor, unreal.PlayerStart):
            found = actor
            break
    if found is None:
        found = actors.spawn_actor_from_class(unreal.PlayerStart, location, rotation)
    else:
        found.set_actor_location(location, False, True)
        found.set_actor_rotation(rotation, False)
    found.set_actor_label("PlayerStart")


def main():
    unreal.log("BUILD02 start")
    master = ensure_master()
    instances = ensure_instances(master)
    missing = [key for key in HEX if key not in instances]
    if missing:
        raise RuntimeError("missing instances: {0}".format(missing))

    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    clear_old_geometry(actors)

    cube = unreal.EditorAssetLibrary.load_asset(CUBE)
    cylinder = unreal.EditorAssetLibrary.load_asset(CYLINDER)
    rows = load_rows()
    for row in rows:
        place_mesh(
            actors,
            cube,
            row["Name"],
            unreal.Vector(float(row["LocX_cm"]), float(row["LocY_cm"]), float(row["LocZ_cm"])),
            unreal.Vector(float(row["ScaleX"]), float(row["ScaleY"]), float(row["ScaleZ"])),
            instances[row["Material"]],
            row["Collision"] == "Block",
        )

    place_mesh(
        actors, cylinder, "Lamp",
        unreal.Vector(415.0, 315.0, 86.0),
        unreal.Vector(0.32, 0.32, 0.16),
        instances["Lamp"], False,
    )
    place_mesh(
        actors, cylinder, "Playground_Carousel",
        unreal.Vector(1350.0, 40.0, -504.0),
        unreal.Vector(1.9, 1.9, 0.32),
        instances["Play"], False,
    )

    window = place_empty(actors, "Window", unreal.Vector(570.0, 175.0, 150.0))
    kitchen_window = place_empty(actors, "KitchenWindow", unreal.Vector(570.0, 470.0, 150.0))
    silhouette = place_empty(actors, "Silhouette", unreal.Vector(1187.0, 204.0, -452.5))
    for actor in actors.get_all_level_actors():
        label = actor.get_actor_label()
        if label in ("Silhouette_Body", "Silhouette_Torso", "Silhouette_Head"):
            actor.attach_to_actor(
                silhouette,
                unreal.Name(""),
                unreal.AttachmentRule.KEEP_WORLD,
                unreal.AttachmentRule.KEEP_WORLD,
                unreal.AttachmentRule.KEEP_WORLD,
                False,
            )
    place_player_start(actors)

    by_label = {actor.get_actor_label(): actor for actor in actors.get_all_level_actors()}
    collision_miss = collision_mismatches(actors, rows)
    if collision_miss:
        raise RuntimeError("collision mismatch before save: {0}".format(collision_miss[:12]))

    labels = list(by_label)
    required = [
        "Room", "Hall", "Kitchen", "Window", "KitchenWindow", "Door", "BathroomDoor",
        "Desk", "Monitor", "Lamp", "Courtyard", "Facade", "StreetLamp", "Silhouette", "PlayerStart",
    ]
    absent = [name for name in required if name not in labels]
    if absent:
        raise RuntimeError("missing actors: {0}".format(absent))

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    collision_miss = collision_mismatches(actors, rows)
    if collision_miss:
        raise RuntimeError("collision mismatch after reload: {0}".format(collision_miss[:12]))

    result_path = r"c:\cursor\code0x01\game\Saved\build02_ok.txt"
    with open(result_path, "w", encoding="utf-8") as handle:
        handle.write("cubes={0}\nlabels={1}\n".format(len(rows), ",".join(required)))
    unreal.log("BUILD02_OK cubes={0}".format(len(rows)))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        unreal.log_error("BUILD02_FAIL\n" + traceback.format_exc())
        raise
