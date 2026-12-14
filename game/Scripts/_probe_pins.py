import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "EventGraph")
made = []
names = [
    "/Script/UMG.UserWidget.GetWidgetFromName",
    "/Script/UMG.TextBlock.SetText",
    "/Script/UMG.Image.SetBrushFromTexture",
    "/Script/UMG.PanelWidget.AddChild",
    "/Script/UMG.Widget.RemoveFromParent",
    "/Script/UMG.CanvasPanelSlot.SetPosition",
    "/Script/UMG.CanvasPanelSlot.SetZOrder",
    "/Script/UMG.WidgetLayoutLibrary.GetMousePositionOnViewport",
    "/Script/Engine.KismetMathLibrary.FTrunc",
    "/Script/Engine.KismetArrayLibrary.Array_Get",
    "/Script/Engine.KismetArrayLibrary.Array_Find",
]
for path in names:
    node = editor.add_call_function_node(path)
    print("FUNC", path, "OK" if node is not None else "MISSING")
    if node is None:
        continue
    made.append(node)
    pins = []
    for pin in node.get_all_pins():
        pins.append("{0}:{1}".format(pin.get_pin_name(), "in" if pin.is_input_pin() else "out"))
    print(" ", ", ".join(pins))
cast = editor.create_node_from_name("Утилиты|Casting|CastToTextBlock", unreal.Vector2D(0, 0), [])
made.append(cast)
print("CAST", cast.get_node_title())
for pin in cast.get_all_pins():
    print(" ", pin.get_pin_name(), "in" if pin.is_input_pin() else "out")
editor.remove_nodes(made)
