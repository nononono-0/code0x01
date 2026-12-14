# Slice 12, step 12.1 repair: MakeDesktopUi had been spliced into the middle of SetupDeskUi.
# The misplaced call was deleted with delete_node; here the chain is rejoined and the call goes to the real tail.
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import importlib
import build_desktop_12 as d

importlib.reload(d)
import unreal

log = d.log
BP = d.CHARACTER_PATH + ".BP_FirstPersonCharacter"


def node(name):
    found = unreal.load_object(None, "{0}:SetupDeskUi.{1}".format(BP, name))
    if found is None:
        raise RuntimeError("missing node " + name)
    return found


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.1c\n")
    character = unreal.EditorAssetLibrary.load_asset(d.CHARACTER_PATH)
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "SetupDeskUi")
    d.connect(node("K2Node_CallFunction_41").find_then_pin(), node("K2Node_CallFunction_42").find_execute_pin())
    log("41 -> 42")
    maker = d.call(editor, d.CHARACTER_CLASS + ":MakeDesktopUi")
    d.connect(node("K2Node_CallFunction_104").find_then_pin(), maker.find_execute_pin())
    log("104 (SetupTermExtras) -> MakeDesktopUi")
    ok = d.LIB.compile_blueprint(character)
    log("character compile " + str(ok))
    if not ok:
        raise RuntimeError("character did not compile, nothing saved")
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("step 12.1c saved")


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())
