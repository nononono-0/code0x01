import unreal
asset = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Pause")
tree = unreal.load_object(None, "/Game/UI/WBP_Pause.WBP_Pause:WidgetTree")
anchor = None
for obj in unreal.ObjectIterator(unreal.Widget):
    if obj.get_outer() == tree and obj.get_name() == "BtnGo":
        anchor = obj
        break
node = anchor
for _ in range(6):
    parent = node.get_parent()
    print(node.get_name(), "->", None if parent is None else parent.get_name())
    if parent is None:
        break
    node = parent
print("CANVAS")
count = node.get_children_count()
for index in range(count):
    child = node.get_child_at(index)
    print(index, child.get_name(), child.get_class().get_name())
    try:
        inner = child.get_children_count()
    except Exception:
        inner = 0
    for sub in range(inner):
        kid = child.get_child_at(sub)
        print(" ", sub, kid.get_name(), kid.get_class().get_name())
