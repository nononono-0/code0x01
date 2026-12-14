import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "EventGraph")
print("\n".join(n for n in dir(editor) if "param" in n.lower() or "return" in n.lower() or "output" in n.lower()))
