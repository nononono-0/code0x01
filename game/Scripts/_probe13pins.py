import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "StartNight")
nodes = []
setter = editor.create_node_from_name("Класс|PlayerController|ЗадатьShowMouseCursor", unreal.Vector2D(0, 0), [])
nodes.append(setter)
print("CURSOR in", [str(p.get_pin_name()) for p in setter.list_input_pins()])
print("CURSOR out", [str(p.get_pin_name()) for p in setter.list_output_pins()])
for path in (
    "/Script/Engine.Controller.SetIgnoreMoveInput",
    "/Script/Engine.Controller.SetIgnoreLookInput",
    "/Script/Engine.Controller.ResetIgnoreMoveInput",
    "/Script/Engine.Controller.ResetIgnoreLookInput",
    "/Script/Engine.PlayerController.WasInputKeyJustPressed",
    "/Script/Engine.KismetSystemLibrary.QuitGame",
    "/Script/Engine.KismetSystemLibrary.K2_SetTimer",
    "/Script/Engine.KismetSystemLibrary.K2_ClearTimer",
    "/Script/UMG.WidgetBlueprintLibrary.SetInputMode_GameAndUIEx",
    "/Script/UMG.WidgetBlueprintLibrary.SetInputMode_GameOnly",
):
    node = editor.add_call_function_node(path)
    print(path, "MISSING" if node is None else "in " + str([str(p.get_pin_name()) for p in node.list_input_pins()]))
    if node is not None:
        nodes.append(node)
editor.remove_nodes(nodes)
