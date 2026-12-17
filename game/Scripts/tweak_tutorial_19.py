# Bigger type and window for WBP_Tutorial (edits the existing asset in place).
import traceback

import unreal

LOG = r"c:\cursor\code0x01\game\Saved\tweak19.log"
PATH = "/Game/UI/WBP_Tutorial"


def log(text):
    with open(LOG, "a", encoding="utf-8") as handle:
        handle.write(str(text) + "\n")


def main():
    asset = unreal.EditorAssetLibrary.load_asset(PATH)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(PATH, asset.get_name()))
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[obj.get_name()] = obj
    sizes = {"TutTitle": 38, "BtnTutCloseText": 28, "TxtTutBody": 30}
    for name, size in sizes.items():
        block = found[name]
        info = block.get_editor_property("font")
        info.set_editor_property("size", size)
        block.set_editor_property("font", info)
        log("size {0} {1}".format(name, size))
    window = found["TutWin"]
    data = window.slot.get_editor_property("layout_data")
    anchors = data.get_editor_property("anchors")
    anchors.set_editor_property("minimum", unreal.Vector2D(0.12, 0.08))
    anchors.set_editor_property("maximum", unreal.Vector2D(0.88, 0.92))
    data.set_editor_property("anchors", anchors)
    window.slot.set_editor_property("layout_data", data)
    window.set_editor_property("padding", unreal.Margin(28, 16, 28, 22))
    ok = unreal.BlueprintEditorLibrary.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("compiled " + str(ok))


open(LOG, "w", encoding="utf-8").close()
try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
