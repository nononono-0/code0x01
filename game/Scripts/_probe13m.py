import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CloseSheet")
for name in editor.list_available_nodes([]):
    text = str(name)
    low = text.lower()
    if "wbp" in low and ("получ" in low or "задать" in low or "get" in low):
        print(text)
