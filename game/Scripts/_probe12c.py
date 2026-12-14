import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
print([x for x in dir(bp) if "var" in x.lower() or "graph" in x.lower() or "func" in x.lower()])
lib = unreal.BlueprintEditorLibrary
print([x for x in dir(lib) if "var" in x.lower() or "graph" in x.lower()])
