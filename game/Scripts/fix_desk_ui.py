# Centers the no-signal label, keeps the terminal hint above the code,
# shortens checkpoint lines, and clips the archive reader to its column.
import os
import re
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\fix_desk_ui.log"
LINES = []
LIB = unreal.BlueprintEditorLibrary
FONT = "/Game/UI/Fonts/Tiny5Font"


def log(message):
    LINES.append(str(message))


def widgets_of(package):
    asset = unreal.EditorAssetLibrary.load_asset(package)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(package, asset.get_name()))
    found = {}
    if tree is None:
        log("no tree " + package)
        return asset, found
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[str(obj.get_name())] = obj
    return asset, found


def save(asset, label):
    compiled = LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("{0} compile {1}".format(label, compiled))


def place(widget, amin, amax):
    slot = widget.slot
    data = slot.get_editor_property("layout_data")
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", unreal.Vector2D(amin[0], amin[1]))
    anchors.set_editor_property("maximum", unreal.Vector2D(amax[0], amax[1]))
    data.set_editor_property("anchors", anchors)
    data.set_editor_property("alignment", unreal.Vector2D(0.0, 0.0))
    data.set_editor_property("offsets", unreal.Margin(0.0, 0.0, 0.0, 0.0))
    slot.set_editor_property("layout_data", data)
    try:
        slot.set_editor_property("bAutoSize", False)
    except Exception:
        pass


def move_y(widget, y_pos):
    slot = widget.slot
    data = slot.get_editor_property("layout_data")
    anchors = data.get_editor_property("anchors")
    minimum = anchors.get_editor_property("minimum")
    maximum = anchors.get_editor_property("maximum")
    anchors.set_editor_property("minimum", unreal.Vector2D(minimum.x, y_pos))
    anchors.set_editor_property("maximum", unreal.Vector2D(maximum.x, y_pos))
    data.set_editor_property("anchors", anchors)
    slot.set_editor_property("layout_data", data)


def clip(widget):
    enum = getattr(unreal, "WidgetClipping", None)
    if enum is None:
        enum = getattr(unreal, "EWidgetClipping", None)
    widget.set_editor_property("clipping", enum.CLIP_TO_BOUNDS)


def fill_slot(widget, value):
    slot = widget.slot
    size = slot.get_editor_property("size")
    size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
    size.set_editor_property("value", float(value))
    slot.set_editor_property("size", size)


def tiny(block, size):
    face = unreal.load_asset(FONT)
    font = block.get_editor_property("font")
    if face is not None:
        font.set_editor_property("font_object", face)
        font.set_editor_property("typeface_font_name", "Regular")
    font.set_editor_property("size", size)
    block.set_editor_property("font", font)


def point_line(text):
    match = re.search(r"Точка\s+(\d+)", text)
    if match is None:
        return None
    return "Точка {0} пройдена.".format(match.group(1))


def fix_signal():
    asset, found = widgets_of("/Game/UI/WBP_NoSignal")
    text = found["SignalText"]
    text.set_editor_property("text", "Нет сигнала")
    text.set_editor_property("justification", unreal.TextJustify.CENTER)
    tiny(text, 42)
    slot = text.slot
    slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    slot.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    slot.set_editor_property("padding", unreal.Margin(24.0, 24.0, 24.0, 24.0))
    save(asset, "NoSignal")


def fix_hint():
    asset, found = widgets_of("/Game/UI/WBP_TermHint")
    host = found["HintHost"]
    place(host, (0.12, 0.16), (0.88, 0.68))
    clip(host)
    host.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    text = found["HintHostText"]
    text.set_editor_property("auto_wrap_text", True)
    text.set_editor_property("wrap_text_at", 0.0)
    text.set_editor_property("justification", unreal.TextJustify.LEFT)
    text.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    slot = text.slot
    slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    slot.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_TOP)
    slot.set_editor_property("padding", unreal.Margin(12.0, 8.0, 12.0, 8.0))
    for name in ("Line", "HintLive"):
        if name in found:
            found[name].set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    save(asset, "TermHint")


def fix_code_row():
    paths = unreal.EditorAssetLibrary.list_assets("/Game/UI", recursive=False, include_folder=False)
    count = 0
    for raw in paths:
        package = str(raw).split(".")[0]
        short = package.rsplit("/", 1)[-1]
        if not (short.startswith("WBP_G") and len(short) >= 7):
            continue
        asset, found = widgets_of(package)
        line = found.get("Line")
        if line is None or line.slot is None:
            log("no glyph line " + short)
            continue
        move_y(line, 0.81)
        save(asset, short)
        count += 1
    log("glyphs " + str(count))


def fix_points():
    paths = unreal.EditorAssetLibrary.list_assets("/Game/UI", recursive=False, include_folder=False)
    for raw in paths:
        package = str(raw).split(".")[0]
        short = package.rsplit("/", 1)[-1]
        if not (short.startswith("WBP_TermAfter") or short == "WBP_TermSuccess" or short == "WBP_TermError"):
            continue
        asset, found = widgets_of(package)
        line = found.get("Line")
        if line is None:
            log("no line " + short)
            continue
        if line.slot is not None:
            move_y(line, 0.71)
        if short != "WBP_TermError":
            current = str(line.get_editor_property("text"))
            revised = point_line(current)
            if revised is None and short == "WBP_TermSuccess":
                revised = "Точка 1 пройдена."
            if revised is not None:
                line.set_editor_property("text", revised)
                log(short + " -> " + revised)
        save(asset, short)

    bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
    changed = False
    for name in unreal.BlueprintEditorLibrary.list_graph_names(bp):
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, str(name))
        if editor is None:
            continue
        for node in editor.list_all_nodes():
            for pin in node.list_input_pins():
                value = str(pin.get_pin_value())
                if "подтверж" not in value and "Точка " not in value:
                    continue
                revised = point_line(value)
                if revised is None or revised == value:
                    continue
                pin.set_pin_value(revised)
                changed = True
                log("pin " + str(name) + " " + revised)
    if changed:
        compiled = LIB.compile_blueprint(bp)
        unreal.EditorAssetLibrary.save_loaded_asset(bp)
        log("character compile " + str(compiled))


def fix_archive():
    asset, found = widgets_of("/Game/UI/WBP_Desktop")
    body = found.get("FileBody")
    if body is not None:
        body.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    fill_slot(found["FileList"], 1.0)
    reader = found["LogHost"]
    fill_slot(reader, 2.0)
    clip(reader)
    clip(found["ReadWell"])
    clip(found["BodyArchive"])
    text = found["LogHostText"]
    tiny(text, 22)
    text.set_editor_property("auto_wrap_text", True)
    text.set_editor_property("wrap_text_at", 0.0)
    text.set_editor_property("justification", unreal.TextJustify.LEFT)
    text.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    slot = text.slot
    slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    slot.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_TOP)
    slot.set_editor_property("padding", unreal.Margin(14.0, 14.0, 14.0, 14.0))
    clip(text)
    save(asset, "Desktop")


def main():
    fix_signal()
    fix_hint()
    fix_code_row()
    fix_points()
    fix_archive()
    log("done")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
    folder = os.path.dirname(LOG_PATH)
    if not os.path.isdir(folder):
        os.makedirs(folder)
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))
