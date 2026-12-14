import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
w = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
tree = d.widget_tree_at(w, d.DESKTOP_PATH)
for n in ("IconGallery", "IconArchive"):
    x = d.widget_named(tree, n)
    x.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    print("collapsed", n)
print("compile", d.LIB.compile_blueprint(w))
print("saved", unreal.EditorLoadingAndSavingUtils.save_packages([w.get_outermost()], False))
