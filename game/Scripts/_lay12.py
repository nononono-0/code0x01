import unreal
w = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
tree = w.get_editor_property("widget_tree")
root = tree.get_editor_property("root_widget")
print("ROOT", root.get_name(), root.get_class().get_name())
for ch in root.get_all_children() if hasattr(root,"get_all_children") else []:
    pass
for name in ("Sky","Hill","Taskbar","StartButton","StandHint","DeskClick","IconTerm"):
    x = tree.find_widget(name)
    if x is None:
        print("NONE", name); continue
    s = x.slot
    try:
        print("W", name, s.get_class().get_name(), "anch", s.get_editor_property("layout_data"))
    except Exception as e:
        print("W", name, s.get_class().get_name(), str(e)[:80])
