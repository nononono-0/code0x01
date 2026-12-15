import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "StartNight")
get = editor.add_get_member_variable_node("HomeRotation")
turn = editor.add_call_function_node("/Script/Engine.Actor.K2_SetActorRotation")
src = None
for pin in get.list_output_pins():
    src = pin
    print("SRC", pin.get_pin_name(), [attr for attr in dir(pin) if "type" in attr.lower() or "cat" in attr.lower()])
dst = None
for pin in turn.list_input_pins():
    if str(pin.get_pin_name()) == "NewRotation":
        dst = pin
        print("DST", pin.get_pin_name())
for pin in (src, dst):
    for attr in ("get_pin_type", "pin_type", "get_category"):
        if hasattr(pin, attr):
            try:
                print(attr, getattr(pin, attr)() if callable(getattr(pin, attr)) else getattr(pin, attr))
            except Exception as error:
                print(attr, "ERR", str(error).splitlines()[0][:160])
print("connect", src.try_create_connection(dst))
actor = editor.add_call_function_node("/Script/Engine.Actor.K2_GetActorRotation")
got = actor.find_result_pin()
print("actor out", got.get_pin_name(), "to var", got.try_create_connection(dst))
editor.remove_nodes([get, turn, actor])
