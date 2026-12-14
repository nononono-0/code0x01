import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
for name in ("ClueIds", "ClueBright", "DeckIds", "LastPhoto"):
    text = bp.get_member_variable_type(name).export_text()
    idx = text.find("ContainerType")
    print(name, text[idx:idx+40])
