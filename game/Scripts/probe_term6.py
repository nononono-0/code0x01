import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_term6.log"
LINES = []


def pin_info(pin):
    try:
        linked = [str(p.get_owning_node().get_node_title()).replace("\n", " ") for p in pin.list_connected_pins()]
    except Exception:
        linked = []
    return "{0}->{1}".format(pin.get_pin_name(), linked)


def main():
    bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
    for name in ("ShowTerminal", "HideTerminal", "HideDeskPanels", "ShowCodePanel", "CloseWindows"):
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
        nodes = list(editor.list_all_nodes())
        LINES.append("== {0}: {1} nodes".format(name, len(nodes)))
        for node in nodes[:30]:
            LINES.append("   " + str(node.get_node_title()).replace("\n", " "))
    # callers
    for name in [str(n) for n in unreal.BlueprintEditorLibrary.list_graph_names(bp)]:
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
        if editor is None:
            continue
        for node in editor.list_all_nodes():
            title = str(node.get_node_title()).replace("\n", " ")
            if title in ("ShowTerminal", "HideTerminal"):
                LINES.append("call {0} from {1}".format(title, name))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
