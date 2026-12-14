import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
names = bp.list_member_variable_names()
for name in names:
    kind = bp.get_member_variable_type(name)
    print(str(name), str(kind))
