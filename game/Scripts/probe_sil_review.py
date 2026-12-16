import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_sil_review.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LINES = []


def log(text):
    LINES.append(str(text))


def dump_in(node):
    log("NODE " + str(node.get_node_title()) + " " + str(node.get_name()))
    for pin in node.list_input_pins():
        linked = []
        for other in pin.list_connected_pins():
            linked.append(
                str(other.get_owning_node().get_node_title())
                + "/"
                + str(other.get_owning_node().get_name())
                + "."
                + str(other.get_pin_name())
            )
        log(
            "  in "
            + str(pin.get_pin_name())
            + " ="
            + str(pin.get_pin_value())
            + " <- "
            + ",".join(linked)
        )


def backward(node, guard=0):
    if node is None or guard > 18:
        return
    log("  <- " + str(node.get_node_title()) + " " + str(node.get_name()))
    exe = node.find_execute_pin()
    if not exe.is_valid():
        return
    sources = list(exe.list_connected_pins())
    if not sources:
        return
    backward(sources[0].get_owning_node(), guard + 1)


def main():
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "TryCapture")
    log("## back from SilDismiss")
    for node in editor.list_all_nodes():
        if "SilDismiss" in str(node.get_node_title()):
            backward(node)
            dump_in(node)
    log("## interesting nodes")
    for node in editor.list_all_nodes():
        title = str(node.get_node_title())
        if any(key in title for key in (
            "Capture", "LastPhoto", "Hidden", "Card", "Texture", "GetTargetId", "SilDismiss",
        )):
            dump_in(node)
    log("## SilRoll sets")
    roll = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SilRoll")
    for node in roll.list_all_nodes():
        title = str(node.get_node_title())
        if title.startswith("Set ") or "To " in title or "Random" in title or "Print" in title:
            dump_in(node)
    log("## SilTick compares")
    tick = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SilTick")
    for node in tick.list_all_nodes():
        title = str(node.get_node_title())
        if any(key in title for key in ("integer", "Integer", "float", "Float", "double", "Double", "<", ">", "Set Sil")):
            dump_in(node)
    log("## widget")
    for obj in unreal.ObjectIterator(unreal.Widget):
        path = str(obj.get_path_name())
        if "WBP_NoSignal" not in path or "WidgetTree" not in path:
            continue
        log(obj.get_class().get_name() + " " + path)
        try:
            text = obj.get_editor_property("text")
            log("  text " + str(text))
        except Exception:
            pass
        try:
            vis = obj.get_editor_property("visibility")
            log("  visibility " + str(vis))
        except Exception:
            pass
        slot = obj.slot
        if slot is not None:
            log("  slot " + slot.get_class().get_name())
            for prop in ("size", "horizontal_alignment", "vertical_alignment", "padding"):
                try:
                    log("  " + prop + " " + str(slot.get_editor_property(prop)))
                except Exception:
                    pass
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
