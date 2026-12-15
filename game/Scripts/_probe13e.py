import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe13e.log"
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "TickNight")
lines = []
for node in editor.list_all_nodes():
    lines.append(node.get_name() + " | " + str(node.get_node_title()))
    for pin in list(node.list_input_pins()) + list(node.list_output_pins()):
        connected = []
        for other in pin.list_connected_pins():
            connected.append(str(other.get_owning_node().get_node_title()) + ":" + str(other.get_pin_name()))
        value = ""
        try:
            value = pin.get_default_as_string()
        except Exception:
            value = ""
        if connected or (value and value not in ("0", "0.0", "false", "")):
            lines.append("  {0} {1} = {2!r} <- {3}".format("out" if pin in node.list_output_pins() else "in", pin.get_pin_name(), value, ",".join(connected)))

editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SetupNight")
node = None
for item in editor.list_all_nodes():
    if item.get_name() == "K2Node_CallFunction_156":
        node = item
lines.append("==== defeat time sources")
if node:
    for pin in node.list_input_pins():
        connected = [str(o.get_owning_node().get_node_title()) + ":" + str(o.get_pin_name()) for o in pin.list_connected_pins()]
        if connected:
            lines.append(str(pin.get_pin_name()) + " <- " + ",".join(connected))

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("nodes", lines.count("==== defeat time sources"))
