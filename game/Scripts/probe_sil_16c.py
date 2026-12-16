import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_sil16c.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LINES = []


def log(text):
    LINES.append(str(text))


def links(node):
    rows = []
    for pin in list(node.list_output_pins()):
        targets = []
        for other in pin.list_connected_pins():
            owner = other.get_owning_node()
            targets.append(str(other.get_pin_name()) + "@" + str(owner.get_node_title()))
        if targets:
            rows.append(str(pin.get_pin_name()) + " -> " + ", ".join(targets))
    return rows


def main():
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    for graph in ("SilApply", "TryCapture", "SilRoll", "ShowReport"):
        log("## " + graph)
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
        for node in editor.list_all_nodes():
            title = str(node.get_node_title())
            if graph == "SilApply" or any(key in title for key in (
                "LastPhoto", "GetTargetId", "SilDismiss", "Print", "For Each", "GetComponent",
                "Set GamePhase", "IsValid", "Branch", "Ответвление",
            )):
                wired = links(node)
                if wired or graph == "SilApply":
                    log(title)
                    for row in wired:
                        log("  " + row)
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
