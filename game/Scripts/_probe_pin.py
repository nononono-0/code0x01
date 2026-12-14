import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_PhotoPanel")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SliderBright")
node = editor.add_call_function_node("/Script/UMG.Slider.GetValue")
print("pins", [p.get_pin_name() for p in node.list_input_pins()])
try:
    found = node.find_input_pin("self")
    print("self", found.is_valid())
except Exception as error:
    print("self fail", error)
getter = editor.add_get_member_variable_node("BrightnessSlider")
print("getter", getter.get_class().get_name())
try:
    print("getter pins", [p.get_pin_name() for p in getter.list_output_pins()])
except Exception as error:
    print("getter list fail", error)
try:
    print("result", getter.find_result_pin().is_valid(), getter.find_result_pin().get_pin_name())
except Exception as error:
    print("result fail", error)
editor.remove_nodes([node, getter])
