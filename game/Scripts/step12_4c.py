# Slice 12, step 12.4c: CloseWindows (hide terminal and panels), HudShow hides panels again.
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal

log = d.log
BP = d.CHARACTER_PATH + "." + "BP_FirstPersonCharacter"


def node(graph, name):
    found = unreal.load_object(None, "{0}:{1}.{2}".format(BP, graph, name))
    if found is None:
        raise RuntimeError("missing node {0}.{1}".format(graph, name))
    return found


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.4c\n")
    character = unreal.EditorAssetLibrary.load_asset(d.CHARACTER_PATH)
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "CloseWindows")
    first = d.call(editor, d.CHARACTER_CLASS + ":HideTerminal")
    second = d.call(editor, d.CHARACTER_CLASS + ":HideDeskPanels")
    d.connect(editor.find_graph_entry_pin(), first.find_execute_pin())
    d.connect(first.find_then_pin(), second.find_execute_pin())
    log("CloseWindows built")
    d.connect(node("HudShow", "K2Node_FunctionEntry_0").find_then_pin(), node("HudShow", "K2Node_CallFunction_0").find_execute_pin())
    d.connect(node("HudShow", "K2Node_CallFunction_0").find_then_pin(), node("HudShow", "K2Node_CallFunction_1").find_execute_pin())
    d.connect(node("HudShow", "K2Node_CallFunction_1").find_then_pin(), node("HudShow", "K2Node_VariableSet_0").find_execute_pin())
    log("HudShow hides panels again")
    ok = d.LIB.compile_blueprint(character)
    log("character compile " + str(ok))
    if not ok:
        raise RuntimeError("character did not compile, nothing saved")
    log("saved " + str(unreal.EditorLoadingAndSavingUtils.save_packages([character.get_outermost()], False)))


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())
