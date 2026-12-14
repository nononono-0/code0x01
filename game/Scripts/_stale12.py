import unreal
BP = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter.BP_FirstPersonCharacter"
for obj in unreal.ObjectIterator(unreal.K2Node_CallFunction):
    outer = obj.get_outer()
    if outer is None or outer.get_name() not in ("EnterDesk", "ExitDesk", "SetupDeskUi"):
        continue
    try:
        fn = str(obj.function_reference.member_name)
    except Exception:
        fn = "?"
    if fn in ("OpenDesktopUi", "CloseDesktopUi", "MakeDesktopUi"):
        print("  STALE", outer.get_name(), obj.get_name(), fn)
