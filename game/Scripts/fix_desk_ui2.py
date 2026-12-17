# Second pass: restores the terminal rows, drops the extra small hint, sizes the archive text,
# equalizes archive file buttons, hides screen logs, trims the final report.
import os
import sys
import traceback

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")

LOG_PATH = r"c:\cursor\code0x01\game\Saved\fix_desk_ui2.log"
LINES = []
LIB = unreal.BlueprintEditorLibrary
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"


def log(message):
    LINES.append(str(message))


def widgets_of(package):
    asset = unreal.EditorAssetLibrary.load_asset(package)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(package, asset.get_name()))
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[str(obj.get_name())] = obj
    return asset, found


def save(asset, label):
    compiled = LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("{0} compile {1}".format(label, compiled))


def set_y(widget, y_pos):
    slot = widget.slot
    data = slot.get_editor_property("layout_data")
    anchors = data.get_editor_property("anchors")
    low = anchors.get_editor_property("minimum")
    high = anchors.get_editor_property("maximum")
    anchors.set_editor_property("minimum", unreal.Vector2D(low.x, y_pos))
    anchors.set_editor_property("maximum", unreal.Vector2D(high.x, y_pos))
    data.set_editor_property("anchors", anchors)
    slot.set_editor_property("layout_data", data)


def package_names(prefix):
    for raw in unreal.EditorAssetLibrary.list_assets("/Game/UI", recursive=False, include_folder=False):
        package = str(raw).split(".")[0]
        short = package.rsplit("/", 1)[-1]
        if short.startswith(prefix):
            yield package, short


def terminal_rows():
    for package, short in package_names("WBP_G"):
        if len(short) < 7:
            continue
        asset, found = widgets_of(package)
        set_y(found["Line"], 0.40)
        save(asset, short)
    for package, short in package_names("WBP_Term"):
        if short.startswith("WBP_TermAfter") or short in ("WBP_TermSuccess", "WBP_TermError"):
            asset, found = widgets_of(package)
            set_y(found["Line"], 0.56)
            save(asset, short)
    asset, found = widgets_of("/Game/UI/WBP_TermHint")
    found["HintHost"].set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    save(asset, "TermHint")
    asset, found = widgets_of("/Game/UI/WBP_Terminal")
    size = found["TermHintSize"]
    size.set_editor_property("height_override", 0.0)
    try:
        size.set_editor_property("bOverride_HeightOverride", False)
    except Exception as error:
        log("override flag " + str(error).splitlines()[0])
    save(asset, "Terminal")


def archive():
    asset, found = widgets_of("/Game/UI/WBP_Desktop")
    text = found["LogHostText"]
    font = text.get_editor_property("font")
    font.set_editor_property("size", 48)
    text.set_editor_property("font", font)
    base = found["File0"]
    base_color = base.get_editor_property("background_color")
    base_pad = base.slot.get_editor_property("padding")
    for index in range(11):
        button = found["File{0}".format(index)]
        button.set_editor_property("background_color", base_color)
        button.slot.set_editor_property("padding", base_pad)
        button.slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        button.slot.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        size = button.slot.get_editor_property("size")
        size.set_editor_property("size_rule", unreal.SlateSizeRule.AUTOMATIC)
        button.slot.set_editor_property("size", size)
        label = found["File{0}Text".format(index)]
        font = label.get_editor_property("font")
        font.set_editor_property("size", 20)
        label.set_editor_property("font", font)
    save(asset, "Desktop")


def pins_of(node):
    try:
        return list(node.list_input_pins())
    except Exception:
        return []


def silence_logs():
    hidden = 0
    for raw in unreal.EditorAssetLibrary.list_assets("/Game", recursive=True, include_folder=False):
        package = str(raw).split(".")[0]
        asset = unreal.EditorAssetLibrary.load_asset(package)
        if not isinstance(asset, unreal.Blueprint):
            continue
        try:
            names = [str(name) for name in LIB.list_graph_names(asset)]
        except Exception:
            continue
        changed = False
        for name in names:
            try:
                editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(asset, name)
            except Exception:
                editor = None
            if editor is None:
                continue
            for node in editor.list_all_nodes():
                for pin in pins_of(node):
                    pin_name = str(pin.get_pin_name())
                    if "PrintToScreen" in pin_name or pin_name == "bPrintToScreen":
                        if str(pin.get_pin_value()).lower() != "false":
                            pin.set_pin_value("false")
                            hidden += 1
                            changed = True
                            log("print off {0} {1}".format(package, name))
        if changed:
            LIB.compile_blueprint(asset)
            unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("print nodes silenced " + str(hidden))


def report_stats():
    import build_desktop_12 as desk

    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "ShowReport")
    concats = []
    for node in editor.list_all_nodes():
        title = str(node.get_node_title())
        if "Append" in title or "Concat" in title or "Добав" in title or "Сцеп" in title:
            concats.append(node)
    log("concats " + str(len(concats)))
    photo_join = None
    for node in concats:
        pin_b = desk.pin_named(node, "B")
        linked = list(pin_b.list_connected_pins())
        for other in linked:
            owner = other.get_owning_node()
            for pin in pins_of(owner):
                if "Ложные" in str(pin.get_pin_value()):
                    photo_join = node
    if photo_join is None:
        log("no photo join (already trimmed?)")
        return
    prev_pin = list(desk.pin_named(photo_join, "A").list_connected_pins())[0]
    out_pin = desk.result_pin(photo_join)
    targets = list(out_pin.list_connected_pins())
    # The Ложные literal join sits before the number join; find the number join.
    final_join = None
    for node in concats:
        a_links = list(desk.pin_named(node, "A").list_connected_pins())
        if a_links and a_links[0].get_owning_node() == photo_join:
            final_join = node
    if final_join is None:
        raise RuntimeError("no number join")
    final_out = desk.result_pin(final_join)
    targets = list(final_out.list_connected_pins())
    final_out.break_pin_links()
    for target in targets:
        desk.connect(prev_pin, target)
    log("report stats trimmed, targets " + str(len(targets)))
    LIB.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)


def main():
    for step in (terminal_rows, archive, report_stats, silence_logs):
        try:
            step()
        except Exception:
            log(step.__name__ + " failed\n" + traceback.format_exc())
    log("done")


if __name__ == "__main__":
    main()
    folder = os.path.dirname(LOG_PATH)
    if not os.path.isdir(folder):
        os.makedirs(folder)
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))
