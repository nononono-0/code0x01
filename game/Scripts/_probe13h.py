import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CloseSheet")
hits = []
for name in editor.list_available_nodes([]):
    text = str(name)
    low = text.lower()
    if "find widget" in low or "from name" in low or "по имени" in low or "widgettree" in low or "дерево видж" in low:
        hits.append(text)
print("HITS", len(hits))
for line in hits[:50]:
    print(line)
