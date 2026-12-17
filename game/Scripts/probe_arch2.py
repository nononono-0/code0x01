import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_arch2.log"
LINES = []


def main():
    bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "RefreshArchive")
    for node in editor.list_all_nodes():
        title = str(node.get_node_title()).replace("\n", " ")
        if title == "MakeLiteralInt":
            for pin in node.list_input_pins():
                LINES.append("RefreshArchive literal {0}={1}".format(pin.get_pin_name(), pin.get_pin_value()))
        if title == "integer > integer":
            for pin in node.list_input_pins():
                LINES.append("  gt {0}={1}".format(pin.get_pin_name(), pin.get_pin_value()))
    for name in [str(n) for n in unreal.BlueprintEditorLibrary.list_graph_names(bp)]:
        ed = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
        if ed is None:
            continue
        for node in ed.list_all_nodes():
            title = str(node.get_node_title()).replace("\n", " ")
            if title in ("Set ArchiveDepth", "RefreshArchive", "ShowLog", "ShowArchive"):
                LINES.append("{0} in {1}".format(title, name))
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "ShowLog")
    for pin in editor.find_graph_entry_pin().get_owning_node().list_output_pins():
        LINES.append("ShowLog out pin " + str(pin.get_pin_name()))
    for node in unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "PollArchive").list_all_nodes():
        if str(node.get_node_title()) == "ShowLog":
            for pin in node.list_input_pins():
                LINES.append("PollArchive ShowLog pin {0}={1}".format(pin.get_pin_name(), pin.get_pin_value()))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
