import unreal

unreal.EditorPythonScripting.set_keep_python_script_alive(True)

RESULT = r"C:\cursor\code0x01\game\Saved\verify.txt"
state = {"handle": None, "time": 0.0, "phase": "boot", "start": None}


def write(line):
    unreal.log("CODE0X01_VERIFY: " + line)
    with open(RESULT, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def stop(line):
    write(line)
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    unreal.SystemLibrary.execute_console_command(None, "quit")


def tick(delta):
    state["time"] += float(delta)
    try:
        if state["phase"] == "boot" and state["time"] > 1.0:
            editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
            write("editor_map " + editor.get_path_name())
            actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
            write("labels " + ",".join(sorted(a.get_actor_label() for a in actors)))
            floor = next(a for a in actors if a.get_actor_label() == "Floor")
            material = floor.static_mesh_component.get_material(0)
            write("floor_mat " + material.get_path_name())
            write("shading " + str(material.get_editor_property("shading_model")))
            write("collision " + str(floor.static_mesh_component.get_collision_enabled()))
            user = unreal.GameUserSettings.get_game_user_settings()
            user.set_overall_scalability_level(0)
            user.apply_settings(False)
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
            state["phase"] = "play"
            state["time"] = 0.0
            write("play_requested")
        elif state["phase"] == "play" and state["time"] > 2.0 and state["start"] is None:
            world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
            if world is None:
                stop("no_game_world")
                return
            pawns = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Character)
            if not pawns:
                stop("no_character")
                return
            pawn = pawns[0]
            loc = pawn.get_actor_location()
            state["start"] = (loc.x, loc.y, loc.z)
            controller = pawn.get_controller()
            state["yaw"] = controller.get_control_rotation().yaw if controller else 0.0
            write("landed {0} {1:.1f} {2:.1f} {3:.1f}".format(pawn.get_name(), loc.x, loc.y, loc.z))
        elif state["phase"] == "play" and state["start"] is not None:
            world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
            pawn = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Character)[0]
            pawn.add_movement_input(unreal.Vector(1.0, 0.0, 0.0), 1.0, False)
            controller = pawn.get_controller()
            if controller:
                controller.add_yaw_input(1.0)
            if state["time"] > 4.0:
                loc = pawn.get_actor_location()
                sx, sy, sz = state["start"]
                yaw = controller.get_control_rotation().yaw if controller else 0.0
                write(
                    "moved {0:.1f} {1:.1f} {2:.1f} dx {3:.1f} dz {4:.1f} dyaw {5:.1f}".format(
                        loc.x, loc.y, loc.z, loc.x - sx, loc.z - sz, yaw - state["yaw"]
                    )
                )
                stop("done")
    except Exception as exc:
        stop("exception " + repr(exc))


with open(RESULT, "w", encoding="utf-8") as handle:
    handle.write("")
state["handle"] = unreal.register_slate_post_tick_callback(tick)
write("callback_registered")
