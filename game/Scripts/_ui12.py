import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
for name in ("WBP_DeskTabs", "WBP_Terminal", "WBP_PhotoPanel", "WBP_DeskStub", "WBP_DeskHint"):
    path = "/Game/UI/" + name
    w = unreal.EditorAssetLibrary.load_asset(path)
    if w is None:
        print("NOASSET", name); continue
    tree = d.widget_tree_at(w, path)
    print("ASSET", name)
    for o in d.objects_of(unreal.Widget):
        if o.get_outer() != tree:
            continue
        txt = ""
        try:
            txt = str(o.get_editor_property("text"))
        except Exception:
            pass
        lay = ""
        try:
            s = o.slot
            ld = s.get_editor_property("layout_data")
            off = ld.get_editor_property("offsets")
            an = ld.get_editor_property("anchors")
            lay = "anch({0:.1f},{1:.1f}-{2:.1f},{3:.1f}) off({4},{5},{6},{7})".format(an.minimum.x, an.minimum.y, an.maximum.x, an.maximum.y, off.left, off.top, off.right, off.bottom)
        except Exception:
            pass
        print("  W", o.get_name(), o.get_class().get_name(), txt[:40].replace("\n"," "), lay)
