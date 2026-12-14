import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "EventGraph")
paths = [
    "/Script/UMG.EditableText.SetText",
    "/Script/UMG.RichTextBlock.SetText",
    "/Script/Engine.KismetMathLibrary.FTrunc",
    "/Script/Engine.KismetMathLibrary.FTrunc64",
    "/Script/Engine.KismetMathLibrary.FMin",
    "/Script/Engine.KismetMathLibrary.Min",
    "/Script/Engine.KismetMathLibrary.Divide_DoubleDouble",
    "/Script/Engine.KismetMathLibrary.Multiply_DoubleDouble",
    "/Script/Engine.KismetMathLibrary.Percent_IntInt",
    "/Script/Engine.KismetMathLibrary.Conv_IntToString",
    "/Script/Engine.KismetStringLibrary.Conv_IntToString",
    "/Script/Engine.KismetStringLibrary.Concat_StrStr",
    "/Script/Engine.KismetArrayLibrary.Array_Get",
    "/Script/Engine.KismetArrayLibrary.Array_Length",
    "/Script/Engine.KismetSystemLibrary.IsValid",
    "/Script/UMG.WidgetBlueprintLibrary.Create",
    "/Script/Engine.GameplayStatics.GetPlayerController",
    "/Script/Engine.Pawn.GetController",
    "/Script/UMG.Image.SetBrushFromTexture",
    "/Script/UMG.Slider.GetValue",
    "/Script/Engine.KismetMathLibrary.Abs",
    "/Script/Engine.KismetMathLibrary.Abs_Double",
    "/Script/Engine.KismetMathLibrary.LessEqual_DoubleDouble",
    "/Script/UMG.Widget.RemoveFromParent",
    "/Script/UMG.PanelWidget.AddChild",
    "/Script/UMG.WidgetSwitcher.AddChild",
    "/Script/UMG.WidgetSwitcher.SetActiveWidgetIndex",
]
made = []
for path in paths:
    node = editor.add_call_function_node(path)
    print(("OK " if node is not None else "NO ") + path)
    if node is not None:
        made.append(node)
if made:
    editor.remove_nodes(made)
