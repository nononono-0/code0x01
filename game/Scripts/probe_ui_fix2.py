import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_ui_fix2.log"
LINES = []


def log(text):
    LINES.append(str(text))


def tree_of(package):
    asset = unreal.EditorAssetLibrary.load_asset(package)
    return unreal.load_object(None, "{0}.{1}:WidgetTree".format(package, asset.get_name()))


def named(tree, name):
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() == name:
            return obj
    return None


def anchors_of(widget):
    data = widget.slot.get_editor_property("layout_data")
    anchors = data.get_editor_property("anchors")
    return "{0} -> {1}".format(anchors.minimum, anchors.maximum)


def main():
    tree = tree_of("/Game/UI/WBP_NoSignal")
    text = named(tree, "SignalText")
    font = text.get_editor_property("font")
    face = font.get_editor_property("font_object")
    slot = text.slot
    log("signal font " + face.get_name() + " size " + str(font.get_editor_property("size")))
    log("signal align " + str(slot.get_editor_property("horizontal_alignment")) + " " + str(slot.get_editor_property("vertical_alignment")))
    log("signal justify " + str(text.get_editor_property("justification")))

    tree = tree_of("/Game/UI/WBP_TermHint")
    host = named(tree, "HintHost")
    log("hint " + anchors_of(host) + " clip " + str(host.get_editor_property("clipping")))
    hint = named(tree, "HintHostText")
    log("hint text valign " + str(hint.slot.get_editor_property("vertical_alignment")))

    tree = tree_of("/Game/UI/WBP_G00")
    log("g00 " + anchors_of(named(tree, "Line")))
    tree = tree_of("/Game/UI/WBP_G30")
    log("g30 " + anchors_of(named(tree, "Line")))

    tree = tree_of("/Game/UI/WBP_TermAfter1")
    line = named(tree, "Line")
    log("after1 " + str(line.get_editor_property("text")) + " " + anchors_of(line))
    tree = tree_of("/Game/UI/WBP_TermAfter9")
    log("after9 " + str(named(tree, "Line").get_editor_property("text")))

    tree = tree_of("/Game/UI/WBP_Desktop")
    body = named(tree, "FileBody")
    reading = named(tree, "LogHostText")
    font = reading.get_editor_property("font")
    log("filebody " + str(body.get_editor_property("visibility")))
    log("log size " + str(font.get_editor_property("size")) + " clip " + str(named(tree, "LogHost").get_editor_property("clipping")))
    log("log wrap " + str(reading.get_editor_property("auto_wrap_text")))

    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


if __name__ == "__main__":
    main()
