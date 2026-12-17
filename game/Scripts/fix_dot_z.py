import unreal

LOG = r"c:\cursor\code0x01\game\Saved\fix_dot_z.log"
LINES = []


def main():
    package = "/Game/UI/WBP_Desktop"
    asset = unreal.EditorAssetLibrary.load_asset(package)
    tree = unreal.load_object(None, package + ".WBP_Desktop:WidgetTree")
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[obj.get_name()] = obj
    for name in ("IconArchive", "IconTerm", "IconEditor", "WinArchive", "WinTerm", "WinEditor", "ArchDotBtn", "StartButton", "StandHint"):
        widget = found.get(name)
        if widget is None or widget.slot is None:
            continue
        try:
            LINES.append("{0} z={1}".format(name, widget.slot.get_editor_property("z_order")))
        except Exception as error:
            LINES.append("{0} z? {1}".format(name, str(error).splitlines()[0]))
    dot = found["ArchDotBtn"]
    win = found["WinArchive"]
    icon = found["IconArchive"]
    low = int(icon.slot.get_editor_property("z_order"))
    dot.slot.set_editor_property("z_order", low + 1)
    LINES.append("window z {0}, icon z {1}, dot z now {2}".format(win.slot.get_editor_property("z_order"), low, low + 1))
    compiled = unreal.BlueprintEditorLibrary.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    LINES.append("compile " + str(compiled))


try:
    main()
except Exception:
    import traceback
    LINES.append(traceback.format_exc())
with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(LINES))
