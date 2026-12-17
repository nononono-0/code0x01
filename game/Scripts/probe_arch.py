import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_arch.log"
LINES = []


def pins(node):
    out = []
    for pin in node.list_input_pins():
        try:
            linked = [str(p.get_owning_node().get_node_title()).replace("\n", " ") for p in pin.list_connected_pins()]
        except Exception:
            linked = []
        out.append("{0}={1}{2}".format(pin.get_pin_name(), str(pin.get_pin_value())[:30], linked if linked else ""))
    return "; ".join(out)


def main():
    bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
    for name in ("RefreshArchive", "ShowLog", "PollArchive", "ShowArchive", "HideArchive", "RaiseArchive"):
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
        nodes = list(editor.list_all_nodes())
        LINES.append("== {0}: {1}".format(name, len(nodes)))
        for node in nodes[:60]:
            LINES.append("   " + str(node.get_node_title()).replace("\n", " "))
    LINES.append("members:")
    for name in ("ArchiveDepth", "ArchiveSeen", "ArchiveLog", "CorrectCount"):
        LINES.append(name)
    tree = unreal.load_object(None, "/Game/UI/WBP_Desktop.WBP_Desktop:WidgetTree")
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and ("Archive" in obj.get_name() or "Icon" in obj.get_name() or "Arch" in obj.get_name()):
            parent = obj.get_parent().get_name() if obj.get_parent() else None
            LINES.append("w {0} {1} parent={2} vis={3}".format(obj.get_class().get_name(), obj.get_name(), parent, obj.get_editor_property("visibility")))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
