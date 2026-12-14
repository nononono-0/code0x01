# Slice 12, step 12.2b: Tick polls icon and close buttons.
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import build_desktop_12_logic as L
import unreal

log = d.log


def wire_poll(widget):
    lib = d.LIB
    node = lib.add_event_override(widget, "Tick", unreal.IntPoint(0, 0))
    if node is None:
        raise RuntimeError("Tick override missing")
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(widget, "EventGraph")
    called = d.self_call(editor, "DeskPoll")
    d.connect(node.find_then_pin(), called.find_execute_pin())
    log("Tick calls DeskPoll")


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.2b\n")
    widget = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
    editor = d.unreal.BlueprintGraphEditor.create_and_edit_function_graph(widget, "DeskPoll")
    chain = L.Chain(editor.find_graph_entry_pin())
    for key, _t, _x, _y, _w, _h in d.WINDOWS:
        chain = d.poll_button(editor, chain, "Icon" + key, "PIcon" + key, "Click" + key)
        chain = d.poll_button(editor, chain, "Close" + key, "PClose" + key, "Close" + key + "_0")
    log("DeskFrame built")
    log("compile A " + str(d.LIB.compile_blueprint(widget)))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    wire_poll(widget)
    log("compile B " + str(d.LIB.compile_blueprint(widget)))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    log("step 12.2b saved")


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())

