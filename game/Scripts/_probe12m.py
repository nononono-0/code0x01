import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
kind = bp.get_member_variable_type("LastPhotoId")
print([n for n in dir(kind) if not n.startswith("_")])
print("TEXT", kind.export_text() if hasattr(kind, "export_text") else "no")
