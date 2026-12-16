import sys
import traceback

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG = r"c:\cursor\code0x01\game\Saved\stages15b.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LINES = []
MODES = (
    "exposure", "exposure", "spectrum", "exposure",
    "stencil", "spectrum", "degauss", "spectrum", "stencil",
    "degauss",
    "exposure", "exposure", "exposure", "exposure",
    "exposure", "exposure", "exposure", "exposure", "exposure",
)


def log(text):
    LINES.append(str(text))


try:
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "HintLine")
    for node in desk.all_nodes(editor):
        for pin in node.list_input_pins():
            try:
                value = str(pin.get_pin_value())
            except Exception:
                continue
            if value in ("4", "4.0"):
                log("pin {0} {1} = {2}".format(node.get_node_title(), pin.get_pin_name(), value))
                if pin.set_pin_value("99"):
                    log("raised cutoff")
    if "ClueMode" not in desk.member_names(bp):
        sample = editor.add_get_member_variable_node("ClueIds")
        kind = None
        for pin in sample.list_output_pins():
            getter = getattr(pin, "get_pin_type", None)
            if getter is not None:
                kind = getter()
                log("pin type from " + str(pin.get_pin_name()))
                break
        editor.remove_nodes([sample])
        if kind is None:
            log("no pin type")
        elif not unreal.BlueprintEditorLibrary.add_member_variable(bp, "ClueMode", kind):
            log("ClueMode rejected")
        else:
            log("ClueMode added")
    else:
        log("ClueMode exists")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    if "ClueMode" in desk.member_names(bp):
        cdo.set_editor_property("ClueMode", list(MODES))
        log("modes " + str(len(list(cdo.get_editor_property("ClueMode")))))
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    log("done")
except Exception:
    log(traceback.format_exc())

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(LINES))
