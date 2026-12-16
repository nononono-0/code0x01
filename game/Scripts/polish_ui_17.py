# Visual pass: larger window text, desktop shortcuts, pause and report layout, photo sliders, restart while seated.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\polish17.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CLASS = CHAR + ".BP_FirstPersonCharacter_C"
LIB = unreal.BlueprintEditorLibrary
MATH = "/Script/Engine.KismetMathLibrary."
SYS = "/Script/Engine.KismetSystemLibrary."
INK = (0.04, 0.05, 0.06, 1.0)
WHITE = (1.0, 1.0, 1.0, 1.0)
SCREEN = (0.02, 0.05, 0.03, 1.0)
PROMPT = (0.45, 0.95, 0.42, 1.0)
BODY = (0.55, 0.58, 0.62, 1.0)
LENS = (0.08, 0.09, 0.1, 1.0)
FLASH = (0.92, 0.93, 0.88, 1.0)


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


def tree_of(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    name = asset.get_name()
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, name))
    return asset, tree


def widgets(tree):
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[str(obj.get_name())] = obj
    return found


def font_asset():
    font = unreal.load_object(None, "/Game/UI/Fonts/Tiny5Font.Tiny5Font")
    if font is None:
        raise RuntimeError("Tiny5Font missing")
    return font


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


def set_words(block, words):
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)


def grow_text(block, face, size, color=None, center=False):
    if block is None:
        return
    if isinstance(block, unreal.TextBlock):
        font_info(block, face, size)
        if color is not None:
            tint_text(block, color)
        if center:
            block.set_editor_property("justification", unreal.TextJustify.CENTER)
        set_prop(block, "auto_wrap_text", True)
        return
    if isinstance(block, unreal.RichTextBlock):
        style = block.get_editor_property("default_text_style_override")
        info = style.get_editor_property("font")
        info.set_editor_property("font_object", face)
        info.set_editor_property("size", int(size))
        set_prop(info, "typeface_font_name", "Regular")
        style.set_editor_property("font", info)
        if color is not None:
            tint = style.get_editor_property("color_and_opacity")
            tint.set_editor_property("specified_color", linear(color))
            style.set_editor_property("color_and_opacity", tint)
        block.set_editor_property("default_text_style_override", style)
        if center:
            set_prop(block, "justification", unreal.TextJustify.CENTER)


def anchors_pack(amin, amax):
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", unreal.Vector2D(amin[0], amin[1]))
    anchors.set_editor_property("maximum", unreal.Vector2D(amax[0], amax[1]))
    return anchors


def place(widget, amin, amax, alignment, offsets, z_order):
    slot = widget.slot
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchors_pack(amin, amax))
    data.set_editor_property("alignment", unreal.Vector2D(alignment[0], alignment[1]))
    data.set_editor_property("offsets", unreal.Margin(offsets[0], offsets[1], offsets[2], offsets[3]))
    slot.set_editor_property("layout_data", data)
    set_prop(slot, ("bAutoSize", "auto_size"), False)
    set_prop(slot, ("z_order", "ZOrder"), z_order)


def pad_slot(widget, left, top, right, bottom):
    slot = widget.slot
    if slot is None:
        return
    set_prop(slot, "padding", unreal.Margin(left, top, right, bottom))


def paint_clear(button):
    style = button.get_editor_property("widget_style")
    empty = unreal.LinearColor(0.0, 0.0, 0.0, 0.0)
    for name in ("normal", "hovered", "pressed", "disabled"):
        brush = style.get_editor_property(name)
        tint = brush.get_editor_property("tint_color")
        tint.set_editor_property("specified_color", empty)
        brush.set_editor_property("tint_color", tint)
        style.set_editor_property(name, brush)
    margin = unreal.Margin(0, 0, 0, 0)
    style.set_editor_property("normal_padding", margin)
    style.set_editor_property("pressed_padding", margin)
    button.set_editor_property("widget_style", style)
    set_prop(button, "background_color", empty)
    set_prop(button, ("is_focusable", "IsFocusable"), False)


def grow_button(button, face, size, padding):
    content = button.get_content()
    grow_text(content, face, size, center=True)
    style = button.get_editor_property("widget_style")
    margin = unreal.Margin(padding[0], padding[1], padding[2], padding[3])
    style.set_editor_property("normal_padding", margin)
    style.set_editor_property("pressed_padding", margin)
    button.set_editor_property("widget_style", style)


def make_border(tree, name, color):
    border = unreal.new_object(unreal.Border, tree, name)
    border.set_editor_property("brush_color", linear(color))
    return border


def size_box(tree, name, width, height):
    box = unreal.new_object(unreal.SizeBox, tree, name)
    set_prop(box, ("bOverride_WidthOverride", "b_override_width_override"), True)
    set_prop(box, ("bOverride_HeightOverride", "b_override_height_override"), True)
    set_prop(box, ("WidthOverride", "width_override"), float(width))
    set_prop(box, ("HeightOverride", "height_override"), float(height))
    return box


def vslot(box, child, pad_top=0):
    slot = box.add_child(child)
    set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    set_prop(slot, "padding", unreal.Margin(0, pad_top, 0, 0))
    return slot


def overlay_slot(overlay, child, h_align, v_align):
    slot = overlay.add_child(child)
    set_prop(slot, "horizontal_alignment", h_align)
    set_prop(slot, "vertical_alignment", v_align)
    return slot


def caption(tree, name, words, face):
    block = unreal.new_object(unreal.TextBlock, tree, name)
    set_words(block, words)
    grow_text(block, face, 22, INK, center=True)
    block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    return block


def build_terminal_art(tree, face):
    if "TermPic" in widgets(tree):
        return widgets(tree)["TermPic"]
    frame = size_box(tree, "TermPic", 104, 72)
    screen = make_border(tree, "TermScreen", SCREEN)
    frame.add_child(screen)
    prompt = unreal.new_object(unreal.TextBlock, tree, "TermPrompt")
    set_words(prompt, "C:\\>")
    grow_text(prompt, face, 22, PROMPT, center=True)
    prompt.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    screen.set_content(prompt)
    return frame


def build_camera_art(tree):
    if "CamPic" in widgets(tree):
        return widgets(tree)["CamPic"]
    frame = size_box(tree, "CamPic", 104, 72)
    lay = unreal.new_object(unreal.Overlay, tree, "CamLay")
    frame.add_child(lay)
    body = make_border(tree, "CamBody", BODY)
    overlay_slot(lay, body, unreal.HorizontalAlignment.H_ALIGN_FILL, unreal.VerticalAlignment.V_ALIGN_FILL)
    bump = size_box(tree, "CamBump", 28, 12)
    bump.add_child(make_border(tree, "CamBumpFill", (0.35, 0.37, 0.4, 1.0)))
    overlay_slot(lay, bump, unreal.HorizontalAlignment.H_ALIGN_CENTER, unreal.VerticalAlignment.V_ALIGN_TOP)
    lens = size_box(tree, "CamLens", 30, 30)
    lens.add_child(make_border(tree, "CamLensFill", LENS))
    overlay_slot(lay, lens, unreal.HorizontalAlignment.H_ALIGN_CENTER, unreal.VerticalAlignment.V_ALIGN_CENTER)
    flash = size_box(tree, "CamFlash", 14, 10)
    flash.add_child(make_border(tree, "CamFlashFill", FLASH))
    slot = overlay_slot(lay, flash, unreal.HorizontalAlignment.H_ALIGN_RIGHT, unreal.VerticalAlignment.V_ALIGN_TOP)
    set_prop(slot, "padding", unreal.Margin(0, 8, 8, 0))
    return frame


def dress_shortcut(button, tree, face, art, words, cap_name):
    paint_clear(button)
    content = button.get_content()
    if content is not None and str(content.get_name()).endswith("Lay"):
        log("shortcut kept " + button.get_name())
        return
    box = unreal.new_object(unreal.VerticalBox, tree, button.get_name() + "Lay")
    button.set_content(box)
    vslot(box, art, 0)
    vslot(box, caption(tree, cap_name, words, face), 6)
    log("shortcut " + button.get_name())


def dress_desktop(face):
    asset, tree = tree_of("/Game/UI/WBP_Desktop")
    found = widgets(tree)
    dress_shortcut(found["IconTerm"], tree, face, build_terminal_art(tree, face), "Терминал", "TermCap")
    dress_shortcut(found["IconEditor"], tree, face, build_camera_art(tree), "Фоторедактор", "EditorCap")
    place(found["IconTerm"], (0.5, 0.34), (0.5, 0.34), (0.5, 0.5), (-140, 0, 210, 150), 4)
    place(found["IconEditor"], (0.5, 0.34), (0.5, 0.34), (0.5, 0.5), (140, 0, 210, 150), 4)
    for name in ("IconGallery", "IconArchive"):
        found[name].set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    hint = found["StandHint"]
    set_words(hint, "Esc - встать")
    grow_text(hint, face, 32, WHITE, center=True)
    place(hint, (0.5, 1.0), (0.5, 1.0), (0.5, 1.0), (0, -132, 520, 42), 25)
    start = found["StartButton"]
    grow_text(start.get_content(), face, 26, WHITE, center=True)
    place(start, (0.5, 1.0), (0.5, 1.0), (0.5, 1.0), (0, -78, 240, 58), 26)
    LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("desktop saved")


def dress_hint(face):
    asset, tree = tree_of("/Game/UI/WBP_DeskHint")
    line = widgets(tree)["HintLine"]
    set_words(line, "E - сесть")
    grow_text(line, face, 32, WHITE, center=True)
    LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("hint saved")


def dress_named(path, sizes, face, buttons=None):
    asset, tree = tree_of(path)
    found = widgets(tree)
    for name, size in sizes:
        block = found.get(name)
        if block is None:
            log("missing " + name)
            continue
        grow_text(block, face, size)
    for name, size, padding in buttons or ():
        button = found.get(name)
        if button is None:
            log("missing " + name)
            continue
        grow_button(button, face, size, padding)
    LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("saved " + asset.get_name())
    return found


def dress_pause(face):
    found = dress_named(
        "/Game/UI/WBP_Pause",
        (("TxtPause", 36), ("BtnClosePText", 24)),
        face,
        (
            ("BtnGo", 28, (18, 16, 18, 16)),
            ("BtnTune", 28, (18, 16, 18, 16)),
            ("BtnBack", 28, (18, 16, 18, 16)),
        ),
    )
    if "TxtPause" in found:
        pad_slot(found["TxtPause"], 16, 8, 72, 14)
    for name in ("BtnGo", "BtnTune", "BtnBack"):
        pad_slot(found[name], 16, 8, 28, 8)
    asset, _tree = tree_of("/Game/UI/WBP_Pause")
    LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("pause padded")


def dress_report(face):
    found = dress_named(
        "/Game/UI/WBP_Report",
        (("TxtTitleR", 44), ("TxtLineA", 28), ("TxtLineB", 28), ("TxtStats", 28)),
        face,
        (
            ("BtnAgain", 30, (12, 10, 12, 10)),
            ("BtnHome", 30, (12, 10, 12, 10)),
        ),
    )
    place(found["BtnAgain"], (0.0, 0.82), (0.5, 0.98), (0.0, 0.0), (16, 8, 8, 16), 3)
    place(found["BtnHome"], (0.5, 0.82), (1.0, 0.98), (0.0, 0.0), (8, 8, 16, 16), 3)
    asset, _tree = tree_of("/Game/UI/WBP_Report")
    LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("report placed")


def dress_menu(face):
    found = dress_named(
        "/Game/UI/WBP_MainMenu",
        (
            ("TxtTitle", 36),
            ("TxtBody", 26),
            ("LblSound", 26),
            ("LblMouse", 26),
            ("BtnCloseText", 24),
        ),
        face,
        (("BtnYes", 32, (28, 16, 28, 16)),),
    )
    button = found.get("BtnNo")
    if button is not None:
        button.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    asset, _tree = tree_of("/Game/UI/WBP_MainMenu")
    LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("menu cancel hidden")


def copy_slider(source, target):
    target.set_editor_property("widget_style", source.get_editor_property("widget_style"))


def dress_photo():
    menu_asset, menu_tree = tree_of("/Game/UI/WBP_MainMenu")
    sound = widgets(menu_tree)["SldSound"]
    asset, tree = tree_of("/Game/UI/WBP_PhotoPanel")
    found = widgets(tree)
    for name in ("BrightnessSlider", "ContrastSlider"):
        copy_slider(sound, found[name])
    for name, top in (("BrightnessSlider", 168.0), ("ContrastSlider", 236.0)):
        slider = found[name]
        slot = slider.slot
        data = slot.get_editor_property("layout_data")
        offsets = data.get_editor_property("offsets")
        log("photo {0} offsets {1} {2} {3} {4}".format(name, offsets.left, offsets.top, offsets.right, offsets.bottom))
        data.set_editor_property("offsets", unreal.Margin(offsets.left, top, offsets.right, 52.0))
        slot.set_editor_property("layout_data", data)
    face = font_asset()
    for name in ("BrightnessLabel", "ContrastLabel"):
        grow_text(found[name], face, 26)
    LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("photo sliders")
    return menu_asset


def dress_clock(face):
    comp = unreal.load_object(None, "/Game/Maps/Apartment.Apartment:PersistentLevel.Actor_0.ClockFace")
    if comp is None:
        raise RuntimeError("ClockFace missing")
    before = comp.get_editor_property("font")
    log("clock font was " + str(before.get_path_name() if before else None))
    comp.set_editor_property("font", face)
    comp.modify()
    saved = unreal.EditorLevelLibrary.save_current_level()
    log("clock saved " + str(saved))


def same_name(pin, name):
    text = str(pin.get_pin_name())
    return text == name or text == 'Name("{0}")'.format(name)


def try_pin(node, name, want_input=True):
    pins = node.list_input_pins() if want_input else node.list_output_pins()
    for pin in pins:
        if same_name(pin, name) and pin.is_valid():
            return pin
    return None


def pin_named(node, name):
    found = try_pin(node, name, True) or try_pin(node, name, False)
    if found is None:
        names = [str(pin.get_pin_name()) for pin in node.list_input_pins()]
        raise RuntimeError("no pin {0} on {1} ({2})".format(name, node.get_node_title(), ", ".join(names)))
    return found


def first_pin(node, names, want_input=True):
    for name in names:
        found = try_pin(node, name, want_input)
        if found is not None:
            return found
    raise RuntimeError("no pin in {0} on {1}".format(names, node.get_node_title()))


def connect(source, target):
    if not source.try_create_connection(target):
        raise RuntimeError("connect failed {0} -> {1}".format(source.get_pin_name(), target.get_pin_name()))


def set_value(node, name, value):
    pin = pin_named(node, name)
    if not pin.set_pin_value(str(value)):
        raise RuntimeError("value {0}={1} rejected".format(name, value))


def call(editor, path):
    node = editor.add_call_function_node(path)
    if node is None:
        raise RuntimeError("missing function " + path)
    return node


def result_pin(node):
    found = node.find_result_pin()
    if found.is_valid():
        return found
    return pin_named(node, "ReturnValue")


def all_nodes(editor):
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        nodes = []
        editor.list_all_nodes(nodes)
        return list(nodes)


def editor_of(blueprint, name):
    return unreal.BlueprintGraphEditor.get_graph_editor_by_name(blueprint, name)


def literal(editor, path, value):
    node = call(editor, path)
    set_value(node, "Value", value)
    return result_pin(node)


def lit_int(editor, number):
    return literal(editor, SYS + "MakeLiteralInt", str(number))


def set_var(editor, name, value_pin):
    node = editor.add_set_member_variable_node(name)
    connect(value_pin, pin_named(node, name))
    return node


def hide_cancel(character):
    editor = editor_of(character, "OpenSheet")
    changed = 0
    for node in all_nodes(editor):
        vis = try_pin(node, "InVisibility", True)
        self_pin = try_pin(node, "self", True)
        if vis is None or self_pin is None:
            continue
        linked = list(self_pin.list_connected_pins())
        if not linked:
            continue
        title = str(linked[0].get_owning_node().get_node_title())
        if "BtnNo" not in title:
            continue
        if vis.set_pin_value("Collapsed"):
            changed += 1
    log("BtnNo collapsed nodes " + str(changed))
    if changed < 1:
        raise RuntimeError("BtnNo visibility node not found")


def stand_before_exit(character):
    editor = editor_of(character, "StartNight")
    exit_node = None
    for node in all_nodes(editor):
        if "ExitDesk" in str(node.get_node_title()):
            exit_node = node
            break
    if exit_node is None:
        raise RuntimeError("ExitDesk node missing")
    exec_in = exit_node.find_execute_pin()
    sources = list(exec_in.list_connected_pins())
    if len(sources) != 1:
        raise RuntimeError("ExitDesk exec sources " + str(len(sources)))
    source = sources[0]
    title = str(source.get_owning_node().get_node_title())
    log("ExitDesk comes from " + title)
    if "GamePhase" in title:
        log("phase already set before ExitDesk")
        return
    exec_in.break_pin_links()
    if exec_in.list_connected_pins():
        raise RuntimeError("ExitDesk exec still linked")
    phase = set_var(editor, "GamePhase", lit_int(editor, 1))
    connect(source, phase.find_execute_pin())
    connect(phase.find_then_pin(), exec_in)
    log("phase set before ExitDesk")


def compile_character(character):
    compiled = LIB.compile_blueprint(character)
    log("character compile " + str(compiled))
    if not compiled:
        raise RuntimeError("character compile failed")
    unreal.EditorAssetLibrary.save_loaded_asset(character)


def main():
    open(LOG_PATH, "w", encoding="utf-8").close()
    face = font_asset()
    dress_desktop(face)
    dress_hint(face)
    dress_menu(face)
    dress_pause(face)
    dress_report(face)
    dress_photo()
    dress_clock(face)
    character = unreal.EditorAssetLibrary.load_asset(CHAR)
    hide_cancel(character)
    stand_before_exit(character)
    compile_character(character)
    log("done")


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
