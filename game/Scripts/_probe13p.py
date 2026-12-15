import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CloseSheet")
paths = [
    "/Script/UMG.UserWidget.GetRootWidget",
    "/Script/UMG.PanelWidget.GetChildAt",
    "/Script/UMG.PanelWidget.GetChildrenCount",
    "/Script/UMG.Widget.GetParent",
    "/Script/UMG.Widget.SetVisibility",
    "/Script/UMG.TextBlock.SetText",
    "/Script/UMG.Button.IsPressed",
    "/Script/UMG.Slider.GetValue",
    "/Script/UMG.Slider.SetValue",
    "/Script/UMG.ProgressBar.SetPercent",
]
for path in paths:
    node = editor.add_call_function_node(path)
    print(path, "OK" if node is not None else "MISSING")
    if node is not None:
        print("  in", [str(pin.get_pin_name()) for pin in node.list_input_pins()])
        print("  out", [str(pin.get_pin_name()) for pin in node.list_output_pins()])
        editor.remove_nodes([node])

def walk(widget, depth):
    print("  " * depth + widget.get_name() + " " + widget.get_class().get_name())
    if isinstance(widget, unreal.PanelWidget):
        count = widget.get_children_count()
        for index in range(count):
            walk(widget.get_child_at(index), depth + 1)

for path in ("/Game/UI/WBP_Boot", "/Game/UI/WBP_MainMenu", "/Game/UI/WBP_Pause", "/Game/UI/WBP_Report"):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    print("TREE", asset.get_name())
    walk(tree.root_widget, 0)
