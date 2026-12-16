# Window chrome for the terminal and the photo editor. Names and clicks stay.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\desk_windows.log"
LIB = unreal.BlueprintEditorLibrary
UI = "/Game/UI"

LEFT = 0.10
TOP = 0.09
RIGHT = 0.90
BOTTOM = 0.89
PAPER = (0.97, 0.97, 0.95, 1.0)
INK = (0.08, 0.08, 0.08, 1.0)
BLACK = (0.0, 0.0, 0.0, 1.0)
GREEN = (0.40, 0.95, 0.45, 1.0)
RED = (0.86, 0.12, 0.12, 1.0)
WHITE = (1.0, 1.0, 1.0, 1.0)


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def linear(color):
    return unreal.LinearColor(color[0], color[1], color[2], color[3])


def set_prop(obj, names, value):
    if isinstance(names, str):
        names = (names,)
    for name in names:
        for candidate in (name, name[:1].lower() + name[1:], name[:1].upper() + name[1:]):
            try:
                obj.set_editor_property(candidate, value)
                return True
            except Exception:
                continue
    return False


def tree_of(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    return asset, tree


def widgets(tree):
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[str(obj.get_name())] = obj
    return found


def grab(tree, found, name, kind):
    widget = found.get(name)
    if widget is None:
        widget = unreal.new_object(kind, tree, name)
        found[name] = widget
    return widget


def font_face():
    face = unreal.load_object(None, "/Game/UI/Fonts/Tiny5Font.Tiny5Font")
    if face is None:
        raise RuntimeError("Tiny5Font missing")
    return face


def font_info(block, face, size):
    font = block.get_editor_property("font")
    font.set_editor_property("font_object", face)
    font.set_editor_property("size", int(size))
    set_prop(font, "typeface_font_name", "Regular")
    block.set_editor_property("font", font)


def tint_text(block, color):
    tint = block.get_editor_property("color_and_opacity")
    tint.set_editor_property("specified_color", linear(color))
    block.set_editor_property("color_and_opacity", tint)
    set_prop(block, "shadow_offset", unreal.Vector2D(0, 0))


def set_words(block, words):
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)


def anchors_pack(amin, amax):
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", unreal.Vector2D(amin[0], amin[1]))
    anchors.set_editor_property("maximum", unreal.Vector2D(amax[0], amax[1]))
    return anchors


def place(widget, amin, amax, alignment, offsets, auto, z_order):
    slot = widget.slot
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchors_pack(amin, amax))
    data.set_editor_property("alignment", unreal.Vector2D(alignment[0], alignment[1]))
    data.set_editor_property("offsets", unreal.Margin(offsets[0], offsets[1], offsets[2], offsets[3]))
    slot.set_editor_property("layout_data", data)
    set_prop(slot, ("bAutoSize", "auto_size"), bool(auto))
    set_prop(slot, ("z_order", "ZOrder"), z_order)


def vfill(box, child):
    if child.get_parent() is not box:
        if child.get_parent() is not None:
            child.remove_from_parent()
        box.add_child(child)
    slot = child.slot
    size = unreal.SlateChildSize()
    size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
    size.set_editor_property("value", 1.0)
    set_prop(slot, "size", size)
    set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
    return slot


def vauto(box, child):
    if child.get_parent() is not box:
        if child.get_parent() is not None:
            child.remove_from_parent()
        box.add_child(child)
    slot = child.slot
    size = unreal.SlateChildSize()
    size.set_editor_property("size_rule", unreal.SlateSizeRule.AUTOMATIC)
    size.set_editor_property("value", 1.0)
    set_prop(slot, "size", size)
    set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    set_prop(slot, "padding", unreal.Margin(8, 4, 48, 8))
    return slot


def flat_brush(color, side):
    brush = unreal.SlateBrush()
    texture = unreal.load_object(None, "/Game/UI/Fonts/T_WhiteUI.T_WhiteUI")
    if texture is None:
        raise RuntimeError("T_WhiteUI missing")
    brush.set_editor_property("resource_object", texture)
    brush.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
    size = unreal.DeprecateSlateVector2D()
    size.set_editor_property("x", float(side))
    size.set_editor_property("y", float(side))
    brush.set_editor_property("image_size", size)
    tint = brush.get_editor_property("tint_color")
    tint.set_editor_property("specified_color", linear(color))
    brush.set_editor_property("tint_color", tint)
    return brush


def flat_fill(border, color):
    border.set_editor_property("brush_color", linear(color))
    border.set_editor_property("background", flat_brush(color, 32.0))
    border.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))


def save(asset):
    compiled = LIB.compile_blueprint(asset)
    if not compiled:
        raise RuntimeError("compile failed " + asset.get_name())
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("saved " + asset.get_name())


def root_of(tree):
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and obj.get_parent() is None:
            return obj
    raise RuntimeError("no root")


def dress_terminal(face):
    asset, tree = tree_of(UI + "/WBP_Terminal")
    found = widgets(tree)
    root = root_of(tree)
    canvas = grab(tree, found, "TermCanvas", unreal.CanvasPanel)
    canvas.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    vfill(root, canvas)
    panel = found["TerminalPanel"]
    if panel.get_parent() is not canvas:
        if panel.get_parent() is not None:
            panel.remove_from_parent()
        canvas.add_child(panel)
    place(panel, (LEFT, TOP), (RIGHT, BOTTOM), (0, 0), (0, 0, 0, 0), False, 1)
    flat_fill(panel, PAPER)
    panel.set_editor_property("padding", unreal.Margin(22, 12, 22, 18))
    panel.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)

    box = found["PanelBox"]
    title = grab(tree, found, "TermTitle", unreal.TextBlock)
    set_words(title, "Терминал")
    font_info(title, face, 32)
    tint_text(title, INK)
    title.set_editor_property("justification", unreal.TextJustify.LEFT)
    title.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    body = grab(tree, found, "TermBody", unreal.Border)
    flat_fill(body, BLACK)
    body.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    stand = found["StandLine"]
    stand.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    gap = found.get("ChromeGap")
    if gap is not None:
        gap.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    for child in list(box.get_all_children()):
        child.remove_from_parent()
    vauto(box, title)
    vfill(box, body)
    if gap is not None:
        box.add_child(gap)
    box.add_child(stand)
    root.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    save(asset)


def pin_line(block, x_pos, y_pos, alignment, size, face, wrap):
    font_info(block, face, size)
    tint_text(block, GREEN)
    block.set_editor_property("justification", unreal.TextJustify.LEFT)
    block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    set_prop(block, "auto_wrap_text", bool(wrap))
    if wrap:
        set_prop(block, "wrap_text_at", 920.0)
    place(block, (x_pos, y_pos), (x_pos, y_pos), alignment, (0, 0, 0, 0), True, 1)


def dress_lines(face):
    paths = unreal.EditorAssetLibrary.list_assets(UI, recursive=False, include_folder=False)
    count = 0
    for raw in paths:
        text = str(raw)
        short = text.rsplit("/", 1)[-1].split(".")[0]
        if short == "WBP_Terminal":
            continue
        if not (short.startswith("WBP_Term") or short.startswith("WBP_G")):
            continue
        package = text.split(".")[0]
        asset, tree = tree_of(package)
        found = widgets(tree)
        line = found.get("Line")
        if line is None:
            log("no line " + short)
            continue
        if short.startswith("WBP_G") and len(short) >= 7:
            column = int(short[5])
            pin_line(line, 0.15 + column * 0.05, 0.40, (0.5, 0.5), 40, face, False)
            line.set_editor_property("justification", unreal.TextJustify.CENTER)
        elif short == "WBP_TermError" or short.startswith("WBP_TermAfter") or short == "WBP_TermSuccess":
            pin_line(line, 0.14, 0.52, (0.0, 0.0), 26, face, True)
        else:
            pin_line(line, 0.14, 0.22, (0.0, 0.0), 26, face, True)
        save(asset)
        count += 1
    log("lines " + str(count))


def dress_photo(face):
    asset, tree = tree_of(UI + "/WBP_PhotoPanel")
    found = widgets(tree)
    root = root_of(tree)
    place_canvas = found["Place"]
    vfill(root, place_canvas)
    place_canvas.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    back = found["Backdrop"]
    place(back, (LEFT, TOP), (RIGHT, BOTTOM), (0, 0), (0, 0, 0, 0), False, 0)
    flat_fill(back, PAPER)
    back.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)

    title = grab(tree, found, "PhotoTitle", unreal.TextBlock)
    if title.get_parent() is not place_canvas:
        if title.get_parent() is not None:
            title.remove_from_parent()
        place_canvas.add_child(title)
    set_words(title, "Фоторедактор")
    font_info(title, face, 32)
    tint_text(title, INK)
    title.set_editor_property("justification", unreal.TextJustify.LEFT)
    title.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    place(title, (0.13, 0.105), (0.13, 0.105), (0, 0), (0, 0, 0, 0), True, 5)

    photo = (0.34, 0.18, 0.66, 0.62)
    image = found["PhotoImage"]
    place(image, (photo[0], photo[1]), (photo[2], photo[3]), (0, 0), (0, 0, 0, 0), False, 2)
    empty = found["NoPhotoBox"]
    place(empty, (photo[0], photo[1]), (photo[2], photo[3]), (0, 0), (0, 0, 0, 0), False, 3)
    set_prop(empty, "background_color", linear(BLACK))
    note = found["NoPhotoText"]
    font_info(note, face, 26)
    tint_text(note, GREEN)
    note.set_editor_property("justification", unreal.TextJustify.CENTER)

    font_info(found["BrightnessLabel"], face, 26)
    tint_text(found["BrightnessLabel"], INK)
    found["BrightnessLabel"].set_editor_property("justification", unreal.TextJustify.LEFT)
    place(found["BrightnessLabel"], (0.16, 0.70), (0.16, 0.70), (0, 0.5), (0, 0, 0, 0), True, 4)
    place(found["BrightnessSlider"], (0.32, 0.685), (0.80, 0.735), (0, 0), (0, 0, 0, 0), False, 4)

    font_info(found["ContrastLabel"], face, 26)
    tint_text(found["ContrastLabel"], INK)
    found["ContrastLabel"].set_editor_property("justification", unreal.TextJustify.LEFT)
    place(found["ContrastLabel"], (0.16, 0.79), (0.16, 0.79), (0, 0.5), (0, 0, 0, 0), True, 4)
    place(found["ContrastSlider"], (0.32, 0.775), (0.80, 0.825), (0, 0), (0, 0, 0, 0), False, 4)

    ink = linear((0.08, 0.08, 0.08, 1.0))
    for name in ("BrightnessSlider", "ContrastSlider"):
        slider = found[name]
        set_prop(slider, "slider_bar_color", ink)
        set_prop(slider, "slider_handle_color", ink)
    root.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    save(asset)


def dress_close(face):
    asset, tree = tree_of(UI + "/WBP_DeskTabs")
    found = widgets(tree)
    root = root_of(tree)
    vfill(root, found["Place"])
    found["Place"].set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    button = found["TabPhoto"]
    place(button, (0.855, 0.13), (0.855, 0.13), (0.5, 0.5), (0, 0, 46, 46), False, 8)
    brush = flat_brush(RED, 46.0)
    style = button.get_editor_property("widget_style")
    for name in ("normal", "hovered", "pressed", "disabled"):
        style.set_editor_property(name, brush)
    style.set_editor_property("normal_padding", unreal.Margin(0, 0, 0, 0))
    style.set_editor_property("pressed_padding", unreal.Margin(0, 0, 0, 0))
    button.set_editor_property("widget_style", style)
    set_prop(button, "background_color", linear(RED))
    set_prop(button, ("is_focusable", "IsFocusable"), False)
    label = found["TabPhotoText"]
    set_words(label, "X")
    font_info(label, face, 22)
    tint_text(label, WHITE)
    label.set_editor_property("justification", unreal.TextJustify.CENTER)
    found["TabCode"].set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    found["CloseBtn"].set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    root.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    save(asset)


def slow_walk():
    asset = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    try:
        handles = list(subsystem.k2_gather_subobject_data_for_blueprint(asset))
    except TypeError:
        handles = []
        subsystem.k2_gather_subobject_data_for_blueprint(asset, handles)
    movement = None
    for handle in handles:
        data = subsystem.k2_find_subobject_data_from_handle(handle)
        obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
        if obj is None:
            continue
        if obj.get_class().get_name() == "CharacterMovementComponent":
            movement = obj
            break
    if movement is None:
        raise RuntimeError("movement component missing")
    before = movement.get_editor_property("max_walk_speed")
    movement.set_editor_property("max_walk_speed", 250.0)
    after = movement.get_editor_property("max_walk_speed")
    log("walk speed {0} -> {1}".format(before, after))
    save(asset)


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("desk windows\n")
    face = font_face()
    dress_terminal(face)
    dress_photo(face)
    dress_close(face)
    dress_lines(face)
    slow_walk()
    log("done")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
        raise
