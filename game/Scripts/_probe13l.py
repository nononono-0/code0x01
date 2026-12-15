import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CloseSheet")
needles = ("sheet", "btnnight", "sldsound", "txtbios", "wbp_main", "wbp_boot")
hits = []
for name in editor.list_available_nodes([]):
    low = str(name).lower()
    if any(needle in low for needle in needles):
        hits.append(str(name))
print("HITS", len(hits))
for line in hits[:60]:
    print(line)
