import unreal

LOG = r"c:\cursor\code0x01\game\Saved\fix_hint_width.log"
LINES = []


def main():
    package = "/Game/UI/WBP_Terminal"
    asset = unreal.EditorAssetLibrary.load_asset(package)
    tree = unreal.load_object(None, package + ".WBP_Terminal:WidgetTree")
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[obj.get_name()] = obj
    fill = unreal.HorizontalAlignment.H_ALIGN_FILL
    top = unreal.VerticalAlignment.V_ALIGN_TOP
    text = found["TermHintBarText"]
    text.set_editor_property("auto_wrap_text", True)
    text.set_editor_property("wrap_text_at", 0.0)
    text.set_editor_property("justification", unreal.TextJustify.LEFT)
    text.slot.set_editor_property("horizontal_alignment", fill)
    text.slot.set_editor_property("vertical_alignment", top)
    bar = found["TermHintBar"]
    bar.slot.set_editor_property("horizontal_alignment", fill)
    bar.slot.set_editor_property("vertical_alignment", top)
    size = found["TermHintSize"]
    for prop in ("width_override", "min_desired_width", "max_desired_width"):
        size.set_editor_property(prop, 0.0)
    size.slot.set_editor_property("horizontal_alignment", fill)
    column = found["TermHintCol"]
    column.slot.set_editor_property("horizontal_alignment", fill)
    for name in ("TermHintBar", "TermHintSize", "TermHintCol"):
        w = found[name]
        LINES.append("{0} {1} {2}".format(name, w.get_class().get_name(), w.slot.get_class().get_name()))
    compiled = unreal.BlueprintEditorLibrary.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    LINES.append("compile " + str(compiled))


try:
    main()
except Exception as error:
    import traceback
    LINES.append(traceback.format_exc())
with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(LINES))
