# Archive icon, split archive window, visible terminal hint.
import sys
import traceback

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG_PATH = r"c:\cursor\code0x01\game\Saved\fix14ui.log"
CHAR_PATH = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CHAR_CLASS = CHAR_PATH + ".BP_FirstPersonCharacter_C"
LIB = unreal.BlueprintEditorLibrary
PAPER = (0.97, 0.97, 0.95, 1.0)
INK = (0.08, 0.08, 0.08, 1.0)
BLACK = (0.0, 0.0, 0.0, 1.0)
GREEN = (0.40, 0.95, 0.45, 1.0)
RED = (0.78, 0.16, 0.14, 1.0)
WHITE = (0.96, 0.96, 0.94, 1.0)
PAGE = (0.93, 0.90, 0.82, 1.0)
BOOKS = (
    ("BookA", (0.48, 0.16, 0.14, 1.0), 112, 18),
    ("BookB", (0.16, 0.28, 0.46, 1.0), 100, 18),
    ("BookC", (0.52, 0.40, 0.16, 1.0), 118, 18),
)
HINT = "Д.: запись лежит там, где мы смотрели кино."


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
        try:
            obj.set_editor_property(name, value)
            return True
        except Exception:
            continue
    return False


def widgets(tree):
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[obj.get_name()] = obj
    return found


def tree_of(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    return asset, tree, widgets(tree)


def set_words(block, words):
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)


def tint_text(block, color):
    slate = block.get_editor_property("color_and_opacity")
    slate.set_editor_property("specified_color", linear(color))
    block.set_editor_property("color_and_opacity", slate)


def font_info(block, face, size):
    info = block.get_editor_property("font")
    info.set_editor_property("font_object", face)
    info.set_editor_property("size", int(size))
    set_prop(info, "typeface_font_name", "Regular")
    block.set_editor_property("font", info)


def grow_text(block, face, size, color, center=False):
    if block is None or not isinstance(block, unreal.TextBlock):
        return
    font_info(block, face, size)
    tint_text(block, color)
    block.set_editor_property(
        "justification", unreal.TextJustify.CENTER if center else unreal.TextJustify.LEFT
    )
    set_prop(block, "auto_wrap_text", True)


def place(widget, amin, amax, alignment, offsets, z_order):
    data = unreal.AnchorData()
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", unreal.Vector2D(amin[0], amin[1]))
    anchors.set_editor_property("maximum", unreal.Vector2D(amax[0], amax[1]))
    data.set_editor_property("anchors", anchors)
    data.set_editor_property("alignment", unreal.Vector2D(alignment[0], alignment[1]))
    data.set_editor_property("offsets", unreal.Margin(offsets[0], offsets[1], offsets[2], offsets[3]))
    widget.slot.set_editor_property("layout_data", data)
    set_prop(widget.slot, ("bAutoSize", "auto_size"), False)
    set_prop(widget.slot, ("z_order", "ZOrder"), z_order)


def paint_tint(button, color):
    style = button.get_editor_property("widget_style")
    for name in ("normal", "hovered", "pressed", "disabled"):
        brush = style.get_editor_property(name)
        tint = brush.get_editor_property("tint_color")
        tint.set_editor_property("specified_color", linear(color))
        brush.set_editor_property("tint_color", tint)
        style.set_editor_property(name, brush)
    style.set_editor_property("normal_padding", unreal.Margin(8, 4, 8, 4))
    style.set_editor_property("pressed_padding", unreal.Margin(8, 4, 8, 4))
    button.set_editor_property("widget_style", style)


def paint_clear(button):
    empty = unreal.LinearColor(0.0, 0.0, 0.0, 0.0)
    style = button.get_editor_property("widget_style")
    for name in ("normal", "hovered", "pressed", "disabled"):
        brush = style.get_editor_property(name)
        tint = brush.get_editor_property("tint_color")
        tint.set_editor_property("specified_color", empty)
        brush.set_editor_property("tint_color", tint)
        style.set_editor_property(name, brush)
    style.set_editor_property("normal_padding", unreal.Margin(0, 0, 0, 0))
    style.set_editor_property("pressed_padding", unreal.Margin(0, 0, 0, 0))
    button.set_editor_property("widget_style", style)
    set_prop(button, "background_color", empty)


def fill_slot(widget, value):
    slot = widget.slot
    size = slot.get_editor_property("size")
    size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
    size.set_editor_property("value", float(value))
    slot.set_editor_property("size", size)
    set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)


def align_text(block):
    slot = block.slot
    if slot is None:
        return
    set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_TOP)
    set_prop(slot, "padding", unreal.Margin(14, 14, 14, 14))


def dress_hint(face):
    asset, _tree, found = tree_of("/Game/UI/WBP_TermHint")
    host = found["HintHost"]
    paint_clear(host)
    host.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    place(host, (0.14, 0.18), (0.86, 0.36), (0.0, 0.0), (0, 0, 0, 0), 5)
    text = found["HintHostText"]
    set_words(text, HINT)
    grow_text(text, face, 26, GREEN, center=False)
    set_prop(text, "wrap_text_at", 0.0)
    text.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    align_text(text)
    found["Line"].set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    compiled = LIB.compile_blueprint(asset)
    if not compiled:
        raise RuntimeError("hint compile failed")
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("hint placed")


def book_art(tree, found):
    if "ArchLay" in found:
        return found["ArchLay"]
    stack = unreal.new_object(unreal.VerticalBox, tree, "ArchLay")
    for name, color, width, height in BOOKS:
        row = unreal.new_object(unreal.SizeBox, tree, name)
        set_prop(row, "width_override", float(width))
        set_prop(row, "height_override", float(height))
        set_prop(row, ("bOverride_WidthOverride",), True)
        set_prop(row, ("bOverride_HeightOverride",), True)
        lay = unreal.new_object(unreal.Overlay, tree, name + "Lay")
        row.add_child(lay)
        cover = unreal.new_object(unreal.Border, tree, name + "Cover")
        cover.set_editor_property("brush_color", linear(color))
        slot = lay.add_child(cover)
        set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        pages = unreal.new_object(unreal.SizeBox, tree, name + "Pages")
        set_prop(pages, "width_override", 7.0)
        set_prop(pages, ("bOverride_WidthOverride",), True)
        edge = unreal.new_object(unreal.Border, tree, name + "Edge")
        edge.set_editor_property("brush_color", linear(PAGE))
        pages.add_child(edge)
        edge_slot = lay.add_child(pages)
        set_prop(edge_slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_RIGHT)
        set_prop(edge_slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        set_prop(edge_slot, "padding", unreal.Margin(0, 2, 3, 2))
        held = stack.add_child(row)
        set_prop(held, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        set_prop(held, "padding", unreal.Margin(0, 2, 0, 2))
    return stack


def dress_icon(tree, found, face):
    button = found["IconArchive"]
    paint_clear(button)
    button.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    place(button, (0.5, 0.34), (0.5, 0.34), (0.5, 0.5), (0, 190, 180, 200), 6)
    content = button.get_content()
    if content is None or content.get_name() != "ArchCol":
        column = unreal.new_object(unreal.VerticalBox, tree, "ArchCol")
        button.set_content(column)
        art = book_art(tree, found)
        art_slot = column.add_child(art)
        set_prop(art_slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        label = unreal.new_object(unreal.TextBlock, tree, "ArchCap")
        set_words(label, "Архив")
        grow_text(label, face, 22, INK, center=True)
        label.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        cap_slot = column.add_child(label)
        set_prop(cap_slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        set_prop(cap_slot, "padding", unreal.Margin(0, 8, 0, 0))
    log("archive icon")


def dress_window(tree, found, face):
    window = found["WinArchive"]
    window.set_editor_property("brush_color", linear(PAPER))
    window.set_editor_property("padding", unreal.Margin(22, 12, 22, 18))
    window.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    place(window, (0.10, 0.09), (0.90, 0.89), (0.0, 0.0), (0, 0, 0, 0), 8)
    bar = found["BarArchive"]
    title = None
    for child in bar.get_all_children():
        if isinstance(child, unreal.TextBlock):
            title = child
    if title is None and "ArchTitle" not in found:
        title = unreal.new_object(unreal.TextBlock, tree, "ArchTitle")
        bar.add_child(title)
    if title is not None:
        set_words(title, "Архив")
        grow_text(title, face, 32, INK, center=False)
        title.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        fill_slot(title, 1.0)
    close = found["CloseArchive"]
    paint_tint(close, RED)
    close.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    words = close.get_content()
    set_words(words, "X")
    grow_text(words, face, 22, WHITE, center=True)
    set_prop(close.slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_RIGHT)
    set_prop(close.slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    body = found["BodyArchive"]
    if "ReadWell" not in found and body.get_parent() is not None:
        well = unreal.new_object(unreal.Border, tree, "ReadWell")
        well.set_editor_property("brush_color", linear(BLACK))
        well.set_editor_property("padding", unreal.Margin(8, 8, 8, 8))
        body.remove_from_parent()
        well.set_content(body)
        found["BoxArchive"].add_child(well)
        fill_slot(well, 1.0)
    fill_slot(found["FileList"], 1.0)
    reader = found["LogHost"]
    fill_slot(reader, 2.0)
    paint_clear(reader)
    reader.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    reading = found["LogHostText"]
    set_words(reading, "")
    grow_text(reading, face, 22, GREEN, center=False)
    set_prop(reading, "wrap_text_at", 0.0)
    align_text(reading)
    row = (0.06, 0.10, 0.07, 1.0)
    hover = (0.12, 0.20, 0.13, 1.0)
    for index in range(11):
        button = found["File{0}".format(index)]
        button.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        paint_tint(button, row)
        style = button.get_editor_property("widget_style")
        brush = style.get_editor_property("hovered")
        tint = brush.get_editor_property("tint_color")
        tint.set_editor_property("specified_color", linear(hover))
        brush.set_editor_property("tint_color", tint)
        style.set_editor_property("hovered", brush)
        button.set_editor_property("widget_style", style)
        label = button.get_content()
        grow_text(label, face, 20, GREEN, center=False)
        if label is not None and label.slot is not None:
            set_prop(label.slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
            set_prop(label.slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
            set_prop(label.slot, "padding", unreal.Margin(10, 6, 8, 6))
    log("archive window")


def save_desktop(asset):
    compiled = LIB.compile_blueprint(asset)
    if not compiled:
        raise RuntimeError("desktop compile failed")
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("desktop saved")


def character():
    return unreal.EditorAssetLibrary.load_asset(CHAR_PATH)


def editor_of(name):
    return unreal.BlueprintGraphEditor.get_graph_editor_by_name(character(), name)


def file_pin(editor, desk_pin, index, catalog):
    title = "ПолучитьFile{0}".format(index)
    node = editor.create_node_from_name(
        "Переменные|WBP_Desktop|" + title, unreal.Vector2D(0, 0), [desk_pin]
    )
    if node is None:
        if not catalog:
            for item in editor.list_available_nodes([desk_pin]):
                catalog[str(item)] = str(item)
            log("catalog " + str(len(catalog)))
        found = None
        for name in catalog:
            if name.endswith(title):
                found = name
                break
        if found is None:
            raise RuntimeError("no " + title)
        node = editor.create_node_from_name(found, unreal.Vector2D(0, 0), [desk_pin])
    if node is None:
        raise RuntimeError("create failed " + title)
    self_pin = desk.try_pin(node, "self", True)
    if self_pin is not None and not list(self_pin.list_connected_pins()):
        desk.connect(desk_pin, self_pin)
    return desk.result_pin(node)


def set_shown(editor, widget_pin, shown):
    node = desk.call(editor, "/Script/UMG.Widget.SetVisibility")
    desk.connect(widget_pin, desk.pin_named(node, "self"))
    desk.set_value(node, "InVisibility", "Visible" if shown else "Collapsed")
    return node


def build_refresh():
    editor = desk.clear_function(character(), "RefreshArchive")
    desk_pin = desk.get_var(editor, "DesktopWidget")
    catalog = {}
    hidden = set_shown(editor, file_pin(editor, desk_pin, 0, catalog), False)
    desk.connect(editor.find_graph_entry_pin(), hidden.find_execute_pin())
    feeds = [hidden.find_then_pin()]
    depth = desk.get_var(editor, "ArchiveDepth")
    for index in range(1, 11):
        greater = desk.call(editor, "/Script/Engine.KismetMathLibrary.Greater_IntInt")
        desk.connect(desk.literal_int(editor, index), desk.pin_named(greater, "A"))
        desk.connect(depth, desk.pin_named(greater, "B"))
        choice = editor.add_branch_node()
        desk.connect(desk.result_pin(greater), choice.find_condition_pin())
        for pin in feeds:
            desk.connect(pin, choice.find_execute_pin())
        button = file_pin(editor, desk_pin, index, catalog)
        closed = set_shown(editor, button, False)
        opened = set_shown(editor, button, True)
        desk.connect(choice.find_then_pin(), closed.find_execute_pin())
        desk.connect(choice.find_else_pin(), opened.find_execute_pin())
        feeds = [closed.find_then_pin(), opened.find_then_pin()]
    log("RefreshArchive built")


def already_calls(name):
    for node in desk.all_nodes(editor_of(name)):
        if str(node.get_node_title()) == "RefreshArchive":
            return True
    return False


def splice_front(name):
    if already_calls(name):
        log(name + " already refreshes")
        return
    editor = editor_of(name)
    entry = editor.find_graph_entry_pin()
    linked = list(entry.list_connected_pins())
    nxt = linked[0] if linked else None
    if nxt is not None:
        entry.break_pin_links()
    called = desk.call(editor, CHAR_CLASS + ":RefreshArchive")
    if called is None:
        raise RuntimeError(name + " could not call RefreshArchive")
    desk.connect(entry, called.find_execute_pin())
    if nxt is not None:
        desk.connect(called.find_then_pin(), nxt)
    log("spliced front " + name)


def splice_tail(name):
    if already_calls(name):
        log(name + " already refreshes")
        return
    editor = editor_of(name)
    tail = desk.tail_pin(editor)
    called = desk.call(editor, CHAR_CLASS + ":RefreshArchive")
    if called is None:
        raise RuntimeError(name + " could not call RefreshArchive")
    desk.connect(tail, called.find_execute_pin())
    log("spliced tail " + name)


def compile_character():
    compiled = LIB.compile_blueprint(character())
    log("character compile " + str(compiled))
    if not compiled:
        raise RuntimeError("character compile failed")
    unreal.EditorAssetLibrary.save_loaded_asset(character())


def run():
    open(LOG_PATH, "w", encoding="utf-8").close()
    face = unreal.load_object(None, "/Game/UI/Fonts/Tiny5Font.Tiny5Font")
    if face is None:
        raise RuntimeError("Tiny5Font missing")
    dress_hint(face)
    asset, tree, found = tree_of("/Game/UI/WBP_Desktop")
    dress_icon(tree, found, face)
    dress_window(tree, widgets(tree), face)
    save_desktop(asset)
    build_refresh()
    compile_character()
    splice_front("ShowArchive")
    splice_tail("RaiseArchive")
    compile_character()
    log("done")


try:
    run()
except Exception:
    log(traceback.format_exc())
    raise
