import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
for name in ("LastPhotoId", "ClueIds", "ClueBright", "ClueContrast", "LastPhoto", "CodeBuffer", "StageIndex", "ErrorCount", "DeckIds"):
    kind = bp.get_member_variable_type(name)
    print(name, kind.get_editor_property("pin_category"), kind.get_editor_property("container_type"), getattr(kind, "pin_sub_category_object", None))
    try:
        print("  sub", kind.get_editor_property("pin_sub_category_object"))
    except Exception as error:
        print("  suberr", error)
