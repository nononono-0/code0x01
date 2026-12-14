# Slice 12, step 12.4d: TabPhoto becomes the close cross (top right) and calls CloseWindows.
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import build_desktop_12_logic as L
import unreal

log = d.log
PATH = "/Game/UI/WBP_DeskTabs"


def node(name):
    found = unreal.load_object(None, "{0}.WBP_DeskTabs:OnTabPhoto.{1}".format(PATH, name))
    if found is None:
        raise RuntimeError("missing " + name)
    return found


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.4d\n")
    widget = unreal.EditorAssetLibrary.load_asset(PATH)
    tree = d.widget_tree_at(widget, PATH)
    old = d.widget_named(tree, "CloseBtn")
    if old is not None:
        old.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    tab = d.widget_named(tree, "TabPhoto")
    tab.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    tab.set_editor_property("background_color", unreal.LinearColor(0.75, 0.15, 0.15, 1.0))
    data = unreal.AnchorData()
    data.set_editor_property("anchors", d.anchors_pack(unreal.Vector2D(1.0, 0.0), unreal.Vector2D(1.0, 0.0)))
    data.set_editor_property("alignment", unreal.Vector2D(0.0, 0.0))
    data.set_editor_property("offsets", unreal.Margin(-64.0, 16.0, 48.0, 48.0))
    tab.slot.set_editor_property("layout_data", data)
    text = d.widget_named(tree, "TabPhotoText")
    try:
        text.set_editor_property("text", "X")
    except Exception as error:
        log("text via str failed " + str(error).splitlines()[0])
        text.set_editor_property("text", unreal.TextLibrary.conv_string_to_text("X") if hasattr(unreal, "TextLibrary") else "X")
    log("TabPhoto restyled as close cross")
    ok = d.LIB.compile_blueprint(widget)
    log("tabs compile " + str(ok))
    log("saved " + str(unreal.EditorLoadingAndSavingUtils.save_packages([widget.get_outermost()], False)))


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())


