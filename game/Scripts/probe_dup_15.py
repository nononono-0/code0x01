import unreal

LOG = r"c:\cursor\code0x01\game\Saved\dup15.log"
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
lines = []
for graph in ("SetupTermExtras", "CollapseAfters", "StatusLine", "NightWin", "RaiseArchive"):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    titles = {}
    for node in editor.list_all_nodes():
        title = str(node.get_node_title())
        titles[title] = titles.get(title, 0) + 1
    lines.append("== " + graph + " " + str(len(list(editor.list_all_nodes()))))
    for title, count in sorted(titles.items()):
        if count > 1 or any(word in title for word in ("Clear", "Create", "ForEach", "кажд", "Add", "Visibility")):
            lines.append("  {0} x{1}".format(title, count))
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
