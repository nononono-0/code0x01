import unreal

CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CLASS = CHAR + ".BP_FirstPersonCharacter_C"
bp = unreal.EditorAssetLibrary.load_asset(CHAR)
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "StartNight")

def all_nodes():
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        found = []
        editor.list_all_nodes(found)
        return list(found)

apply = None
for node in all_nodes():
    title = str(node.get_node_title())
    if title == "ApplyCodeBuffer":
        apply = node
        break
if apply is None:
    raise RuntimeError("ApplyCodeBuffer missing")
then = apply.find_then_pin()
linked = then.list_connected_pins()
if linked and str(linked[0].get_owning_node().get_node_title()) == "HideTerminal":
    print("already hidden")
else:
    nxt = linked[0] if linked else None
    then.break_pin_links()
    hide = editor.add_call_function_node(CLASS + ":HideTerminal")
    if hide is None:
        raise RuntimeError("HideTerminal missing")
    if not then.try_create_connection(hide.find_execute_pin()):
        raise RuntimeError("apply to hide failed")
    if nxt is not None and not hide.find_then_pin().try_create_connection(nxt):
        raise RuntimeError("hide to next failed")
    print("hint hidden after night start")

compiled = unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
print("compile", compiled)
