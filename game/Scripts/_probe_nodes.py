import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "EventGraph")
found = []
for item in editor.list_available_nodes([]):
    text = str(item)
    low = text.lower()
    if "textblock" in low or "text block" in low or "текстовый блок" in low:
        found.append(text)
print("COUNT", len(found))
for line in found[:40]:
    print(line)
