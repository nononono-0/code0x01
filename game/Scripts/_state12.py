import unreal

LIB = unreal.BlueprintEditorLibrary
widget = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
print("WIDGET", widget)
if widget is not None:
    print("generated", widget.generated_class())
    tree = unreal.load_object(None, "/Game/UI/WBP_Desktop.WBP_Desktop:WidgetTree")
    names = sorted(o.get_name() for o in unreal.ObjectIterator(unreal.Widget) if o.get_outer() == tree)
    print("WIDGETS", len(names))
    print(names)

character = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
for name in ("EnterDesk", "ExitDesk", "ShowTerminal", "HideTerminal", "CommitCode", "TypeDigit", "EraseDigit", "ResetNight"):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, name)
    print("GRAPH", name, editor is not None)

imc = unreal.EditorAssetLibrary.load_asset("/Game/Input/IMC_Default")
data = imc.get_editor_property("default_key_mappings")
for mapping in data.get_editor_property("mappings"):
    action = mapping.get_editor_property("action")
    key = mapping.get_editor_property("key").get_editor_property("key_name")
    print("MAP", action.get_name() if action else None, key)
