import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CloseSheet")
getter = None
for name in editor.list_available_nodes([]):
    if str(name).endswith("ПолучитьSldSound"):
        getter = str(name)
        break
print("GETTER", getter)
node = editor.create_node_from_name(getter, unreal.Vector2D(0, 0), [])
result = node.find_result_pin()
print("getter result", result.get_pin_name() if result.is_valid() else "invalid")
print("getter in", [str(p.get_pin_name()) for p in node.list_input_pins()])
print("getter out", [str(p.get_pin_name()) for p in node.list_output_pins()])
child = editor.add_call_function_node("/Script/UMG.PanelWidget.GetChildAt")
result = child.find_result_pin()
print("child result", result.get_pin_name() if result.is_valid() else "invalid")
print("child out", [str(p.get_pin_name()) for p in child.list_output_pins()])
parent = editor.add_call_function_node("/Script/UMG.Widget.GetParent")
result = parent.find_result_pin()
print("parent result", result.get_pin_name() if result.is_valid() else "invalid")
print("parent out", [str(p.get_pin_name()) for p in parent.list_output_pins()])
options = []
for name in editor.list_available_nodes([]):
    text = str(name)
    low = text.lower()
    if "cast" in low or "привед" in low:
        options.append(text)
        break
cast = editor.create_node_from_name(options[0], unreal.Vector2D(0, 0), [])
base = unreal.load_class(None, "/Script/CoreUObject.Object")
editor.retarget_node_class(cast, base, unreal.TextBlock.static_class())
print("cast in", [str(p.get_pin_name()) for p in cast.list_input_pins()])
print("cast out", [str(p.get_pin_name()) for p in cast.list_output_pins()])
editor.remove_nodes([node, child, parent, cast])
