# Archive reader font: long TUTORIAL.txt must fit. Shrinks LogHostText.
import traceback

import unreal

LOG = r"c:\cursor\code0x01\game\Saved\tweak_arch19.log"
PATH = "/Game/UI/WBP_Desktop"
NEW_SIZE = 30


def log(text):
    with open(LOG, "a", encoding="utf-8") as handle:
        handle.write(str(text) + "\n")


def main():
    asset = unreal.EditorAssetLibrary.load_asset(PATH)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(PATH, asset.get_name()))
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() == "LogHostText":
            info = obj.get_editor_property("font")
            log("old size " + str(info.get_editor_property("size")))
            info.set_editor_property("size", NEW_SIZE)
            obj.set_editor_property("font", info)
            log("new size " + str(NEW_SIZE))
    ok = unreal.BlueprintEditorLibrary.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("compiled " + str(ok))


open(LOG, "w", encoding="utf-8").close()
try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
