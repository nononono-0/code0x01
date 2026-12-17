import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_term4.log"
LINES = []


def log(text):
    LINES.append(str(text))


def main():
    package = "/Game/UI/WBP_Terminal"
    asset = unreal.EditorAssetLibrary.load_asset(package)
    tree = unreal.load_object(None, package + ".WBP_Terminal:WidgetTree")
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() != tree:
            continue
        name = obj.get_name()
        if not name.startswith("Term") and name not in ("PanelBox", "VerticalBox_0"):
            continue
        log("== {0} {1} parent={2} slot={3}".format(obj.get_class().get_name(), name, obj.get_parent().get_name() if obj.get_parent() else None, obj.slot.get_class().get_name() if obj.slot else None))
        for prop in ("clipping", "visibility", "auto_wrap_text", "wrap_text_at", "width_override", "height_override", "min_desired_height", "max_desired_height", "min_desired_width", "max_desired_width", "justification"):
            try:
                log("   {0} = {1}".format(prop, obj.get_editor_property(prop)))
            except Exception:
                pass
        if obj.slot is not None:
            for prop in ("layout_data", "padding", "size", "horizontal_alignment", "vertical_alignment"):
                try:
                    log("   slot.{0} = {1}".format(prop, obj.slot.get_editor_property(prop)))
                except Exception:
                    pass
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
