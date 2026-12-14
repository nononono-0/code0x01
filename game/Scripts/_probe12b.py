import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
vars_ = bp.get_editor_property("new_variables")
for v in vars_:
    name = v.get_editor_property("var_name")
    print(str(name))
