# Slice 12, step 12.1d: wire exec inside HudMake/HudShow/HudHide and attach them to sit/stand/setup chains.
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


def link_chain(graph, names):
    pin = node(graph, "K2Node_FunctionEntry_0").find_then_pin()
    for name in names:
        target = node(graph, name)
        d.connect(pin, target.find_execute_pin())
        pin = target.find_then_pin()
    log("{0}: chain {1}".format(graph, names))


def attach(character, graph, tail_name, func_name):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, graph)
    new = d.call(editor, d.CHARACTER_CLASS + ":" + func_name)
    d.connect(node(graph, tail_name).find_then_pin(), new.find_execute_pin())
    log("{0}: {1} -> {2}".format(graph, tail_name, func_name))


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.1d\n")
    character = unreal.EditorAssetLibrary.load_asset(d.CHARACTER_PATH)
    link_chain("HudMake", ["K2Node_CreateWidget_0", "K2Node_VariableSet_0", "K2Node_CallFunction_1", "K2Node_VariableSet_1"])
    link_chain("HudShow", ["K2Node_CallFunction_0", "K2Node_CallFunction_1", "K2Node_VariableSet_0"])
    link_chain("HudHide", ["K2Node_VariableSet_0"])
    attach(character, "EnterDesk", "K2Node_CallFunction_10", "HudShow")
    attach(character, "ExitDesk", "K2Node_CallFunction_7", "HudHide")
    attach(character, "SetupDeskUi", "K2Node_CallFunction_104", "HudMake")
    ok = d.LIB.compile_blueprint(character)
    log("character compile " + str(ok))
    if not ok:
        raise RuntimeError("character did not compile, nothing saved")
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("step 12.1d saved")


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())
