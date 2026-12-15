import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
print("status attrs")
for attr in dir(bp):
    if "status" in attr.lower() or "compil" in attr.lower() or "error" in attr.lower():
        print(" ", attr)
print("lib")
for attr in dir(unreal.BlueprintEditorLibrary):
    if "compil" in attr.lower() or "status" in attr.lower() or "message" in attr.lower():
        print(" ", attr)
