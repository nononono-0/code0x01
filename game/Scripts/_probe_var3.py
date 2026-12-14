import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
print([n for n in dir(bp) if "widget" in n.lower() or "var" in n.lower()])
tree = unreal.load_object(None, "/Game/UI/WBP_Desktop.WBP_Desktop:WidgetTree")
print("TREE", [n for n in dir(tree) if "var" in n.lower() or "widget" in n.lower()])
