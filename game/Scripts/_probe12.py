import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
names = []
for v in unreal.BlueprintEditorLibrary.get_blueprint_variable_names(bp) if hasattr(unreal.BlueprintEditorLibrary, "get_blueprint_variable_names") else []:
    names.append(str(v))
print("VARAPI", hasattr(unreal.BlueprintEditorLibrary, "get_blueprint_variable_names"))
# member variables via generated class
cls = bp.generated_class()
print("CLASS", cls.get_name())
for prop in cls.properties() if hasattr(cls, "properties") else []:
    print("P", prop.get_name())
print("done props method", hasattr(cls, "properties"))
