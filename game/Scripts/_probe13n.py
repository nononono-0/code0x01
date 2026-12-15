import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CloseSheet")
for name in editor.list_available_nodes([]):
    text = str(name)
    low = text.lower()
    if "wbpboot" in low or "wbpmain" in low or "wbppause" in low or "wbpreport" in low or "wbp_boot" in low or "wbp_main" in low:
        print(text)
