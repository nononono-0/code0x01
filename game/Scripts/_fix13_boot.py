import unreal

CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CLASS = CHAR + ".BP_FirstPersonCharacter_C"
bp = unreal.EditorAssetLibrary.load_asset(CHAR)
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "HintTick")

def all_nodes():
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        found = []
        editor.list_all_nodes(found)
        return list(found)

entry = editor.find_graph_entry_pin()
first = entry.list_connected_pins()[0].get_owning_node()
if str(first.get_node_title()) == "PollShell":
    print("poll already leads HintTick")
else:
    entry.break_pin_links()
    poll = editor.add_call_function_node(CLASS + ":PollShell")
    if not entry.try_create_connection(poll.find_execute_pin()):
        raise RuntimeError("entry to poll failed")
    if not poll.find_then_pin().try_create_connection(first.find_execute_pin()):
        raise RuntimeError("poll to old chain failed")
    print("poll leads HintTick")

for node in all_nodes():
    if str(node.get_node_title()) != "PollDesk":
        continue
    then = node.find_then_pin()
    linked = then.list_connected_pins()
    if linked and str(linked[0].get_owning_node().get_node_title()) == "PollShell":
        orphan = linked[0].get_owning_node()
        then.break_pin_links()
        editor.remove_nodes([orphan])
        print("removed desk-only poll")

compiled = unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
print("compile", compiled)
