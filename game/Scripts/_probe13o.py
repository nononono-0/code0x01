import unreal
widget = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_MainMenu")
tree = unreal.load_object(None, "/Game/UI/WBP_MainMenu.WBP_MainMenu:WidgetTree")
for obj in unreal.ObjectIterator(unreal.Widget):
    if obj.get_outer() != tree:
        continue
    if obj.get_name() not in ("TxtTitle", "Sheet", "BtnNight", "BoxTune"):
        continue
    print("OBJ", obj.get_name(), obj.get_class().get_name())
    for prop in ("bIsVariable", "is_variable", "IsVariable"):
        try:
            print(" ", prop, obj.get_editor_property(prop))
        except Exception as error:
            print(" ", prop, "ERR", str(error).splitlines()[0][:120])
