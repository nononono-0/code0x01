import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_sil16d.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LINES = []


def log(text):
    LINES.append(str(text))


def dump_inputs(node):
    log(str(node.get_node_title()))
    for pin in node.list_input_pins():
        linked = []
        for other in pin.list_connected_pins():
            linked.append(str(other.get_owning_node().get_node_title()) + "." + str(other.get_pin_name()))
        log("  " + str(pin.get_pin_name()) + " value=" + str(pin.get_pin_value()) + " from=" + ",".join(linked))


def main():
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    roll = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SilRoll")
    for node in roll.list_all_nodes():
        title = str(node.get_node_title())
        if "Print" in title or "Concat" in title or "Append" in title or "Random" in title:
            dump_inputs(node)
    report = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "ShowReport")
    for node in report.list_all_nodes():
        title = str(node.get_node_title())
        if title in ("Set GamePhase", "MakeLiteralInt"):
            dump_inputs(node)
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
