import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "EventGraph")
cls = unreal.TextBlock.static_class()
try:
    node = editor.cast(cls)
    print("NODE", node, node.get_node_title() if hasattr(node, "get_node_title") else type(node))
except Exception as error:
    print("FAIL", str(error)[:500])
