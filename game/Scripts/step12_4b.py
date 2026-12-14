import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
path = "/Game/UI/WBP_DeskTabs"
w = unreal.EditorAssetLibrary.load_asset(path)
tree = d.widget_tree_at(w, path)
place = d.widget_named(tree, "Place")
for n in ("TabCode", "TabPhoto"):
    d.widget_named(tree, n).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
print("tabs collapsed")
try:
    slot = place.slot
    size = slot.get_editor_property("size")
    print("place size before", size)
except Exception as e:
    print("slot info", e)
btn = d.make_button(tree, "CloseBtn", "X", 22, (0.75, 0.15, 0.15, 1.0))
d.place(place.add_child(btn), d.anchors_pack(unreal.Vector2D(1.0, 0.0), unreal.Vector2D(1.0, 0.0)), -64, 16, 48, 48, 50)
print("close button added")
print("compile", d.LIB.compile_blueprint(w))
print("saved", unreal.EditorLoadingAndSavingUtils.save_packages([w.get_outermost()], False))
