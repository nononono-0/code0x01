import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "HintTick")

def nodes():
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        found = []
        editor.list_all_nodes(found)
        return list(found)

for node in nodes():
    title = str(node.get_node_title())
    if "Ответвление" in title or "Branch" in title:
        cond = node.find_condition_pin()
        src = cond.list_connected_pins()
        print("BRANCH", title)
        print(" cond from", [str(p.get_owning_node().get_node_title()) for p in src])
        then = node.find_then_pin()
        other = node.find_else_pin()
        print(" then", [str(p.get_owning_node().get_node_title()) for p in then.list_connected_pins()])
        print(" else", [str(p.get_owning_node().get_node_title()) for p in other.list_connected_pins()] if other.is_valid() else "no else")

paint = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "PaintBoot")
entry = paint.find_graph_entry_pin()
pin = entry
guard = 0
print("== PaintBoot")
while pin and pin.is_valid() and guard < 8:
    nxt = pin.list_connected_pins()
    print(" ", pin.get_owning_node().get_node_title(), pin.get_pin_name(), "->", len(nxt))
    if not nxt:
        break
    node = nxt[0].get_owning_node()
    print("   node", node.get_node_title(), "then valid", node.find_then_pin().is_valid())
    pin = node.find_then_pin()
    guard += 1
