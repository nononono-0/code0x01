import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe13c.log"
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
lines = []

def chain(graph_name, limit=40):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph_name)
    lines.append("==== chain " + graph_name)
    pin = editor.find_graph_entry_pin()
    guard = 0
    while pin and pin.is_valid() and guard < limit:
        nxts = pin.list_connected_pins()
        if not nxts:
            lines.append("end")
            break
        node = nxts[0].get_owning_node()
        lines.append("{0} | {1}".format(node.get_name(), node.get_node_title()))
        then = node.find_then_pin()
        if not then.is_valid():
            # branch: follow else if then empty
            lines.append("  no then")
            break
        pin = then
        guard += 1

for name in ("SetupNight", "ResetNight", "HintTick", "EnterDesk", "ExitDesk", "ClearViewfinder"):
    chain(name, 25)

editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "Aim")
lines.append("==== Aim pins of yaw")
for node in editor.list_all_nodes():
    if "Yaw" in str(node.get_node_title()) or "Pitch" in str(node.get_node_title()):
        lines.append(node.get_name() + " " + str(node.get_node_title()))
        for pin in node.list_input_pins():
            src = []
            for other in pin.list_connected_pins():
                src.append(str(other.get_owning_node().get_node_title()) + ":" + str(other.get_pin_name()))
            lines.append("  in {0} <- {1}".format(pin.get_pin_name(), ",".join(src)))

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("ok", len(lines))
