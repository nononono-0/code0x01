import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_term5.log"
LINES = []


def main():
    bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
    names = [str(n) for n in unreal.BlueprintEditorLibrary.list_graph_names(bp)]
    LINES.append("graphs: " + ", ".join(names))
    for name in ("SetTermOpen", "TypeDigit", "EraseDigit", "CommitCode"):
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
        if editor is None:
            LINES.append("== missing " + name)
            continue
        nodes = list(editor.list_all_nodes())
        LINES.append("== {0}: {1} nodes".format(name, len(nodes)))
        for node in nodes[:40]:
            LINES.append("   " + str(node.get_node_title()).replace("\n", " "))


main()
with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(LINES))
