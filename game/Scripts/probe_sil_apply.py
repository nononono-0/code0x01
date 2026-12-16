import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_sil_apply.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LINES = []


def log(text):
    LINES.append(str(text))


def main():
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SilApply")
    for node in editor.list_all_nodes():
        outs = []
        for pin in node.list_output_pins():
            targets = []
            for other in pin.list_connected_pins():
                targets.append(str(other.get_pin_name()) + "@" + str(other.get_owning_node().get_node_title()))
            if targets:
                outs.append(str(pin.get_pin_name()) + " -> " + ", ".join(targets))
        if outs:
            log(str(node.get_node_title()))
            for row in outs:
                log("  " + row)
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
