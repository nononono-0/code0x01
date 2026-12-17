import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_term3.log"
LINES = []


def log(text):
    LINES.append(str(text))


def main():
    paths = unreal.EditorAssetLibrary.list_assets("/Game/UI", recursive=False, include_folder=False)
    for raw in paths:
        package = str(raw).split(".")[0]
        short = package.rsplit("/", 1)[-1]
        if not (short.startswith("WBP_Term") or short == "WBP_Terminal" or short in ("WBP_G00", "WBP_Report", "WBP_Desktop")):
            continue
        asset = unreal.EditorAssetLibrary.load_asset(package)
        tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(package, asset.get_name()))
        log("## " + short)
        for obj in unreal.ObjectIterator(unreal.Widget):
            if obj.get_outer() != tree:
                continue
            name = obj.get_name()
            if short == "WBP_Desktop" and not (name.startswith("Term") or name.startswith("File") or name.startswith("Log")):
                continue
            extra = ""
            if isinstance(obj, unreal.TextBlock):
                font = obj.get_editor_property("font")
                extra = " text=[{0}] size={1}".format(str(obj.get_editor_property("text"))[:40], font.get_editor_property("size"))
            anchors = ""
            if obj.slot is not None:
                try:
                    data = obj.slot.get_editor_property("layout_data")
                    a = data.get_editor_property("anchors")
                    anchors = " a=({0:.2f},{1:.2f})-({2:.2f},{3:.2f})".format(a.minimum.x, a.minimum.y, a.maximum.x, a.maximum.y)
                except Exception:
                    pass
            log("{0} {1} vis={2}{3}{4}".format(obj.get_class().get_name(), name, obj.get_editor_property("visibility"), extra, anchors))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
