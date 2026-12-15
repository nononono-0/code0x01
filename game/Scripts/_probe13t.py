import unreal
asset = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Pause")
tree = unreal.load_object(None, "/Game/UI/WBP_Pause.WBP_Pause:WidgetTree")
anchor = None
for obj in unreal.ObjectIterator(unreal.Widget):
    if obj.get_outer() == tree and obj.get_name() == "BtnGo":
        anchor = obj
        break
box = anchor.get_parent().get_parent()
print("box", box.get_name(), box.get_class().get_name())
try:
    count = box.get_children_count()
    print("count", count)
    for index in range(count):
        child = box.get_child_at(index)
        print(index, child.get_name())
except Exception as error:
    print("ERR", error)
