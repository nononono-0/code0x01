# Slice 12, step 12.2c: double-click logic that compares BEFORE storing, new poll function.
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import build_desktop_12_logic as L
import unreal

log = d.log
connect = d.connect
pin_named = d.pin_named


def build_dbl(widget, key):
    editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(widget, "Dbl" + key)
    chain = L.Chain(editor.find_graph_entry_pin())
    now = d.call(editor, "/Script/Engine.KismetSystemLibrary.GetGameTimeInSeconds")
    L.bind_world(editor, now)
    same = d.call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    connect(d.get_var(editor, "LastIcon"), pin_named(same, "A"))
    connect(d.literal_string(editor, key), pin_named(same, "B"))
    gap = d.call(editor, "/Script/Engine.KismetMathLibrary.Subtract_DoubleDouble")
    connect(d.result_pin(now), pin_named(gap, "A"))
    connect(d.get_var(editor, "LastClickTime"), pin_named(gap, "B"))
    recent = d.call(editor, "/Script/Engine.KismetMathLibrary.Less_DoubleDouble")
    connect(d.result_pin(gap), pin_named(recent, "A"))
    lit = d.call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralDouble")
    d.set_value(lit, "Value", "0.4")
    connect(d.result_pin(lit), pin_named(recent, "B"))
    both = d.bool_and(editor, d.result_pin(same), d.result_pin(recent))
    flag = editor.add_set_member_variable_node("bDbl")
    connect(both, pin_named(flag, "bDbl"))
    stored_name = editor.add_set_member_variable_node("LastIcon")
    connect(d.literal_string(editor, key), pin_named(stored_name, "LastIcon"))
    stored_time = editor.add_set_member_variable_node("LastClickTime")
    connect(d.result_pin(now), pin_named(stored_time, "LastClickTime"))
    branch = editor.add_branch_node()
    connect(d.get_var(editor, "bDbl"), branch.find_condition_pin())
    chain.to(flag)
    chain.to(stored_name)
    chain.to(stored_time)
    chain.to(branch)
    opened = d.self_call(editor, "Open" + key)
    connect(branch.find_then_pin(), opened.find_execute_pin())
    log("Dbl" + key)


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.2c\n")
    widget = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
    d.ensure_member(widget, "bDbl", d.basic("bool"))
    for key, _t, _x, _y, _w, _h in d.WINDOWS:
        build_dbl(widget, key)
    log("compile A " + str(d.LIB.compile_blueprint(widget)))
    editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(widget, "DeskPoll2")
    chain = L.Chain(editor.find_graph_entry_pin())
    for key, _t, _x, _y, _w, _h in d.WINDOWS:
        chain = d.poll_button(editor, chain, "Icon" + key, "PIcon" + key, "Dbl" + key)
        chain = d.poll_button(editor, chain, "Close" + key, "PClose" + key, "Close" + key + "_0")
    tick = None
    for node in unreal.ObjectIterator(unreal.K2Node_Event):
        outer = node.get_outer()
        if outer is not None and outer.get_name() == "EventGraph" and "Tick" in str(node.get_node_title()):
            tick = node
    if tick is None:
        raise RuntimeError("no Tick event")
    graph = unreal.BlueprintGraphEditor.get_graph_editor_by_name(widget, "EventGraph")
    called = d.self_call(graph, "DeskPoll2")
    connect(tick.find_then_pin(), called.find_execute_pin())
    log("compile B " + str(d.LIB.compile_blueprint(widget)))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    log("step 12.2c saved")


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())
