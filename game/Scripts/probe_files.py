import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_files.log"
LINES = []


def log(text):
    LINES.append(str(text))


def main():
    package = "/Game/UI/WBP_Desktop"
    tree = unreal.load_object(None, package + ".WBP_Desktop:WidgetTree")
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() != tree:
            continue
        name = obj.get_name()
        if not (name.startswith("File") and name[4:].isdigit()) and not (name.startswith("File") and name.endswith("Text")):
            continue
        parts = []
        if isinstance(obj, unreal.Button):
            style = obj.get_editor_property("widget_style")
            parts.append("normal_pad=" + str(style.get_editor_property("normal_padding")))
            parts.append("bg=" + str(obj.get_editor_property("background_color")))
            parts.append("clip=" + str(obj.get_editor_property("clipping")))
        if obj.slot is not None:
            for prop in ("padding", "size", "horizontal_alignment", "vertical_alignment"):
                try:
                    parts.append("{0}={1}".format(prop, obj.slot.get_editor_property(prop)))
                except Exception:
                    pass
        if isinstance(obj, unreal.TextBlock):
            parts.append("size=" + str(obj.get_editor_property("font").get_editor_property("size")))
            parts.append("wrap=" + str(obj.get_editor_property("auto_wrap_text")))
        log("{0}: {1}".format(name, " | ".join(parts)))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(sorted(LINES)))


main()
