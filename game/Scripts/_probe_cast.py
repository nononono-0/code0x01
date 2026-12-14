import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "EventGraph")
print("\n".join(n for n in dir(editor) if "cast" in n.lower() or "node" in n.lower()))
