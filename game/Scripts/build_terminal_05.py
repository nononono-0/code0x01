# One-shot editor script for slice 05. Gameplay stays Blueprint; this only builds it.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\terminal05.log"
CHARACTER_PATH = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CHARACTER_CLASS = CHARACTER_PATH + ".BP_FirstPersonCharacter_C"
TERMINAL_PATH = "/Game/UI/WBP_Terminal"
CAPTION_PATH = "/Game/UI/WBP_PhotoCaption"
IMC_PATH = "/Game/Input/IMC_Default"
ACTION_DIR = "/Game/Input/Actions"
LIB = unreal.BlueprintEditorLibrary
PROMPT = "На подоконнике стоит небольшая коробка со шкалой частот и антенной."
SUCCESS = "Точка 1 подтверждена. Освещение без изменений."
ERROR = "CRITICAL ERROR: INVALID DATA"
STAND = "Чтобы встать, нажмите Q"
DIGIT_NAMES = (
    "Zero",
    "One",
    "Two",
    "Three",
    "Four",
    "Five",
    "Six",
    "Seven",
    "Eight",
    "Nine",
)


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def pin_named(node, name):
    found = node.find_input_pin(name)
    if found.is_valid():
        return found
    found = node.find_output_pin(name)
    if found.is_valid():
        return found
    raise RuntimeError("pin {0} missing on {1}".format(name, node.get_node_title()))


def try_pin(node, name, want_input=True):
    found = node.find_input_pin(name) if want_input else node.find_output_pin(name)
    if found.is_valid():
        return found
    return None


def first_pin(node, names, want_input=True):
    for name in names:
        found = try_pin(node, name, want_input)
        if found is not None:
            return found
    titles = []
    if hasattr(node, "get_all_pins"):
        for pin in node.get_all_pins():
            titles.append("{0}:{1}".format(pin.get_pin_name(), pin.get_direction()))
    log("pins on {0}: {1}".format(node.get_node_title(), ", ".join(titles)))
    raise RuntimeError("no pin in {0} on {1}".format(names, node.get_node_title()))


def connect(source, target):
    if not source.try_create_connection(target):
        raise RuntimeError(
            "connect failed {0} -> {1}".format(source.get_pin_name(), target.get_pin_name())
        )


def set_value(node, name, value):
    pin = pin_named(node, name)
    if not pin.set_pin_value(str(value)):
        raise RuntimeError("value {0}={1} rejected".format(name, value))


def call(editor, path):
    node = editor.add_call_function_node(path)
    if node is None:
        raise RuntimeError("missing function " + path)
    return node


def call_any(editor, paths):
    last = None
    for path in paths:
        try:
            return call(editor, path)
        except RuntimeError as error:
            last = error
    raise last


def result_pin(node):
    found = node.find_result_pin()
    if found.is_valid():
        return found
    return pin_named(node, "ReturnValue")


def self_pin(editor):
    names = [str(name) for name in editor.list_available_nodes([])]
    for name in names:
        short = name.split("|")[-1].lower().replace(" ", "")
        if short in ("self", "this", "себя", "ссылканасебя", "получитьссылкунасебя"):
            node = editor.create_node_from_name(name, unreal.Vector2D(0.0, 0.0), [])
            pin = try_pin(node, "self", False) or try_pin(node, "ReturnValue", False)
            if pin is not None:
                return pin
    raise RuntimeError("no self node in menu")


def bind_world(editor, node):
    world = node.find_input_pin("WorldContextObject")
    if world.is_valid() and not world.list_connected_pins():
        connect(self_pin(editor), world)


class Chain(object):
    def __init__(self, pin):
        self.pin = pin

    def to(self, node):
        connect(self.pin, node.find_execute_pin())
        nxt = node.find_then_pin()
        if nxt.is_valid():
            self.pin = nxt
        return node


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


def tail_pin(editor):
    pin = editor.find_graph_entry_pin()
    guard = 0
    while pin.list_connected_pins() and guard < 60:
        node = pin.list_connected_pins()[0].get_owning_node()
        nxt = node.find_then_pin()
        if not nxt.is_valid():
            break
        pin = nxt
        guard += 1
    return pin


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


def input_param(editor, name, kind):
    entry_node = editor.find_graph_entry_pin().get_owning_node()
    found = try_pin(entry_node, name, False)
    if found is None:
        editor.add_graph_input_parameter(name, kind)
        entry_node = editor.find_graph_entry_pin().get_owning_node()
        found = try_pin(entry_node, name, False)
    if found is None:
        raise RuntimeError("input missing " + name)
    return found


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


def tree_root(tree):
    for obj in objects_of(unreal.VerticalBox):
        if obj.get_outer() == tree and obj.get_parent() is None:
            return obj
    raise RuntimeError("widget tree has no root vertical box")


def set_slot(slot, prop, value):
    for candidate in (prop, prop[:1].lower() + prop[1:]):
        try:
            slot.set_editor_property(candidate, value)
            return
        except Exception:
            pass


def child_size(fill):
    size = unreal.SlateChildSize()
    rule = unreal.SlateSizeRule.FILL if fill else unreal.SlateSizeRule.AUTOMATIC
    size.set_editor_property("size_rule", rule)
    size.set_editor_property("value", 1.0)
    return size


def apply_font(block, size, mono):
    font = block.get_editor_property("font")
    font.set_editor_property("size", size)
    if mono:
        face = unreal.EditorAssetLibrary.load_asset("/Engine/EngineFonts/DroidSansMono")
        if face is not None:
            try:
                font.set_editor_property("font_object", face)
            except Exception as error:
                log("mono font skipped: " + str(error))
    block.set_editor_property("font", font)


def make_text(tree, box, name, words, size, mono):
    block = widget_named(tree, name)
    if block is None:
        block = unreal.new_object(unreal.TextBlock, tree, name)
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)
    block.set_editor_property("justification", unreal.TextJustify.CENTER)
    block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    color = block.get_editor_property("color_and_opacity")
    color.set_editor_property("specified_color", unreal.LinearColor(0.9, 0.93, 0.88, 1.0))
    block.set_editor_property("color_and_opacity", color)
    apply_font(block, size, mono)
    return block


def ensure_terminal_widget():
    if not unreal.EditorAssetLibrary.does_asset_exist(TERMINAL_PATH):
        unreal.EditorAssetLibrary.make_directory("/Game/UI")
        factory = unreal.WidgetBlueprintFactory()
        box_class = unreal.VerticalBox.static_class()
        for prop in ("root_widget_class", "RootWidgetClass"):
            try:
                factory.set_editor_property(prop, box_class)
                break
            except Exception:
                pass
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        widget = tools.create_asset("WBP_Terminal", "/Game/UI", unreal.WidgetBlueprint, factory)
        log("created WBP_Terminal")
    else:
        widget = unreal.EditorAssetLibrary.load_asset(TERMINAL_PATH)
    tree = widget_tree_at(widget, TERMINAL_PATH)
    if widget_named(tree, "ChromeGap") is None:
        root = tree_root(tree)
        root.clear_children()
        root.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        panel = unreal.new_object(unreal.Border, tree, "TerminalPanel")
        panel.set_editor_property("brush_color", unreal.LinearColor(0.02, 0.03, 0.025, 0.94))
        panel.set_editor_property("padding", unreal.Margin(64.0, 48.0, 64.0, 48.0))
        panel.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        inner = unreal.new_object(unreal.VerticalBox, tree, "PanelBox")
        gap = unreal.new_object(unreal.Spacer, tree, "ChromeGap")
        gap_slot = inner.add_child(gap)
        set_slot(gap_slot, "Size", child_size(True))
        stand = make_text(tree, inner, "StandLine", STAND, 22, False)
        stand_slot = inner.add_child(stand)
        set_slot(stand_slot, "HorizontalAlignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        set_slot(stand_slot, "Padding", unreal.Margin(0.0, 18.0, 0.0, 24.0))
        panel.set_content(inner)
        slot = root.add_child(panel)
        set_slot(slot, "Size", child_size(True))
        set_slot(slot, "HorizontalAlignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        set_slot(slot, "VerticalAlignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        log("terminal chrome built")
    else:
        log("terminal chrome already built")
    compiled = LIB.compile_blueprint(widget)
    log("terminal compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    return widget


DONE_FUNCTIONS = ("ShowTerminal", "HideTerminal", "TypeDigit", "EraseDigit")
COLUMN_X = (-150.0, -50.0, 50.0, 150.0)
GLYPH_COUNT = 11


def symbol_tag(symbol):
    return "U" if symbol == 10 else str(symbol)


def symbol_char(symbol):
    return "_" if symbol == 10 else str(symbol)


def glyph_asset(column, symbol):
    return "WBP_G{0}{1}".format(column, symbol_tag(symbol))


def glyph_member(column, symbol):
    return "Glyph{0}{1}".format(column, symbol_tag(symbol))


def canvas_root(tree):
    for obj in objects_of(unreal.CanvasPanel):
        if obj.get_outer() == tree and obj.get_parent() is None:
            return obj
    raise RuntimeError("widget tree has no root canvas")


def place_on_canvas(slot, x_pos, y_pos):
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", unreal.Vector2D(0.5, 0.5))
    anchors.set_editor_property("maximum", unreal.Vector2D(0.5, 0.5))
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchors)
    data.set_editor_property("alignment", unreal.Vector2D(0.5, 0.5))
    data.set_editor_property("offsets", unreal.Margin(x_pos, y_pos, 0.0, 0.0))
    slot.set_editor_property("layout_data", data)
    slot.set_editor_property("bAutoSize", True)


def ensure_label(asset_name, words, size, mono, x_pos, y_pos, wrap):
    path = "/Game/UI/" + asset_name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return path
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        factory = unreal.WidgetBlueprintFactory()
        box_class = unreal.CanvasPanel.static_class()
        for prop in ("root_widget_class", "RootWidgetClass"):
            try:
                factory.set_editor_property(prop, box_class)
                break
            except Exception:
                pass
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        widget = tools.create_asset(asset_name, "/Game/UI", unreal.WidgetBlueprint, factory)
        log("created " + asset_name)
    else:
        widget = unreal.EditorAssetLibrary.load_asset(path)
    tree = widget_tree_at(widget, path)
    if widget_named(tree, "Line") is None:
        root = tree_root(tree)
        root.clear_children()
        root.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        canvas = unreal.new_object(unreal.CanvasPanel, tree, "Place")
        canvas.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        host = root.add_child(canvas)
        set_slot(host, "Size", child_size(True))
        set_slot(host, "HorizontalAlignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        set_slot(host, "VerticalAlignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        block = make_text(tree, canvas, "Line", words, size, mono)
        if wrap:
            block.set_editor_property("auto_wrap_text", True)
            try:
                block.set_editor_property("wrap_text_at", 1000.0)
            except Exception as error:
                log("wrap skipped: " + str(error))
        slot = canvas.add_child(block)
        place_on_canvas(slot, x_pos, y_pos)
        log("placed " + asset_name)
    compiled = LIB.compile_blueprint(widget)
    log("label {0} compile {1}".format(asset_name, compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    return path


def ensure_labels():
    labels = {
        "TermHint": ensure_label("WBP_TermHint", PROMPT, 28, False, 0.0, -160.0, True),
        "TermSuccess": ensure_label("WBP_TermSuccess", SUCCESS, 28, False, 0.0, -160.0, True),
        "TermError": ensure_label("WBP_TermError", ERROR, 22, False, 0.0, 110.0, False),
    }
    glyphs = {}
    for column, x_pos in enumerate(COLUMN_X):
        for symbol in range(GLYPH_COUNT):
            member = glyph_member(column, symbol)
            glyphs[member] = ensure_label(
                glyph_asset(column, symbol),
                symbol_char(symbol),
                54,
                True,
                x_pos,
                0.0,
                False,
            )
    return labels, glyphs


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


def set_string_default(blueprint, name, value):
    LIB.compile_blueprint(blueprint)
    generated = blueprint.generated_class()
    default = unreal.get_default_object(generated)
    default.set_editor_property(name, value)
    readback = str(default.get_editor_property(name))
    log("default {0}={1}".format(name, readback))
    if readback != value:
        raise RuntimeError("default {0} stayed {1}".format(name, readback))


def string_len(editor, source):
    node = call(editor, "/Script/Engine.KismetStringLibrary.Len")
    connect(source, first_pin(node, ("S", "SourceString", "Source"), True))
    return result_pin(node)


def literal_int(editor, number):
    node = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralInt")
    set_value(node, "Value", str(number))
    return result_pin(node)


def literal_bool(editor, value):
    node = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralBool")
    set_value(node, "Value", "true" if value else "false")
    return result_pin(node)


def set_flag(editor, name, value):
    node = editor.add_set_member_variable_node(name)
    connect(literal_bool(editor, value), pin_named(node, name))
    return node


def compare_int(editor, op, left, right_literal):
    node = call(editor, "/Script/Engine.KismetMathLibrary." + op)
    connect(left, pin_named(node, "A"))
    connect(literal_int(editor, right_literal), pin_named(node, "B"))
    return result_pin(node)


def open_gate(editor, start):
    desk = editor.add_branch_node()
    connect(start, desk.find_execute_pin())
    connect(result_pin(editor.add_get_member_variable_node("bDesk")), desk.find_condition_pin())
    unlocked = editor.add_branch_node()
    connect(desk.find_then_pin(), unlocked.find_execute_pin())
    locked = result_pin(editor.add_get_member_variable_node("bCodeLocked"))
    inverted = call(editor, "/Script/Engine.KismetMathLibrary.Not_PreBool")
    connect(locked, pin_named(inverted, "A"))
    connect(result_pin(inverted), unlocked.find_condition_pin())
    return unlocked.find_then_pin()


def call_terminal(editor, func_name, text_pin):
    node = call(editor, "/Game/UI/WBP_Terminal.WBP_Terminal_C:" + func_name)
    connect(result_pin(editor.add_get_member_variable_node("TerminalWidget")), pin_named(node, "self"))
    if text_pin is not None:
        connect(text_pin, pin_named(node, "Line"))
    return node


def pad_buffer(editor):
    buffer = result_pin(editor.add_get_member_variable_node("CodeBuffer"))
    length = string_len(editor, buffer)
    remain = call(editor, "/Script/Engine.KismetMathLibrary.Subtract_IntInt")
    connect(literal_int(editor, 4), pin_named(remain, "A"))
    connect(length, pin_named(remain, "B"))
    marks = call(editor, "/Script/Engine.KismetStringLibrary.Left")
    set_value(marks, "SourceString", "____")
    connect(result_pin(remain), first_pin(marks, ("Count", "Length"), True))
    joined = call(editor, "/Script/Engine.KismetStringLibrary.Concat_StrStr")
    connect(buffer, pin_named(joined, "A"))
    connect(result_pin(marks), pin_named(joined, "B"))
    return result_pin(joined)


def mid_char(editor, source, index):
    node = call(editor, "/Script/Engine.KismetStringLibrary.Mid")
    connect(source, first_pin(node, ("SourceString", "Source"), True))
    connect(literal_int(editor, index), pin_named(node, "Start"))
    connect(literal_int(editor, 1), pin_named(node, "Count"))
    return result_pin(node)


def string_equals(editor, source, literal):
    node = call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    connect(source, pin_named(node, "A"))
    set_value(node, "B", literal)
    return result_pin(node)


def as_int(editor, source):
    node = call(editor, "/Script/Engine.KismetStringLibrary.Conv_StringToInt")
    connect(source, first_pin(node, ("InString", "SourceString", "Source"), True))
    return result_pin(node)


def hide_symbols(editor, chain, column, shown):
    for symbol in range(GLYPH_COUNT):
        if symbol == shown:
            continue
        chain.to(widget_visibility(editor, glyph_member(column, symbol), False))
    chain.to(widget_visibility(editor, glyph_member(column, shown), True))


def build_column(character, column):
    editor = clear_function(character, "ApplyColumn{0}".format(column))
    char = mid_char(editor, pad_buffer(editor), column)
    blank = editor.add_branch_node()
    connect(editor.find_graph_entry_pin(), blank.find_execute_pin())
    connect(string_equals(editor, char, "_"), blank.find_condition_pin())
    hide_symbols(editor, Chain(blank.find_then_pin()), column, 10)
    number = as_int(editor, char)
    previous = blank.find_else_pin()
    for symbol in range(10):
        branch = editor.add_branch_node()
        connect(previous, branch.find_execute_pin())
        connect(compare_int(editor, "EqualEqual_IntInt", number, symbol), branch.find_condition_pin())
        hide_symbols(editor, Chain(branch.find_then_pin()), column, symbol)
        previous = branch.find_else_pin()
    log("ApplyColumn{0}".format(column))


def build_apply(character):
    editor = clear_function(character, "ApplyCodeBuffer")
    chain = Chain(editor.find_graph_entry_pin())
    for column in range(4):
        chain.to(call(editor, CHARACTER_CLASS + ":ApplyColumn{0}".format(column)))
    log("ApplyCodeBuffer")


def build_apply_prompt(character):
    editor = clear_function(character, "ApplyPrompt")
    branch = editor.add_branch_node()
    connect(editor.find_graph_entry_pin(), branch.find_execute_pin())
    connect(result_pin(editor.add_get_member_variable_node("bCodeLocked")), branch.find_condition_pin())
    shown = Chain(branch.find_then_pin())
    shown.to(widget_visibility(editor, "TermSuccess", True))
    shown.to(widget_visibility(editor, "TermHint", False))
    hidden = Chain(branch.find_else_pin())
    hidden.to(widget_visibility(editor, "TermHint", True))
    hidden.to(widget_visibility(editor, "TermSuccess", False))
    log("ApplyPrompt")


def build_apply_error(character):
    editor = clear_function(character, "ApplyError")
    branch = editor.add_branch_node()
    connect(editor.find_graph_entry_pin(), branch.find_execute_pin())
    connect(result_pin(editor.add_get_member_variable_node("bErrorOn")), branch.find_condition_pin())
    Chain(branch.find_then_pin()).to(widget_visibility(editor, "TermError", True))
    Chain(branch.find_else_pin()).to(widget_visibility(editor, "TermError", False))
    log("ApplyError")


def build_show_terminal(character):
    editor = clear_function(character, "ShowTerminal")
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(widget_visibility(editor, "TerminalWidget", True))
    chain.to(call(editor, CHARACTER_CLASS + ":ApplyPrompt"))
    chain.to(call(editor, CHARACTER_CLASS + ":ApplyError"))
    chain.to(call(editor, CHARACTER_CLASS + ":ApplyCodeBuffer"))
    log("ShowTerminal")


def build_hide_terminal(character):
    editor = clear_function(character, "HideTerminal")
    chain = Chain(editor.find_graph_entry_pin())
    for member in ("TerminalWidget", "TermHint", "TermSuccess", "TermError"):
        chain.to(widget_visibility(editor, member, False))
    for column in range(4):
        for symbol in range(GLYPH_COUNT):
            chain.to(widget_visibility(editor, glyph_member(column, symbol), False))
    log("HideTerminal")


def build_type(character):
    editor = clear_function(character, "TypeDigit")
    digit = input_param(editor, "Digit", basic("string"))
    start = open_gate(editor, editor.find_graph_entry_pin())
    length = string_len(editor, result_pin(editor.add_get_member_variable_node("CodeBuffer")))
    room = editor.add_branch_node()
    connect(start, room.find_execute_pin())
    connect(compare_int(editor, "Less_IntInt", length, 4), room.find_condition_pin())
    joined = call(editor, "/Script/Engine.KismetStringLibrary.Concat_StrStr")
    connect(result_pin(editor.add_get_member_variable_node("CodeBuffer")), pin_named(joined, "A"))
    connect(digit, pin_named(joined, "B"))
    stored = editor.add_set_member_variable_node("CodeBuffer")
    connect(result_pin(joined), pin_named(stored, "CodeBuffer"))
    connect(room.find_then_pin(), stored.find_execute_pin())
    apply = call(editor, CHARACTER_CLASS + ":ApplyCodeBuffer")
    connect(stored.find_then_pin(), apply.find_execute_pin())
    log("TypeDigit")


def build_erase(character):
    editor = clear_function(character, "EraseDigit")
    start = open_gate(editor, editor.find_graph_entry_pin())
    length = string_len(editor, result_pin(editor.add_get_member_variable_node("CodeBuffer")))
    room = editor.add_branch_node()
    connect(start, room.find_execute_pin())
    connect(compare_int(editor, "Greater_IntInt", length, 0), room.find_condition_pin())
    chopped = call(editor, "/Script/Engine.KismetStringLibrary.LeftChop")
    connect(result_pin(editor.add_get_member_variable_node("CodeBuffer")), first_pin(chopped, ("SourceString", "Source"), True))
    connect(literal_int(editor, 1), pin_named(chopped, "Count"))
    stored = editor.add_set_member_variable_node("CodeBuffer")
    connect(result_pin(chopped), pin_named(stored, "CodeBuffer"))
    connect(room.find_then_pin(), stored.find_execute_pin())
    apply = call(editor, CHARACTER_CLASS + ":ApplyCodeBuffer")
    connect(stored.find_then_pin(), apply.find_execute_pin())
    log("EraseDigit")


def build_commit(character):
    editor = clear_function(character, "CommitCode")
    log("commit: start")
    start = open_gate(editor, editor.find_graph_entry_pin())
    log("commit: gate")
    buffer = result_pin(editor.add_get_member_variable_node("CodeBuffer"))
    length = string_len(editor, buffer)
    log("commit: len")
    full = editor.add_branch_node()
    connect(start, full.find_execute_pin())
    connect(compare_int(editor, "EqualEqual_IntInt", length, 4), full.find_condition_pin())
    log("commit: full")
    same = call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    connect(buffer, pin_named(same, "A"))
    log("commit: A")
    expected = editor.add_get_member_variable_node("ExpectedCode")
    log("commit: expected node " + str(expected))
    connect(result_pin(expected), pin_named(same, "B"))
    branch = editor.add_branch_node()
    connect(full.find_then_pin(), branch.find_execute_pin())
    connect(result_pin(same), branch.find_condition_pin())
    log("commit: gate done")
    locked = set_flag(editor, "bCodeLocked", True)
    connect(branch.find_then_pin(), locked.find_execute_pin())
    cleared = set_flag(editor, "bErrorOn", False)
    log("commit: flags")
    success = Chain(locked.find_then_pin())
    success.to(cleared)
    success.to(call(editor, CHARACTER_CLASS + ":ApplyPrompt"))
    success.to(call(editor, CHARACTER_CLASS + ":ApplyError"))
    success.to(call(editor, CHARACTER_CLASS + ":ApplyCodeBuffer"))
    log("commit: success chain")
    raised = set_flag(editor, "bErrorOn", True)
    failed = Chain(branch.find_else_pin())
    failed.to(raised)
    failed.to(call(editor, CHARACTER_CLASS + ":ApplyError"))
    log("CommitCode")


def list_k2_nodes(editor, node_class):
    try:
        return list(editor.list_nodes_of_class(node_class))
    except TypeError:
        nodes = []
        editor.list_nodes_of_class(nodes, node_class)
        return list(nodes)


def enhanced_input_bound(character, action):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    nodes = list_k2_nodes(event_editor, unreal.K2Node_EnhancedInputAction)
    for node in nodes:
        for prop in ("InputAction", "input_action"):
            try:
                if node.get_editor_property(prop) == action:
                    return True
            except Exception:
                pass
        if action.get_name() in str(node.get_node_title()):
            return True
    return False


def input_event(character, action):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    action_name = action.get_name()
    needles = (
        "Input|EnhancedActionEvents|" + action_name,
        "Input|Enhanced Action Events|" + action_name,
        action_name,
    )
    node = None
    for needle in needles:
        try:
            names = [str(name) for name in event_editor.list_available_nodes([])]
            matches = [name for name in names if needle in name]
            if not matches:
                continue
            node = event_editor.create_node_from_name(matches[0], unreal.Vector2D(0.0, 0.0), [])
            break
        except RuntimeError:
            continue
    if node is None:
        raise RuntimeError("input event missing " + action_name)
    try:
        node.set_editor_property("InputAction", action)
    except Exception:
        log("input node keeps spawned action for " + action_name)
    return event_editor, node


def wire_call(character, action, func_name, digit):
    if enhanced_input_bound(character, action):
        log("input already bound " + action.get_name())
        return
    editor, node = input_event(character, action)
    called = call(editor, CHARACTER_CLASS + ":" + func_name)
    connect(pin_named(node, "Triggered"), called.find_execute_pin())
    if digit is not None:
        set_value(called, "Digit", digit)
    log("wired " + action.get_name())


def ensure_action(name):
    path = ACTION_DIR + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        action = unreal.EditorAssetLibrary.load_asset(path)
    else:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        factory = unreal.DataAssetFactory()
        factory.set_editor_property("data_asset_class", unreal.InputAction)
        action = tools.create_asset(name, ACTION_DIR, unreal.InputAction, factory)
        log("created " + path)
    action.set_editor_property("value_type", unreal.InputActionValueType.BOOLEAN)
    unreal.EditorAssetLibrary.save_loaded_asset(action)
    return action


def mapping_list(context):
    data = context.get_editor_property("default_key_mappings")
    return data, list(data.get_editor_property("mappings"))


def drop_escape(context, stand):
    data, mappings = mapping_list(context)
    kept = []
    for mapping in mappings:
        action = mapping.get_editor_property("action")
        key = str(mapping.get_editor_property("key").get_editor_property("key_name"))
        if action == stand and key == "Escape":
            log("removed Escape from IA_Stand")
            continue
        kept.append(mapping)
    data.set_editor_property("mappings", kept)
    context.set_editor_property("default_key_mappings", data)


def ensure_key(context, action, key_name):
    data, mappings = mapping_list(context)
    found = None
    for mapping in mappings:
        existing = mapping.get_editor_property("action")
        key = str(mapping.get_editor_property("key").get_editor_property("key_name"))
        if existing == action and key == key_name:
            found = mapping
            break
    if found is None:
        found = unreal.EnhancedActionKeyMapping()
        found.set_editor_property("action", action)
        key = unreal.Key()
        key.set_editor_property("key_name", key_name)
        found.set_editor_property("key", key)
        mappings.append(found)
        log("mapped " + key_name)
    trigger = unreal.new_object(unreal.InputTriggerPressed, context)
    found.set_editor_property("triggers", [trigger])
    data.set_editor_property("mappings", mappings)
    context.set_editor_property("default_key_mappings", data)


def widget_visibility(editor, var_name, shown):
    getter = editor.add_get_member_variable_node(var_name)
    node = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result_pin(getter), pin_named(node, "self"))
    set_value(node, "InVisibility", "HitTestInvisible" if shown else "Collapsed")
    return node


def splice_desk(character):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EnterDesk")
    if graph_mentions(editor, "ShowTerminal") or graph_mentions(editor, "Show Terminal"):
        log("EnterDesk already shows the terminal")
    else:
        chain = Chain(tail_pin(editor))
        chain.to(widget_visibility(editor, "DeskWidget", False))
        chain.to(call(editor, CHARACTER_CLASS + ":ShowTerminal"))
        log("EnterDesk shows the terminal")
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "ExitDesk")
    if graph_mentions(editor, "HideTerminal") or graph_mentions(editor, "Hide Terminal"):
        log("ExitDesk already hides the terminal")
    else:
        chain = Chain(tail_pin(editor))
        chain.to(call(editor, CHARACTER_CLASS + ":HideTerminal"))
        log("ExitDesk hides the terminal")


CREATE_WIDGET_MENU = []


def create_widget_node(editor):
    if not CREATE_WIDGET_MENU:
        widgets = []
        for name in editor.list_available_nodes([]):
            text = str(name)
            low = text.lower().replace(" ", "")
            if ("create" in low or "создать" in low) and ("widget" in low or "виджет" in low):
                widgets.append(text)
        if not widgets:
            node = call(editor, "/Script/UMG.WidgetBlueprintLibrary.Create")
            bind_world(editor, node)
            return node
        CREATE_WIDGET_MENU.append(widgets[0])
    return editor.create_node_from_name(CREATE_WIDGET_MENU[0], unreal.Vector2D(0.0, 0.0), [])


def class_path_of(asset_path):
    name = asset_path.split("/")[-1]
    return "{0}.{1}_C".format(asset_path, name)


def spawn_widget(editor, chain, controller, asset_path, member):
    created = create_widget_node(editor)
    bind_world(editor, created)
    connect(result_pin(controller), first_pin(created, ("OwningPlayer", "Player"), True))
    class_pin = first_pin(created, ("WidgetType", "Class"), True)
    path = class_path_of(asset_path)
    if not class_pin.set_pin_value(path):
        set_value(created, class_pin.get_pin_name(), path)
    stored = editor.add_set_member_variable_node(member)
    connect(result_pin(created), pin_named(stored, member))
    chain.to(created)
    chain.to(stored)
    added = call(editor, "/Script/UMG.UserWidget.AddToViewport")
    connect(result_pin(stored), pin_named(added, "self"))
    chain.to(added)
    chain.to(widget_visibility(editor, member, False))


def splice_setup(character, labels, glyphs):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "SetupDeskUi")
    if graph_mentions(editor, "TermHint"):
        log("SetupDeskUi already creates the terminal")
        return
    chain = Chain(tail_pin(editor))
    controller = call(editor, "/Script/Engine.GameplayStatics.GetPlayerController")
    bind_world(editor, controller)
    set_value(controller, "PlayerIndex", "0")
    pieces = [("TerminalWidget", TERMINAL_PATH)]
    for member, path in labels.items():
        pieces.append((member, path))
    for member, path in glyphs.items():
        pieces.append((member, path))
    for member, path in pieces:
        spawn_widget(editor, chain, controller, path, member)
        log("spawn " + member)
    log("SetupDeskUi creates the terminal")


def set_block_text(block, words):
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)


def retitle_caption():
    widget = unreal.EditorAssetLibrary.load_asset(CAPTION_PATH)
    tree = widget_tree_at(widget, CAPTION_PATH)
    block = widget_named(tree, "CaptionLine")
    if block is None:
        raise RuntimeError("CaptionLine missing")
    set_block_text(block, "КАДР СНЯТ")
    compiled = LIB.compile_blueprint(widget)
    log("caption compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)


def quiet_desk_stub():
    path = "/Game/UI/WBP_DeskStub"
    widget = unreal.EditorAssetLibrary.load_asset(path)
    tree = widget_tree_at(widget, path)
    root = tree_root(tree)
    for name in ("HintText", "TerminalText"):
        block = widget_named(tree, name)
        if block is None:
            block = make_text(tree, root, name, "", 12, False)
            block.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
            root.add_child(block)
            log("kept hidden " + name)
        else:
            block.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    compiled = LIB.compile_blueprint(widget)
    log("desk stub compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("terminal 05\n")
    quiet_desk_stub()
    widget = ensure_terminal_widget()
    labels, glyphs = ensure_labels()
    unreal.EditorAssetLibrary.save_loaded_asset(widget)

    character = unreal.EditorAssetLibrary.load_asset(CHARACTER_PATH)
    widget_type = LIB.get_object_reference_type(unreal.UserWidget.static_class())
    ensure_member(character, "ExpectedCode", basic("string"))
    ensure_member(character, "CodeBuffer", basic("string"))
    ensure_member(character, "bCodeLocked", basic("bool"))
    ensure_member(character, "bErrorOn", basic("bool"))
    ensure_member(character, "TerminalWidget", widget_type)
    ensure_member(character, "TermHint", widget_type)
    ensure_member(character, "TermSuccess", widget_type)
    ensure_member(character, "TermError", widget_type)
    for member in glyphs:
        ensure_member(character, member, widget_type)
    set_string_default(character, "ExpectedCode", "6158")
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    if "ApplyCodeBuffer" not in graph_names(character):
        for column in range(4):
            build_column(character, column)
        build_apply_prompt(character)
        build_apply_error(character)
        compiled = LIB.compile_blueprint(character)
        log("column compile " + str(compiled))
        build_apply(character)
        compiled = LIB.compile_blueprint(character)
        log("apply compile " + str(compiled))
        unreal.EditorAssetLibrary.save_loaded_asset(character)
    else:
        log("column functions already built")
    for name, builder in (
        ("ShowTerminal", build_show_terminal),
        ("HideTerminal", build_hide_terminal),
        ("TypeDigit", build_type),
        ("EraseDigit", build_erase),
        ("CommitCode", build_commit),
    ):
        if name in graph_names(character) and name in DONE_FUNCTIONS:
            continue
        builder(character)
        compiled = LIB.compile_blueprint(character)
        log("stage {0} compile {1}".format(name, compiled))
        unreal.EditorAssetLibrary.save_loaded_asset(character)
    compiled = LIB.compile_blueprint(character)
    log("character functions compile " + str(compiled))

    confirm = ensure_action("IA_CodeConfirm")
    backspace = ensure_action("IA_CodeBackspace")
    context = unreal.EditorAssetLibrary.load_asset(IMC_PATH)
    stand = unreal.EditorAssetLibrary.load_asset(ACTION_DIR + "/IA_Stand")
    drop_escape(context, stand)
    ensure_key(context, stand, "Q")
    ensure_key(context, backspace, "BackSpace")
    ensure_key(context, confirm, "Enter")
    ensure_key(context, confirm, "NumPadEnter")
    wire_call(character, backspace, "EraseDigit", None)
    wire_call(character, confirm, "CommitCode", None)
    for index, name in enumerate(DIGIT_NAMES):
        action = ensure_action("IA_Code{0}".format(index))
        ensure_key(context, action, name)
        ensure_key(context, action, "NumPad" + name)
        wire_call(character, action, "TypeDigit", str(index))
    unreal.EditorAssetLibrary.save_loaded_asset(context)

    splice_desk(character)
    splice_setup(character, labels, glyphs)
    compiled = LIB.compile_blueprint(character)
    log("character splice compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    retitle_caption()
    log("done")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
        raise
