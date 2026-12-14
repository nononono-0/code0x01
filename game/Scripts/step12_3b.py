# Slice 12, step 12.3b: desktop as backdrop; icons call code/photo panels from the character.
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
        handle.write("\nstep 12.3b\n")
    character = unreal.EditorAssetLibrary.load_asset(d.CHARACTER_PATH)
    d.connect(node("HudShow", "K2Node_FunctionEntry_0").find_then_pin(),
              node("HudShow", "K2Node_VariableSet_0").find_execute_pin())
    log("HudShow: entry -> set visibility")
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "PollDesk")
    first = editor.add_branch_node()
    second = editor.add_branch_node()
    d.connect(d.result_pin(node("PollDesk", "K2Node_CallFunction_0")), first.find_condition_pin())
    d.connect(d.result_pin(node("PollDesk", "K2Node_CallFunction_1")), second.find_condition_pin())
    d.connect(node("PollDesk", "K2Node_FunctionEntry_0").find_then_pin(), first.find_execute_pin())
    d.connect(first.find_then_pin(), node("PollDesk", "K2Node_CallFunction_2").find_execute_pin())
    d.connect(first.find_else_pin(), second.find_execute_pin())
    d.connect(second.find_then_pin(), node("PollDesk", "K2Node_CallFunction_3").find_execute_pin())
    log("PollDesk wired")
    zorder = d.pin_named(node("HudMake", "K2Node_CallFunction_1"), "ZOrder")
    log("zorder set " + str(zorder.set_pin_value("-5")))
    enter = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EnterDesk")
    shown = d.call(enter, d.CHARACTER_CLASS + ":HudShow")
    d.connect(node("EnterDesk", "K2Node_CallFunction_10").find_then_pin(), shown.find_execute_pin())
    log("EnterDesk: ShowCodePanel -> HudShow")
    tick = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "HintTick")
    poll = d.call(tick, d.CHARACTER_CLASS + ":PollDesk")
    d.connect(node("HintTick", "K2Node_VariableSet_1").find_then_pin(), poll.find_execute_pin())
    log("HintTick: -> PollDesk")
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
