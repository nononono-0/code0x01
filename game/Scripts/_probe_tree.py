import unreal
path = "/Game/UI/WBP_Desktop"
tree = unreal.load_object(None, path + ".WBP_Desktop:WidgetTree")
target = None
for obj in unreal.ObjectIterator(unreal.Widget):
    if obj.get_outer() == tree and obj.get_name() == "Cloud2":
        target = obj
        break
print("before", target.get_name())
target.rename("RetiredCloud2")
print("after", target.get_name())
