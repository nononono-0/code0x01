import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
print("status", bp.get_editor_property("status"))
print("again", unreal.BlueprintEditorLibrary.compile_blueprint(bp))
print("status2", bp.get_editor_property("status"))
