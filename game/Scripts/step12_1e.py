import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
w = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
tree = d.widget_tree_at(w, d.DESKTOP_PATH)
root = [o for o in d.objects_of(unreal.Widget) if o.get_outer() == tree and o.get_parent() is None][0]
print("ROOT", root.get_name(), root.get_class().get_name())
place = d.widget_named(tree, "Place")
print("PLACE parent", place.get_parent().get_name(), place.slot.get_class().get_name())
slot = place.slot
try:
    size = slot.get_editor_property("size")
    print("SIZE before", size)
    size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
    size.set_editor_property("value", 1.0)
    slot.set_editor_property("size", size)
    slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    slot.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
    print("SIZE after", slot.get_editor_property("size"))
except Exception as e:
    print("ERR", e)
ok = d.LIB.compile_blueprint(w) if hasattr(d.LIB, "compile_blueprint") else None
print("compile", ok)
unreal.EditorAssetLibrary.save_loaded_asset(w)
print("saved")
