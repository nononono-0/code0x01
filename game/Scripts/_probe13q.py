import unreal

def walk(widget, depth):
    print("  " * depth + widget.get_name() + " " + widget.get_class().get_name())
    children = widget.get_editor_property("slots") if False else None
    if hasattr(widget, "get_child_at"):
        try:
            count = widget.get_children_count()
        except Exception:
            return
        for index in range(count):
            walk(widget.get_child_at(index), depth + 1)

for path in ("/Game/UI/WBP_Boot", "/Game/UI/WBP_MainMenu", "/Game/UI/WBP_Pause", "/Game/UI/WBP_Report"):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    root = None
    for prop in ("RootWidget", "root_widget"):
        try:
            root = tree.get_editor_property(prop)
            print("ROOTPROP", prop, root)
            break
        except Exception as error:
            print("no", prop, str(error).splitlines()[0][:100])
    print("TREE", asset.get_name())
    if root is not None:
        walk(root, 0)
