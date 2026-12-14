# Slice 12, step 12.1 fix: attach the desktop calls to the real tails of the sit/stand chains.
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import importlib
import build_desktop_12 as d

importlib.reload(d)
import unreal

log = d.log
BP = d.CHARACTER_PATH + "." + "BP_FirstPersonCharacter"


def node(graph, name):
    found = unreal.load_object(None, "{0}:{1}.{2}".format(BP, graph, name))
    if found is None:
        raise RuntimeError("missing node {0}.{1}".format(graph, name))
    return found


def attach(character, graph, tail_name, func_name):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, graph)
    tail = node(graph, tail_name)
    new = d.call(editor, d.CHARACTER_CLASS + ":" + func_name)
    d.connect(tail.find_then_pin(), new.find_execute_pin())
    log("{0}: {1} -> {2}".format(graph, tail_name, func_name))


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.1b\n")
    character = unreal.EditorAssetLibrary.load_asset(d.CHARACTER_PATH)
    attach(character, "EnterDesk", "K2Node_CallFunction_10", "OpenDesktopUi")
    attach(character, "ExitDesk", "K2Node_CallFunction_7", "CloseDesktopUi")
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "SetupDeskUi")
    d.connect(node("SetupDeskUi", "K2Node_CallFunction_104").find_then_pin(),
              node("SetupDeskUi", "K2Node_CallFunction_105").find_execute_pin())
    log("SetupDeskUi: SetupTermExtras -> MakeDesktopUi")
    ok = d.LIB.compile_blueprint(character)
    log("character compile " + str(ok))
    if not ok:
        raise RuntimeError("character did not compile, nothing saved")
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("step 12.1b saved")


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())
