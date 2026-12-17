import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_ui_fix.log"
LINES = []


def log(text):
    LINES.append(str(text))


def chain(widget, depth=0):
    if widget is None or depth > 8:
        return
    parent = widget.get_parent()
    slot = ""
    if widget.slot is not None:
        slot = widget.slot.get_class().get_name()
        try:
            data = widget.slot.get_editor_property("layout_data")
            anchors = data.get_editor_property("anchors")
            slot += " a={0}-{1}".format(anchors.minimum, anchors.maximum)
        except Exception:
            pass
    log("  " * depth + widget.get_class().get_name() + " " + widget.get_name() + " " + slot)
    chain(parent, depth + 1)


def main():
    bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
    names = [str(name) for name in unreal.BlueprintEditorLibrary.list_graph_names(bp)]
    log("graphs " + ", ".join(name for name in names if "After" in name or "Hint" in name or "Prompt" in name))
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "AfterLine")
    log("## AfterLine strings")
    if editor is None:
        log("no AfterLine")
    else:
        pass
    nodes = [] if editor is None else editor.list_all_nodes()
    for node in nodes:
        title = str(node.get_node_title())
        if "Literal" in title or "String" in title or "строк" in title.lower():
            for pin in node.list_input_pins():
                value = str(pin.get_pin_value())
                if value and "Точка" in value or "подтверж" in value or "пройд" in value:
                    log(title + " " + str(pin.get_pin_name()) + " = " + value)
    for path in (
        "/Game/UI/WBP_TermHint",
        "/Game/UI/WBP_Desktop",
        "/Game/UI/WBP_NoSignal",
        "/Game/UI/WBP_G00",
        "/Game/UI/WBP_TermAfter1",
    ):
        log("## " + path)
        asset = unreal.EditorAssetLibrary.load_asset(path)
        tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
        for obj in unreal.ObjectIterator(unreal.Widget):
            if obj.get_outer() != tree:
                continue
            name = obj.get_name()
            if path.endswith("WBP_Desktop") and name not in (
                "LogHost", "LogHostText", "FileList", "FileBody", "BodyArchive", "ReadWell", "BoxArchive", "File0",
            ):
                continue
            if path.endswith("WBP_G00") and name not in ("Line", "Place"):
                continue
            log(obj.get_class().get_name() + " " + name)
            if isinstance(obj, unreal.TextBlock):
                log("  text " + str(obj.get_editor_property("text")))
                font = obj.get_editor_property("font")
                face = font.get_editor_property("font_object")
                log("  font " + (face.get_name() if face else "none") + " size " + str(font.get_editor_property("size")))
            chain(obj)
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
