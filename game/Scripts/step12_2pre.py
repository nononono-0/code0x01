import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
w = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
tree = d.widget_tree_at(w, d.DESKTOP_PATH)
names = ["WinTerm","WinGallery","WinEditor","WinArchive","StartMenu","StatusText","HintText","CodeText","AfterText","CmdText","ReplyText","ClockText","DevelopText","FileBody","StandHint"]
for n in names:
    x = d.widget_named(tree, n)
    if x is None:
        print("MISSING", n); continue
    print(d.set_prop(x, ("bIsVariable","b_is_variable","is_variable"), True))
    print("VAR", n)
print("compile", d.LIB.compile_blueprint(w))
unreal.EditorAssetLibrary.save_loaded_asset(w)

