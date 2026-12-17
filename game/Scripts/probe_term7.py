import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_term7.log"
LINES = []


def main():
    bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
    names = [str(n) for n in unreal.BlueprintEditorLibrary.list_graph_names(bp)]
    LINES.append("graphs: " + ", ".join(names))
    for name in names:
        if not (name.startswith(("Open", "Close", "Min", "Focus", "Show", "Hide")) or "Term" in name or name == "EventGraph"):
            continue
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
        if editor is None:
            continue
        nodes = list(editor.list_all_nodes())
        LINES.append("== {0}: {1}".format(name, len(nodes)))
        for node in nodes[:45]:
            LINES.append("   " + str(node.get_node_title()).replace("\n", " "))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
