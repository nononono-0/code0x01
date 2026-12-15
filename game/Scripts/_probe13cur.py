import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "StartNight")
for name in editor.list_available_nodes([]):
    text = str(name)
    low = text.lower()
    if "mouse" in low or "курсор" in low or "cursor" in low:
        print(text)
