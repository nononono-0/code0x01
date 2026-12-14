import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "EventGraph")
found = []
for item in editor.list_available_nodes([]):
    text = str(item)
    low = text.lower()
    if "findwidget" in low or "найтивиджет" in low or "widgettree" in low or "дерево видж" in low:
        found.append(text)
print("COUNT", len(found))
for line in found[:40]:
    print(line)
for path in (
    "/Script/UMG.WidgetTree.FindWidget",
    "/Script/UMG.UserWidget.GetRootWidget",
    "/Script/UMG.WidgetBlueprintLibrary.GetAllWidgetsOfClass",
):
    node = editor.add_call_function_node(path)
    print(path, "OK" if node is not None else "NO")
    if node is not None:
        editor.remove_nodes([node])
