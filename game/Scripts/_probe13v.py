import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "StartNight")
for path in (
    "/Script/Engine.Actor.K2_SetActorRotation",
    "/Script/Engine.Actor.K2_SetActorLocation",
    "/Script/Engine.Controller.SetControlRotation",
):
    node = editor.add_call_function_node(path)
    print(path)
    if node is None:
        print("  MISSING")
        continue
    print("  in", [str(p.get_pin_name()) for p in node.list_input_pins()])
    editor.remove_nodes([node])
get = editor.add_get_member_variable_node("HomeRotation")
print("HomeRotation pins", [str(p.get_pin_name()) for p in get.list_output_pins()])
desc = unreal.BlueprintEditorLibrary.get_blueprint_variable_type(bp, "HomeRotation") if hasattr(unreal.BlueprintEditorLibrary, "get_blueprint_variable_type") else None
print("desc", desc)
editor.remove_nodes([get])
