import unreal

LOG = r"c:\cursor\code0x01\game\Saved\chain15.log"
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
lines = []


def nodes_of(editor):
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        found = []
        editor.list_all_nodes(found)
        return list(found)


def walk(graph, limit=200):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    entry = editor.find_graph_entry_pin()
    lines.append("== " + graph)
    seen = set()
    pin = entry
    for step in range(limit):
        node = pin.get_owning_node()
        key = node.get_name()
        title = str(node.get_node_title())
        lines.append("{0}: {1}".format(step, title))
        if key in seen:
            lines.append("loop")
            break
        seen.add(key)
        then = node.find_then_pin()
        if not then.is_valid():
            break
        nxt = list(then.list_connected_pins())
        if not nxt:
            break
        pin = nxt[0]
    lines.append("-- unreached creates")
    reached = seen
    for node in nodes_of(editor):
        title = str(node.get_node_title())
        if node.get_name() in reached:
            continue
        if "Create" in title or "виджет" in title or "Clear" in title or "For Each" in title:
            lines.append("orphan " + title)


for name in ("SetupTermExtras", "CollapseAfters", "StatusLine"):
    walk(name)
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
