import unreal

def tree_of(path):
    widget = unreal.EditorAssetLibrary.load_asset(path)
    name = path.split("/")[-1]
    lookup = "{0}.{1}:WidgetTree".format(path, name)
    tree = unreal.find_object(None, lookup)
    if tree is None:
        tree = unreal.load_object(None, lookup)
    print("TREE", path, tree)
    names = []
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            names.append(obj.get_name() + ":" + obj.get_class().get_name())
    print(" ", len(names))
    for n in names:
        print(" ", n)

tree_of("/Game/UI/WBP_Terminal")
tree_of("/Game/UI/WBP_PhotoPanel")
tree_of("/Game/UI/WBP_DeskTabs")
