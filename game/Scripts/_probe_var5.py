import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_PhotoPanel")
for name in (
    "widget_variable_name_to_guid",
    "WidgetVariableNameToGuid",
    "bindings",
    "named_slots",
):
    try:
        value = bp.get_editor_property(name)
        print("OK", name, value)
    except Exception as error:
        print("NO", name, str(error).splitlines()[0][:180])
