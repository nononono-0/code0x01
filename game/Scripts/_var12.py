import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
w = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
tree = d.widget_tree_at(w, d.DESKTOP_PATH)
x = d.widget_named(tree, "WinTerm")
print("DIR", [a for a in dir(x) if "var" in a.lower()])
b = d.widget_named(tree, "IconTerm")
print("BDIR", [a for a in dir(b) if "var" in a.lower()])
print("BVAL", b.get_editor_property("is_variable") if hasattr(b,"x") else "n/a")
print("LIBS", [a for a in dir(unreal) if "Widget" in a and ("Lib" in a or "Edit" in a)][:30])
