import unreal
LIB = unreal.BlueprintEditorLibrary
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "OpenSheet")
entry = editor.find_graph_entry_pin().get_owning_node()
names = [str(pin.get_pin_name()) for pin in entry.list_output_pins()]
print("inputs", names)
if "Mode1" not in names:
    editor.add_graph_input_parameter("Mode1", LIB.get_basic_type_by_name("int"))
    print("added Mode1")
print("compile", LIB.compile_blueprint(bp))
unreal.EditorAssetLibrary.save_loaded_asset(bp)
