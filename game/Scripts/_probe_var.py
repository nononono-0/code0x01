import unreal
path = "/Game/UI/WBP_Desktop"
widget = unreal.EditorAssetLibrary.load_asset(path)
lookup = path + ".WBP_Desktop:WidgetTree"
tree = unreal.load_object(None, lookup)
button = None
for obj in unreal.ObjectIterator(unreal.Widget):
    if obj.get_outer() == tree and obj.get_name() == "IconTerm":
        button = obj
        break
print("BUTTON", button)
names = [n for n in dir(button) if "var" in n.lower() or "name" in n.lower()]
print(names)
