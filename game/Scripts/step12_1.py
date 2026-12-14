# Slice 12, step 12.1: hook the desktop widget into sit/stand and swap Q for Escape.
# The three functions MakeDesktopUi / OpenDesktopUi / CloseDesktopUi are written with write_graph_dsl.
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import importlib
import build_desktop_12 as d
import build_desktop_12_logic as L

importlib.reload(d)
importlib.reload(L)
import unreal

log = d.log
Chain = d.Chain


def splice(character, graph_name, func_name):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, graph_name)
    if d.graph_mentions(editor, func_name):
        log(graph_name + " already calls " + func_name)
        return
    Chain(d.tail_pin(editor)).to(d.call(editor, d.CHARACTER_CLASS + ":" + func_name))
    log(graph_name + " now calls " + func_name)


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.1\n")
    character = unreal.EditorAssetLibrary.load_asset(d.CHARACTER_PATH)
    splice(character, "SetupDeskUi", "MakeDesktopUi")
    splice(character, "EnterDesk", "OpenDesktopUi")
    splice(character, "ExitDesk", "CloseDesktopUi")
    ok = d.LIB.compile_blueprint(character)
    log("character compile " + str(ok))
    if not ok:
        raise RuntimeError("character did not compile, nothing saved")
    unreal.EditorAssetLibrary.save_loaded_asset(character)

    context = unreal.EditorAssetLibrary.load_asset(d.IMC_PATH)
    stand = unreal.EditorAssetLibrary.load_asset(d.ACTION_DIR + "/IA_Stand")
    L.drop_key(context, stand, "Q")
    L.ensure_key(context, stand, "Escape")
    unreal.EditorAssetLibrary.save_loaded_asset(context)
    log("step 12.1 saved")


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())
