import unreal

NAMES = {
    "/Game/UI/WBP_Boot": ("TxtBios", "TxtLogo"),
    "/Game/UI/WBP_MainMenu": ("Sheet", "TxtTitle", "TxtBody", "LblSound", "LblMouse", "BtnYesText", "BtnNoText"),
    "/Game/UI/WBP_Pause": ("BoxKeys", "BoxTune"),
    "/Game/UI/WBP_Report": ("TxtTitleR", "TxtLineA", "TxtLineB", "TxtStats"),
}

for path, wanted in NAMES.items():
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() in wanted:
            found[obj.get_name()] = obj
    print("ASSET", asset.get_name(), "found", sorted(found))
    for name, obj in found.items():
        try:
            obj.set_editor_property("bIsVariable", True)
            print("  set", name)
        except Exception as error:
            print("  fail", name, str(error).splitlines()[0][:180])
    unreal.BlueprintEditorLibrary.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    print("  saved", asset.get_name())
