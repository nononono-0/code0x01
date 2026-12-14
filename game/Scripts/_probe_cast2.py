import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "EventGraph")
try:
    print(editor.cast())
except Exception as error:
    print(str(error)[:800])
