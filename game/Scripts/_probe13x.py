import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "StartNight")
get = editor.add_get_member_variable_node("HomeRotation")
loc = editor.add_get_member_variable_node("HomeLocation")
turn = editor.add_call_function_node("/Script/Engine.Actor.K2_SetActorRotation")
actor = editor.add_call_function_node("/Script/Engine.Actor.K2_GetActorRotation")
src = get.list_output_pins()[0]
dst = [p for p in turn.list_input_pins() if str(p.get_pin_name()) == "NewRotation"][0]
print("var", src.get_pin_type_display_string())
print("dst", dst.get_pin_type_display_string())
print("actor", actor.find_result_pin().get_pin_type_display_string())
print("loc", loc.list_output_pins()[0].get_pin_type_display_string())
print("json var", src.get_pin_type_as_json_schema())
print("json dst", dst.get_pin_type_as_json_schema())
kind = unreal.BlueprintEditorLibrary.get_basic_type_by_name("rotator")
print("basic", kind, type(kind))
editor.remove_nodes([get, loc, turn, actor])
