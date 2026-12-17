# Slice 19 check in Play. MODE "tutorial": leaves the tutorial open. MODE "archive": closes it, sits, opens TUTORIAL.txt.
import unreal

unreal.EditorPythonScripting.set_keep_python_script_alive(True)

MODE = "archive"
RESULT = r"C:\cursor\code0x01\game\Saved\verify19.txt"
state = {"handle": None, "time": 0.0, "step": "boot", "mark": 0.0}


def write(line):
    unreal.log("CODE0X01_V19: " + line)
    with open(RESULT, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def pawn():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    if world is None:
        return None
    found = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Character)
    return found[0] if found else None


def snap(label, p):
    vals = {}
    for name in ("GamePhase", "bTutorial", "ClockLabel", "ArchiveDepth", "bDesk"):
        try:
            vals[name] = p.get_editor_property(name)
        except Exception as error:
            vals[name] = "ERR " + str(error)[:40]
    write(label + " " + repr(vals))


def stop(line):
    write(line)
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None


def go(step):
    state["step"] = step
    state["mark"] = state["time"]


def tick(delta):
    state["time"] += float(delta)
    since = state["time"] - state["mark"]
    try:
        if state["step"] == "boot":
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
            go("wait_play")
        elif state["step"] == "wait_play" and since > 3.0:
            p = pawn()
            if p is None:
                stop("no pawn")
                return
            p.call_method("StartNight")
            go("opened")
        elif state["step"] == "opened" and since > 0.5:
            p = pawn()
            snap("tutorial open", p)
            if MODE == "tutorial":
                stop("done, tutorial left open")
                return
            p.call_method("CloseTutorial")
            go("closed")
        elif state["step"] == "closed" and since > 1.0:
            p = pawn()
            snap("closed", p)
            p.call_method("EnterDesk")
            go("seated")
        elif state["step"] == "seated" and since > 1.0:
            p = pawn()
            snap("seated", p)
            p.call_method("RefreshArchive")
            p.call_method("ShowArchive")
            try:
                p.call_method("ShowLog", args=(0,))
            except Exception as error:
                write("ShowLog call " + str(error)[:120])
            stop("done, archive shown")
    except Exception as exc:
        stop("exception " + repr(exc))


open(RESULT, "w", encoding="utf-8").close()
state["handle"] = unreal.register_slate_post_tick_callback(tick)
write("callback registered")
