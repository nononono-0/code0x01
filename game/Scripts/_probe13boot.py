import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")

def nodes(editor):
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        found = []
        editor.list_all_nodes(found)
        return list(found)

def dump_exec(editor, label):
    print("==", label)
    entry = editor.find_graph_entry_pin()
    pin = entry
    guard = 0
    while pin and pin.is_valid() and guard < 12:
        nxt = pin.list_connected_pins()
        print(" ", pin.get_owning_node().get_node_title(), "->", pin.get_pin_name(), "links", len(nxt))
        if not nxt:
            break
        node = nxt[0].get_owning_node()
        pin = node.find_then_pin()
        guard += 1

hint = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "HintTick")
dump_exec(hint, "HintTick")
for node in nodes(hint):
    title = str(node.get_node_title())
    if "Poll" in title or "Shell" in title or "Desk" in title:
        print(" node", title)
        then = node.find_then_pin()
        if then.is_valid():
            print("  then links", [str(p.get_owning_node().get_node_title()) for p in then.list_connected_pins()])

paint = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "PaintBoot")
print("== PaintBoot time")
for node in nodes(paint):
    title = str(node.get_node_title())
    if "Game Time" in title or "GetGameTime" in title or "время" in title.lower() or "Time in" in title or "секунд" in title.lower():
        print(" time node", title)
        for pin in node.list_input_pins():
            links = pin.list_connected_pins()
            print("  in", pin.get_pin_name(), "links", len(links), "value", pin.get_pin_value())
