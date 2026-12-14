import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
for name in ("ClueIds", "ClueBright", "ClueContrast", "LastPhoto", "CodeBuffer", "StageIndex", "ErrorCount", "DeckIds", "bErrorOn", "ElapsedSeconds", "NightLengthSeconds"):
    kind = bp.get_member_variable_type(name)
    print(name, kind.export_text().split("PinValueType")[0])
