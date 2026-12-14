import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
path = "/Game/UI/WBP_Terminal"
w = unreal.EditorAssetLibrary.load_asset(path)
tree = d.widget_tree_at(w, path)
x = d.widget_named(tree, "StandLine")
x.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
print("collapsed StandLine")
print("compile", d.LIB.compile_blueprint(w))
print("saved", unreal.EditorLoadingAndSavingUtils.save_packages([w.get_outermost()], False))
