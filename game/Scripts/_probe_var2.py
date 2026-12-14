import unreal
path = "/Game/UI/WBP_Desktop"
tree = unreal.load_object(None, path + ".WBP_Desktop:WidgetTree")
button = None
for obj in unreal.ObjectIterator(unreal.Widget):
    if obj.get_outer() == tree and obj.get_name() == "IconTerm":
        button = obj
        break
for name in ("bIsVariable", "is_variable", "IsVariable", "bExposed"):
    try:
        button.set_editor_property(name, True)
        print("SET", name)
    except Exception as error:
        print("FAIL", name, str(error).splitlines()[0])
print("CLASS", button.get_class().get_name())
