import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
w = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
tree = d.widget_tree_at(w, d.DESKTOP_PATH)
place = d.widget_named(tree, "Place")
for cls, nm in ((unreal.Border, "ProbeBorder"), (unreal.CanvasPanel, "ProbeCanvas"), (unreal.RichTextBlock, "ProbeText")):
    o = unreal.new_object(cls, tree, nm)
    place.add_child(o)
    print("added", nm, o.get_class().get_name())
print("WinTerm class", d.widget_named(tree, "WinTerm").get_class().get_name())
print("compile", d.LIB.compile_blueprint(w))
unreal.EditorAssetLibrary.save_loaded_asset(w)
