import unreal

LOG = "CODE0X01_SETUP"


def log(message):
    unreal.log(f"{LOG}: {message}")


def make_material():
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    if not unreal.EditorAssetLibrary.does_directory_exist("/Game/Materials"):
        unreal.EditorAssetLibrary.make_directory("/Game/Materials")
    material = tools.create_asset(
        "M_BoxUnlit",
        "/Game/Materials",
        unreal.Material,
        unreal.MaterialFactoryNew(),
    )
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    color = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionConstant3Vector, -300, 0
    )
    color.set_editor_property("constant", unreal.LinearColor(0.35, 0.35, 0.35, 1.0))
    connected = unreal.MaterialEditingLibrary.connect_material_property(
        color, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR
    )
    if not connected:
        raise RuntimeError("Unlit color was not connected")
    unreal.MaterialEditingLibrary.recompile_material(material)
    unreal.EditorAssetLibrary.save_asset("/Game/Materials/M_BoxUnlit")
    log("material saved")
    return material


def place_cube(actors, cube, material, label, location, scale):
    actor = actors.spawn_actor_from_object(cube, location)
    actor.set_actor_label(label)
    actor.set_actor_scale3d(scale)
    actor.static_mesh_component.set_material(0, material)
    return actor


def build_level(material):
    level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not level_editor.new_level("/Game/Maps/Apartment", False):
        raise RuntimeError("new_level failed")
    log("empty level created")

    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    if cube is None:
        raise RuntimeError("engine cube missing")

    place_cube(
        actors, cube, material, "Floor",
        unreal.Vector(0.0, 0.0, -10.0),
        unreal.Vector(6.0, 6.0, 0.2),
    )
    wall_z = 135.0
    place_cube(
        actors, cube, material, "WallNorth",
        unreal.Vector(0.0, 300.0, wall_z),
        unreal.Vector(6.4, 0.2, 2.7),
    )
    place_cube(
        actors, cube, material, "WallSouth",
        unreal.Vector(0.0, -300.0, wall_z),
        unreal.Vector(6.4, 0.2, 2.7),
    )
    place_cube(
        actors, cube, material, "WallEast",
        unreal.Vector(300.0, 0.0, wall_z),
        unreal.Vector(0.2, 6.4, 2.7),
    )
    place_cube(
        actors, cube, material, "WallWest",
        unreal.Vector(-300.0, 0.0, wall_z),
        unreal.Vector(0.2, 6.4, 2.7),
    )
    start = actors.spawn_actor_from_class(
        unreal.PlayerStart, unreal.Vector(0.0, 0.0, 100.0), unreal.Rotator(0.0, 0.0, 0.0)
    )
    start.set_actor_label("PlayerStart")
    log("box placed")

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property("default_game_mode", None)
    unreal.EditorLevelLibrary.save_current_level()
    log("level saved")


def point_maps_at_apartment():
    # GameMapsSettings.save_config is not exposed in the 5.8 Python API.
    # Both maps are written in Config/DefaultEngine.ini.
    log("startup map left to Config/DefaultEngine.ini")


def main():
    unreal.SystemLibrary.execute_console_command(None, "r.Nanite.ProjectEnabled 0")
    material = make_material()
    build_level(material)
    point_maps_at_apartment()
    log("done")
    unreal.SystemLibrary.execute_console_command(None, "quit")


if __name__ == "__main__":
    main()
