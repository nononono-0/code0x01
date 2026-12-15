import unreal
LIB = unreal.BlueprintEditorLibrary
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CloseSheet")
hits = []
for name in editor.list_available_nodes([]):
    text = str(name)
    low = text.lower()
    if "findwidget" in low or "widgetfromname" in low or "getwidget" in low or "txtbios" in low or "виджет" in low and "имя" in low:
        hits.append(text)
print("HITS", len(hits))
for line in hits[:40]:
    print(line)
