import unreal
user = unreal.UserWidget.static_class()
tree = unreal.load_object(None, "/Script/UMG.WidgetTree")
print("tree class", tree)
for obj in unreal.ObjectIterator(unreal.Function):
    outer = obj.get_outer()
    if outer == user or (tree is not None and outer == tree):
        name = obj.get_name()
        if "idget" in name or "Name" in name or "Find" in name or "Root" in name:
            print(outer.get_name(), name)
