import unreal

def walk(widget, depth):
    print("  " * depth + str(widget.get_name()) + " " + widget.get_class().get_name())
    try:
        count = widget.get_children_count()
    except Exception:
        return
    for index in range(count):
        walk(widget.get_child_at(index), depth + 1)

for path in ("/Game/UI/WBP_Boot", "/Game/UI/WBP_MainMenu", "/Game/UI/WBP_Pause", "/Game/UI/WBP_Report"):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    anchor = None
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() in ("BarBoot", "BtnNight", "BtnGo", "BtnAgain"):
            anchor = obj
            break
    print("TREE", asset.get_name(), "anchor", None if anchor is None else anchor.get_name())
    if anchor is None:
        continue
    parent = anchor.get_parent()
    print(" parent", parent.get_name(), parent.get_class().get_name())
    walk(parent, 1)
