# Slice 12. Builds the desktop widget and wires it into the seated character.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\desktop12.log"
CHARACTER_PATH = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CHARACTER_CLASS = CHARACTER_PATH + ".BP_FirstPersonCharacter_C"
DESKTOP_PATH = "/Game/UI/WBP_Desktop"
PHOTO_PATH = "/Game/UI/WBP_PhotoPanel"
TERMINAL_PATH = "/Game/UI/WBP_Terminal"
IMC_PATH = "/Game/Input/IMC_Default"
ACTION_DIR = "/Game/Input/Actions"
LIB = unreal.BlueprintEditorLibrary

HINTS = {
    "vhs": "На тумбе под телевизором лежит кассета с большим окошком и широкой лентой.",
    "radio": "На подоконнике стоит небольшая коробка со шкалой частот и антенной.",
    "frame": "На полке над диваном стоит рамка, внутри уже фотография человека.",
    "kettle": "На кухонной тумбе стоит чайник: есть носик, крышка и шнур.",
    "silhouette": "Во дворе под фонарём стоит тёмная фигура в человеческий рост.",
}
AFTERS = {
    1: "Точка 1 подтверждена. Освещение без изменений.",
    2: "Точка 2 подтверждена. За дверью геометрии нет.",
    3: "Точка 3 подтверждена. Двор слишком серый, для теста сойдёт.",
    4: "Точка 4 подтверждена. Последняя точка не в комнате.",
}
ERROR = "CRITICAL ERROR: INVALID DATA. Ночь сброшена."
LOGS = (
    "Расхождение контрольных сумм. Калибровка 5 опорных точек до 06:00. При несовпадении данных цикл будет перезапущен.",
    "...свет вырубили на весь подъезд. Что успел сохранить, сохранил. Сосед снизу опять жаловался на шум. Д.В.",
    "Купить: две лампочки, чай, плёнку на 36. Не забыть оплатить интернет за ноябрь.",
    "[Guest]: Как тесты? [Den_V]: Тихо. Он ни разу не спросил, почему не выходит из дома. [Guest]: Кто «он»? [Den_V]: Давай без вопросов. Главное, что работает.",
    "Датчик входной двери: нет ответа. Датчик лестничной клетки: нет ответа. Датчик окна: норма.",
    "В сети новый пользователь Den_V. Канал: наружный, сектор двора.",
)
FILES = (
    "BOOT_0x01.sys",
    "NOTE_19_10_04.txt",
    "LIST.txt",
    "MSG_ARCHIVE.dat",
    "SENSORS.inf",
    "SESS_LOG.sys",
)
WINDOWS = (
    ("Term", "Терминал", 70.0, 36.0, 560.0, 400.0),
    ("Gallery", "Галерея", 460.0, 70.0, 380.0, 320.0),
    ("Editor", "Фоторедактор", 140.0, 110.0, 620.0, 460.0),
    ("Archive", "Архив", 220.0, 48.0, 460.0, 360.0),
)


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def objects_of(kind):
    return list(unreal.ObjectIterator(kind))


def widget_tree_at(widget, path):
    lookup = "{0}.{1}:WidgetTree".format(path, widget.get_name())
    found = unreal.find_object(None, lookup)
    if found is None:
        found = unreal.load_object(None, lookup)
    if found is None:
        raise RuntimeError("widget tree missing " + lookup)
    return found


def widget_named(tree, name):
    for obj in objects_of(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() == name:
            return obj
    return None


def set_prop(obj, names, value):
    if isinstance(names, str):
        names = (names,)
    for name in names:
        for candidate in (name, name[:1].lower() + name[1:], name[:1].upper() + name[1:]):
            try:
                obj.set_editor_property(candidate, value)
                return candidate
            except Exception:
                pass
    log("property skipped {0} on {1}".format(names, obj.get_name()))
    return None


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
    found = try_pin(node, name, True)
    if found is None:
        found = try_pin(node, name, False)
    if found is None:
        raise RuntimeError("no pin {0} on {1}".format(name, node.get_node_title()))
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


def graph_names(blueprint):
    return [str(name) for name in LIB.list_graph_names(blueprint)]


def member_names(blueprint):
    return [str(name) for name in LIB.list_member_variable_names(blueprint)]


def all_nodes(editor):
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        nodes = []
        editor.list_all_nodes(nodes)
        return list(nodes)


def graph_mentions(editor, needle):
    for node in all_nodes(editor):
        if needle in str(node.get_node_title()):
            return True
    return False


def clear_function(blueprint, name):
    if name not in graph_names(blueprint):
        editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(blueprint, name)
        log("created function " + name)
        return editor
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(blueprint, name)
    entry = editor.find_graph_entry_pin().get_owning_node().get_name()
    editor.remove_nodes([node for node in all_nodes(editor) if node.get_name() != entry])
    log("cleared function " + name)
    return editor


def tail_pin(editor):
    pin = editor.find_graph_entry_pin()
    guard = 0
    while pin.list_connected_pins() and guard < 80:
        node = pin.list_connected_pins()[0].get_owning_node()
        nxt = node.find_then_pin()
        if not nxt.is_valid():
            break
        pin = nxt
        guard += 1
    return pin


class Chain(object):
    def __init__(self, pin):
        self.pin = pin

    def to(self, node):
        connect(self.pin, node.find_execute_pin())
        nxt = node.find_then_pin()
        guard = 0
        while nxt.is_valid() and nxt.list_connected_pins() and guard < 8:
            nxt = nxt.list_connected_pins()[0].get_owning_node().find_then_pin()
            guard += 1
        if nxt.is_valid():
            self.pin = nxt
        return node


def basic(name):
    kind = LIB.get_basic_type_by_name(name)
    if kind is None:
        raise RuntimeError("no basic type " + name)
    return kind


def ensure_member(blueprint, name, type_object):
    if name in member_names(blueprint):
        return
    if not LIB.add_member_variable(blueprint, name, type_object):
        raise RuntimeError("failed to add member " + name)
    log("added member " + name)


def literal_int(editor, number):
    node = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralInt")
    set_value(node, "Value", str(number))
    return result_pin(node)


def literal_string(editor, text):
    node = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralString")
    set_value(node, "Value", text)
    return result_pin(node)


def literal_float(editor, number):
    node = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralDouble")
    try:
        set_value(node, "Value", str(number))
    except RuntimeError:
        node = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralFloat")
        set_value(node, "Value", str(number))
    return result_pin(node)


def get_var(editor, name):
    return result_pin(editor.add_get_member_variable_node(name))


def set_text_block(editor, var_name, source_pin):
    getter = editor.add_get_member_variable_node(var_name)
    node = call(editor, "/Script/UMG.RichTextBlock.SetText")
    connect(result_pin(getter), pin_named(node, "self"))
    converted = call(editor, "/Script/Engine.KismetTextLibrary.Conv_StringToText")
    connect(source_pin, first_pin(converted, ("InString", "SourceString", "InStr"), True))
    connect(result_pin(converted), first_pin(node, ("InText", "Text"), True))
    return node


def show_widget(editor, var_name, shown):
    getter = editor.add_get_member_variable_node(var_name)
    node = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result_pin(getter), pin_named(node, "self"))
    set_value(node, "InVisibility", "Visible" if shown else "Collapsed")
    return node


def unlink_exec(pin):
    others = list(pin.list_connected_pins())
    if not others:
        return None
    other = others[0]
    owner = other.get_owning_node()
    wanted = str(other.get_pin_name())
    pin.break_single_pin_link(other)
    if list(pin.list_connected_pins()):
        pin.break_pin_links()
    for candidate in list(owner.list_input_pins()) + list(owner.list_output_pins()):
        if str(candidate.get_pin_name()) == wanted:
            return candidate
    raise RuntimeError("lost pin " + wanted)


def anchors_pack(amin, amax):
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", amin)
    anchors.set_editor_property("maximum", amax)
    return anchors


FILL = anchors_pack(unreal.Vector2D(0.0, 0.0), unreal.Vector2D(1.0, 1.0))
TOP_LEFT = anchors_pack(unreal.Vector2D(0.0, 0.0), unreal.Vector2D(0.0, 0.0))
BOTTOM = anchors_pack(unreal.Vector2D(0.0, 1.0), unreal.Vector2D(1.0, 1.0))
ALIGN_TL = unreal.Vector2D(0.0, 0.0)


def place(slot, anchor, left, top, width, height, z_order=0):
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchor)
    data.set_editor_property("alignment", ALIGN_TL)
    data.set_editor_property("offsets", unreal.Margin(left, top, width, height))
    slot.set_editor_property("layout_data", data)
    set_prop(slot, ("bAutoSize", "auto_size"), False)
    set_prop(slot, ("z_order", "ZOrder"), z_order)


def make_text(tree, name, words, size, color):
    block = unreal.new_object(unreal.RichTextBlock, tree, name)
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)
    block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    try:
        style = block.get_editor_property("default_text_style_override")
        font = style.get_editor_property("font")
        font.set_editor_property("size", size)
        style.set_editor_property("font", font)
        tint = style.get_editor_property("color_and_opacity")
        tint.set_editor_property("specified_color", unreal.LinearColor(*color))
        style.set_editor_property("color_and_opacity", tint)
        block.set_editor_property("default_text_style_override", style)
        set_prop(block, ("bOverrideDefaultStyle",), True)
    except Exception as error:
        log("text style skipped {0}: {1}".format(name, str(error).splitlines()[0]))
    return block


def make_button(tree, name, words, size, bg):
    button = unreal.new_object(unreal.Button, tree, name)
    set_prop(button, ("is_focusable", "IsFocusable"), False)
    set_prop(button, ("background_color",), unreal.LinearColor(*bg))
    set_prop(button, "bIsVariable", True)
    try:
        button.set_editor_property("cursor", unreal.MouseCursor.HAND)
    except Exception as error:
        log("cursor skipped " + str(error).splitlines()[0])
    caption = make_text(tree, name + "Text", words, size, (0.95, 0.97, 0.95, 1.0))
    button.add_child(caption)
    return button


def make_border(tree, name, color, variable=False):
    border = unreal.new_object(unreal.Border, tree, name)
    border.set_editor_property("brush_color", unreal.LinearColor(*color))
    if variable:
        set_prop(border, "bIsVariable", True)
    return border


def canvas_root(tree):
    for obj in objects_of(unreal.Widget):
        if obj.get_outer() == tree and obj.get_parent() is None:
            if isinstance(obj, unreal.CanvasPanel):
                return obj
            obj.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
            canvas = unreal.new_object(unreal.CanvasPanel, tree, "Place")
            obj.clear_children()
            host = obj.add_child(canvas)
            set_prop(host, "Size", None)
            return canvas
    raise RuntimeError("no root")


def create_desktop_asset():
    if unreal.EditorAssetLibrary.does_asset_exist(DESKTOP_PATH):
        return unreal.EditorAssetLibrary.load_asset(DESKTOP_PATH)
    unreal.EditorAssetLibrary.make_directory("/Game/UI")
    factory = unreal.WidgetBlueprintFactory()
    set_prop(factory, ("root_widget_class", "RootWidgetClass"), unreal.CanvasPanel.static_class())
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    widget = tools.create_asset("WBP_Desktop", "/Game/UI", unreal.WidgetBlueprint, factory)
    if widget is None:
        widget = unreal.EditorAssetLibrary.load_asset(DESKTOP_PATH)
    if widget is None:
        raise RuntimeError("WBP_Desktop was not created")
    log("created WBP_Desktop")
    return widget


def retire_others(tree, root):
    keep = {root}
    parent = root.get_parent()
    if parent is not None:
        keep.add(parent)
    doomed = [obj for obj in objects_of(unreal.Widget) if obj.get_outer() == tree and obj not in keep]
    for index, obj in enumerate(doomed):
        obj.rename("Retired{0}".format(index))
    root.clear_children()


def build_tree(widget):
    tree = widget_tree_at(widget, DESKTOP_PATH)
    menu = widget_named(tree, "StartMenu")
    if menu is not None and menu.get_class().get_name() == "WidgetSwitcher":
        log("desktop tree already built")
        return tree
    root = canvas_root(tree)
    retire_others(tree, root)
    sky = make_border(tree, "Sky", (0.20, 0.48, 0.86, 1.0))
    place(root.add_child(sky), FILL, 0, 0, 0, 0, 0)
    hill = make_border(tree, "Hill", (0.22, 0.55, 0.24, 1.0))
    place(root.add_child(hill), BOTTOM, 0, -220, 0, 220, 0)
    for index, left in enumerate((180.0, 420.0, 700.0)):
        cloud = make_border(tree, "Cloud{0}".format(index), (0.90, 0.94, 0.98, 0.85))
        place(root.add_child(cloud), TOP_LEFT, left, 40.0 + index * 18.0, 140.0, 36.0, 0)
    click = make_button(tree, "DeskClick", "", 12, (0, 0, 0, 0))
    place(root.add_child(click), FILL, 0, 0, 0, 0, 1)
    labels = (
        ("IconTerm", "Терминал"),
        ("IconGallery", "Галерея"),
        ("IconEditor", "Фоторедактор"),
        ("IconArchive", "Архив"),
    )
    for index, (name, words) in enumerate(labels):
        button = make_button(tree, name, words, 14, (0.10, 0.18, 0.34, 0.85))
        place(root.add_child(button), TOP_LEFT, 16, 16 + index * 72, 120, 56, 3)
    for key, title, x_pos, y_pos, width, height in WINDOWS:
        frame = unreal.new_object(unreal.WidgetSwitcher, tree, "Win" + key)
        frame.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        slot = root.add_child(frame)
        place(slot, TOP_LEFT, x_pos, y_pos, width, height, 5)
        chrome = make_border(tree, "Chrome" + key, (0.75, 0.75, 0.78, 1.0))
        frame.add_child(chrome)
        box = unreal.new_object(unreal.VerticalBox, tree, "Box" + key)
        chrome.set_content(box)
        bar = unreal.new_object(unreal.HorizontalBox, tree, "Bar" + key)
        box.add_child(bar)
        title_button = make_button(tree, "Title" + key, title, 14, (0.45, 0.48, 0.52, 1.0))
        bar.add_child(title_button)
        for suffix, glyph, bg in (
            ("Min", "_", (0.55, 0.58, 0.62, 1)),
            ("Max", "[]", (0.55, 0.58, 0.62, 1)),
            ("Close", "X", (0.65, 0.22, 0.18, 1)),
        ):
            bar.add_child(make_button(tree, suffix + key, glyph, 14, bg))
        if key == "Term":
            back = make_border(tree, "TermBack", (0.02, 0.04, 0.03, 1.0))
            box.add_child(back)
            body = unreal.new_object(unreal.VerticalBox, tree, "BodyTerm")
            back.set_content(body)
            for block_name, words, size, color in (
                ("StatusText", "ЭТАП 1/5  00:00  ОШИБОК 0", 14, (0.6, 1.0, 0.65, 1)),
                ("HintText", "", 16, (0.75, 1.0, 0.75, 1)),
                ("CodeText", "", 28, (0.8, 1.0, 0.7, 1)),
                ("AfterText", "", 14, (1.0, 0.45, 0.4, 1)),
                ("CmdText", "", 16, (0.7, 0.95, 0.7, 1)),
                ("ReplyText", "", 14, (0.8, 0.9, 0.8, 1)),
            ):
                body.add_child(make_text(tree, block_name, words, size, color))
            beam = make_border(tree, "CmdBeam", (0, 0, 0, 0), True)
            try:
                beam.set_editor_property("cursor", unreal.MouseCursor.TEXT_EDIT_BEAM)
            except Exception:
                pass
            body.add_child(beam)
        elif key == "Gallery":
            body = unreal.new_object(unreal.VerticalBox, tree, "BodyGallery")
            box.add_child(body)
            image = unreal.new_object(unreal.Image, tree, "GalImage")
            set_prop(image, "bIsVariable", True)
            image.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
            body.add_child(image)
            empty = make_button(tree, "GalEmpty", "кадра нет", 18, (0.1, 0.1, 0.1, 0.2))
            set_prop(empty, ("is_focusable",), False)
            body.add_child(empty)
            body.add_child(make_button(tree, "GalOpen", "Открыть в редакторе", 14, (0.16, 0.28, 0.48, 1)))
        elif key == "Editor":
            host = unreal.new_object(unreal.WidgetSwitcher, tree, "EditorHost")
            box.add_child(host)
            box.add_child(make_text(tree, "DevelopText", "Проявлено: нет", 16, (0.1, 0.1, 0.12, 1)))
        else:
            body = unreal.new_object(unreal.HorizontalBox, tree, "BodyArchive")
            box.add_child(body)
            names = unreal.new_object(unreal.VerticalBox, tree, "FileList")
            body.add_child(names)
            for index, filename in enumerate(FILES):
                names.add_child(make_button(tree, "File{0}".format(index), filename, 13, (0.86, 0.86, 0.84, 1)))
            body.add_child(make_text(tree, "FileBody", LOGS[0], 13, (0.1, 0.1, 0.12, 1)))
    task = make_border(tree, "Taskbar", (0.16, 0.39, 0.78, 1.0))
    place(root.add_child(task), BOTTOM, 0, -48, 0, 48, 20)
    start = make_button(tree, "StartButton", "Пуск", 16, (0.18, 0.62, 0.24, 1))
    place(root.add_child(start), BOTTOM, 6, -44, 92, 36, 21)
    clock = make_text(tree, "ClockText", "00:00", 16, (1, 1, 1, 1))
    place(root.add_child(clock), BOTTOM, -90, -36, 80, 24, 21)
    for index, (key, title, _x, _y, _w, _h) in enumerate(WINDOWS):
        task_button = make_button(tree, "Task" + key, title, 13, (0.35, 0.55, 0.86, 1))
        task_button.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        place(root.add_child(task_button), BOTTOM, 110 + index * 150, -42, 140, 32, 21)
    menu = unreal.new_object(unreal.WidgetSwitcher, tree, "StartMenu")
    menu.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    place(root.add_child(menu), BOTTOM, 6, -250, 220, 196, 22)
    menu_chrome = make_border(tree, "MenuChrome", (0.86, 0.88, 0.90, 1.0))
    menu.add_child(menu_chrome)
    menu_box = unreal.new_object(unreal.VerticalBox, tree, "MenuBox")
    menu_chrome.set_content(menu_box)
    for name, words in (
        ("MenuTerm", "Терминал"),
        ("MenuGallery", "Галерея"),
        ("MenuEditor", "Фоторедактор"),
        ("MenuArchive", "Архив"),
        ("MenuStand", "Встать из-за монитора"),
    ):
        menu_box.add_child(make_button(tree, name, words, 14, (0.92, 0.93, 0.94, 1)))
    hint = make_text(tree, "StandHint", "Esc — встать", 16, (1, 1, 1, 1))
    place(root.add_child(hint), BOTTOM, 0, -78, 160, 24, 21)
    for name, rect in (
        ("CrtTop", (0, 0, 0, 10)),
        ("CrtBottom", (0, -8, 0, 8)),
        ("CrtLeft", (0, 0, 8, 0)),
        ("CrtRight", (-8, 0, 8, 0)),
    ):
        edge = make_border(tree, name, (0.0, 0.0, 0.0, 0.28))
        edge.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        if name == "CrtTop":
            place(root.add_child(edge), anchors_pack(unreal.Vector2D(0, 0), unreal.Vector2D(1, 0)), 0, 0, 0, 10, 30)
        elif name == "CrtBottom":
            place(root.add_child(edge), BOTTOM, 0, -8, 0, 8, 30)
        elif name == "CrtLeft":
            place(root.add_child(edge), anchors_pack(unreal.Vector2D(0, 0), unreal.Vector2D(0, 1)), 0, 0, 8, 0, 30)
        else:
            place(root.add_child(edge), anchors_pack(unreal.Vector2D(1, 0), unreal.Vector2D(1, 1)), -8, 0, 8, 0, 30)
    log("desktop tree built")
    return tree


def bool_and(editor, left, right):
    node = call(editor, "/Script/Engine.KismetMathLibrary.BooleanAND")
    connect(left, pin_named(node, "A"))
    connect(right, pin_named(node, "B"))
    return result_pin(node)


def bool_not(editor, source):
    node = call(editor, "/Script/Engine.KismetMathLibrary.Not_PreBool")
    connect(source, pin_named(node, "A"))
    return result_pin(node)


def is_pressed(editor, var_name):
    getter = editor.add_get_member_variable_node(var_name)
    node = call(editor, "/Script/UMG.Button.IsPressed")
    connect(result_pin(getter), pin_named(node, "self"))
    return result_pin(node)


def self_call(editor, func_name):
    return call(editor, DESKTOP_PATH + ".WBP_Desktop_C:" + func_name)


def poll_button(editor, chain, button_var, was_var, func_name):
    pressed = is_pressed(editor, button_var)
    rising = bool_and(editor, pressed, bool_not(editor, get_var(editor, was_var)))
    stored = editor.add_set_member_variable_node(was_var)
    connect(pressed, pin_named(stored, was_var))
    branch = editor.add_branch_node()
    connect(rising, branch.find_condition_pin())
    chain.to(stored)
    chain.to(branch)
    called = self_call(editor, func_name)
    connect(branch.find_then_pin(), called.find_execute_pin())
    chain.pin = branch.find_else_pin()
    return chain
