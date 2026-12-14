import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
w = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
tree = d.widget_tree_at(w, d.DESKTOP_PATH)
b = d.widget_named(tree, "ProbeBorder")
print("RES1", d.set_prop(b, "bIsVariable", True))
btn = unreal.new_object(unreal.Button, tree, "ProbeButton")
print("RES2", d.set_prop(btn, "bIsVariable", True))
for nm in ("is_variable", "b_is_variable", "bIsVariable"):
    try:
        print("TRY", nm, btn.get_editor_property(nm))
    except Exception as e:
        print("TRYERR", nm, str(e)[:60])
