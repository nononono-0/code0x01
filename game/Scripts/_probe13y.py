import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "StartNight")
names = [
    "GamePhase", "bBoot", "bPauseLocked", "bPauseTune", "bHomeSaved",
    "BootStart", "PauseBegan", "SoundVolume", "MouseSens", "LookScale",
    "ClockLabel", "SheetMode", "HomeLocation", "HomeRotation",
    "BootWidget", "MenuWidget", "PauseWidget", "ReportWidget",
]
for name in names:
    node = editor.add_get_member_variable_node(name)
    pin = node.list_output_pins()[0]
    print(name, pin.get_pin_type_display_string())
    editor.remove_nodes([node])
print("--- lib ---")
for attr in dir(unreal.BlueprintEditorLibrary):
    if "member" in attr.lower() or "variable" in attr.lower() or "type" in attr.lower():
        print(attr)
