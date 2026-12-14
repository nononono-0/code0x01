# Graphs for slice 12. The widget tree is built by build_desktop_12.py.
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import importlib
import build_desktop_12 as d

importlib.reload(d)
import unreal

LIB = d.LIB
CHARACTER_PATH = d.CHARACTER_PATH
CHARACTER_CLASS = d.CHARACTER_CLASS
DESKTOP_PATH = d.DESKTOP_PATH
PHOTO_PATH = d.PHOTO_PATH
IMC_PATH = d.IMC_PATH
ACTION_DIR = d.ACTION_DIR
log = d.log
call = d.call
connect = d.connect
result_pin = d.result_pin
get_var = d.get_var
set_value = d.set_value
pin_named = d.first_pin
clear_function = d.clear_function
Chain = d.Chain
tail_pin = d.tail_pin
basic = d.basic
ensure_member = d.ensure_member
literal_int = d.literal_int
literal_string = d.literal_string
show_widget = d.show_widget
self_call = d.self_call
poll_button = d.poll_button
graph_mentions = d.graph_mentions
graph_names = d.graph_names
member_names = d.member_names
unlink_exec = d.unlink_exec
bool_and = d.bool_and
bool_not = d.bool_not


def self_pin(editor):
    for name in editor.list_available_nodes([]):
        short = str(name).split("|")[-1].lower().replace(" ", "")
        if short in ("self", "this", "себя", "ссылканасебя", "получитьссылкунасебя"):
            node = editor.create_node_from_name(str(name), unreal.Vector2D(0.0, 0.0), [])
            pin = d.try_pin(node, "self", False) or d.try_pin(node, "ReturnValue", False)
            if pin is not None:
                return pin
    raise RuntimeError("no self node")


def bind_world(editor, node):
    world = node.find_input_pin("WorldContextObject")
    if world.is_valid() and not world.list_connected_pins():
        connect(self_pin(editor), world)


def add_cast(editor):
    found = None
    for name in editor.list_available_nodes([]):
        text = str(name)
        low = text.lower()
        if "bp_firstpersoncharacter" in low and ("cast" in low or "преобраз" in low):
            found = text
            break
    if found is None:
        raise RuntimeError("cast node missing")
    return editor.create_node_from_name(found, unreal.Vector2D(0.0, 0.0), [])


def cast_out(node):
    then_pin = node.find_then_pin()
    for pin in node.list_output_pins():
        if pin == then_pin:
            continue
        name = str(pin.get_pin_name()).lower()
        if "fail" in name or "else" in name:
            continue
        return pin
    raise RuntimeError("cast output missing")


def character_call(editor, chain, func_name):
    pawn = call(editor, "/Script/UMG.UserWidget.GetOwningPlayerPawn")
    cast = add_cast(editor)
    connect(result_pin(pawn), d.first_pin(cast, ("Object",), True))
    called = call(editor, CHARACTER_CLASS + ":" + func_name)
    connect(cast_out(cast), pin_named(called, ("self",), True))
    chain.to(cast)
    connect(cast.find_then_pin(), called.find_execute_pin())
    chain.pin = called.find_then_pin()
    return called


def set_member_bool(editor, name, value):
    node = editor.add_set_member_variable_node(name)
    flag = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralBool")
    set_value(flag, "Value", "true" if value else "false")
    connect(result_pin(flag), pin_named(node, (name,), True))
    return node


def build_open(widget, key):
    editor = clear_function(widget, "Open" + key)
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(show_widget(editor, "Win" + key, True))
    chain.to(set_member_bool(editor, "bOpen" + key, True))
    chain.to(set_member_bool(editor, "bMin" + key, False))
    chain.to(show_widget(editor, "Task" + key, True))
    chain.to(show_widget(editor, "StartMenu", False))
    chain.to(set_member_bool(editor, "bMenu", False))
    if key == "Term":
        called = character_call(editor, chain, "SetTermOpen")
        set_value(called, "Open", "true")
    chain.to(self_call(editor, "Focus" + key))
    if key == "Editor":
        chain.to(self_call(editor, "AttachPhoto"))
    log("Open" + key)


def build_close(widget, key):
    editor = clear_function(widget, "Close" + key)
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(show_widget(editor, "Win" + key, False))
    chain.to(show_widget(editor, "Task" + key, False))
    chain.to(set_member_bool(editor, "bOpen" + key, False))
    chain.to(set_member_bool(editor, "bMin" + key, False))
    if key == "Term":
        called = character_call(editor, chain, "SetTermOpen")
        set_value(called, "Open", "false")
    log("Close" + key)


def build_min(widget, key):
    editor = clear_function(widget, "Min" + key)
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(show_widget(editor, "Win" + key, False))
    chain.to(set_member_bool(editor, "bMin" + key, True))
    if key == "Term":
        called = character_call(editor, chain, "SetTermOpen")
        set_value(called, "Open", "false")
    log("Min" + key)


def paint_title(editor, key, active):
    node = editor.add_call_function_node("/Script/UMG.Button.SetBackgroundColor")
    if node is None:
        return None
    connect(get_var(editor, "Title" + key), pin_named(node, ("self",), True))
    color = "(R=0.150000,G=0.390000,B=0.780000,A=1.000000)" if active else "(R=0.450000,G=0.480000,B=0.520000,A=1.000000)"
    set_value(node, "InBackgroundColor", color)
    return node


def build_focus(widget, key):
    editor = clear_function(widget, "Focus" + key)
    chain = Chain(editor.find_graph_entry_pin())
    stored = editor.add_set_member_variable_node("FrontKey")
    connect(literal_string(editor, key), pin_named(stored, ("FrontKey",), True))
    chain.to(stored)
    for other, _title, _x, _y, _w, _h in d.WINDOWS:
        painted = paint_title(editor, other, other == key)
        if painted is not None:
            chain.to(painted)
    log("Focus" + key)


def build_task(widget, key):
    editor = clear_function(widget, "Task" + key)
    chain = Chain(editor.find_graph_entry_pin())
    minimized = get_var(editor, "bMin" + key)
    branch = editor.add_branch_node()
    connect(minimized, branch.find_condition_pin())
    chain.to(branch)
    restore = self_call(editor, "Open" + key)
    connect(branch.find_then_pin(), restore.find_execute_pin())
    same = call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    connect(get_var(editor, "FrontKey"), pin_named(same, ("A",), True))
    connect(literal_string(editor, key), pin_named(same, ("B",), True))
    front = editor.add_branch_node()
    connect(result_pin(same), front.find_condition_pin())
    connect(branch.find_else_pin(), front.find_execute_pin())
    hide = self_call(editor, "Min" + key)
    connect(front.find_then_pin(), hide.find_execute_pin())
    shown = self_call(editor, "Focus" + key)
    connect(front.find_else_pin(), shown.find_execute_pin())
    log("Task" + key)


def build_icon(widget, key):
    editor = clear_function(widget, "Click" + key)
    chain = Chain(editor.find_graph_entry_pin())
    now = call(editor, "/Script/Engine.KismetSystemLibrary.GetGameTimeInSeconds")
    bind_world(editor, now)
    same = call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    connect(get_var(editor, "LastIcon"), pin_named(same, ("A",), True))
    connect(literal_string(editor, key), pin_named(same, ("B",), True))
    gap = call(editor, "/Script/Engine.KismetMathLibrary.Subtract_DoubleDouble")
    connect(result_pin(now), pin_named(gap, ("A",), True))
    connect(get_var(editor, "LastClickTime"), pin_named(gap, ("B",), True))
    recent = call(editor, "/Script/Engine.KismetMathLibrary.Less_DoubleDouble")
    connect(result_pin(gap), pin_named(recent, ("A",), True))
    lit = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralDouble")
    set_value(lit, "Value", "0.4")
    connect(result_pin(lit), pin_named(recent, ("B",), True))
    both = bool_and(editor, result_pin(same), result_pin(recent))
    branch = editor.add_branch_node()
    connect(both, branch.find_condition_pin())
    stored_name = editor.add_set_member_variable_node("LastIcon")
    connect(literal_string(editor, key), pin_named(stored_name, ("LastIcon",), True))
    stored_time = editor.add_set_member_variable_node("LastClickTime")
    connect(result_pin(now), pin_named(stored_time, ("LastClickTime",), True))
    chain.to(stored_name)
    chain.to(stored_time)
    chain.to(branch)
    opened = self_call(editor, "Open" + key)
    connect(branch.find_then_pin(), opened.find_execute_pin())
    log("Click" + key)


def build_menu(widget):
    editor = clear_function(widget, "ClickStart")
    chain = Chain(editor.find_graph_entry_pin())
    opened = get_var(editor, "bMenu")
    branch = editor.add_branch_node()
    connect(opened, branch.find_condition_pin())
    chain.to(branch)
    chain_hide = Chain(branch.find_then_pin())
    chain_hide.to(show_widget(editor, "StartMenu", False))
    chain_hide.to(set_member_bool(editor, "bMenu", False))
    chain_show = Chain(branch.find_else_pin())
    chain_show.to(show_widget(editor, "StartMenu", True))
    chain_show.to(set_member_bool(editor, "bMenu", True))
    log("ClickStart")
    editor = clear_function(widget, "CloseMenu")
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(show_widget(editor, "StartMenu", False))
    chain.to(set_member_bool(editor, "bMenu", False))
    log("CloseMenu")
    editor = clear_function(widget, "StandUp")
    chain = Chain(editor.find_graph_entry_pin())
    character_call(editor, chain, "ExitDesk")
    log("StandUp")


def build_file(widget, index):
    editor = clear_function(widget, "ShowFile{0}".format(index))
    chain = Chain(editor.find_graph_entry_pin())
    depth = character_call(editor, chain, "GetArchiveDepth")
    allowed = call(editor, "/Script/Engine.KismetMathLibrary.LessEqual_IntInt")
    connect(literal_int(editor, index), pin_named(allowed, ("A",), True))
    connect(depth.find_result_pin(), pin_named(allowed, ("B",), True))
    branch = editor.add_branch_node()
    connect(result_pin(allowed), branch.find_condition_pin())
    chain.to(branch)
    shown = d.set_text_block(editor, "FileBody", literal_string(editor, d.LOGS[index]))
    connect(branch.find_then_pin(), shown.find_execute_pin())
    log("ShowFile{0}".format(index))


def build_tick(widget, buttons):
    editor = clear_function(widget, "DeskFrame")
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(self_call(editor, "RefreshHud"))
    for button_var, was_var, func_name in buttons:
        chain = poll_button(editor, chain, button_var, was_var, func_name)
    log("DeskFrame")


def build_refresh(widget):
    editor = clear_function(widget, "RefreshHud")
    chain = Chain(editor.find_graph_entry_pin())
    for block, func in (
        ("StatusText", "StatusLine"),
        ("HintText", "HintLine"),
        ("CodeText", "CodeLine"),
        ("AfterText", "AfterLine"),
        ("CmdText", "CommandLine"),
        ("ReplyText", "ReplyLine"),
        ("ClockText", "ClockLine"),
    ):
        called = character_call(editor, chain, func)
        text_pin = called.find_result_pin()
        if not text_pin.is_valid():
            text_pin = d.try_pin(called, "ReturnValue", False)
        chain.to(d.set_text_block(editor, block, text_pin))
    developed = character_call(editor, chain, "DevelopLine")
    develop_pin = developed.find_result_pin()
    if not develop_pin.is_valid():
        develop_pin = d.try_pin(developed, "Line", False)
    chain.to(d.set_text_block(editor, "DevelopText", develop_pin))
    seen = character_call(editor, chain, "GetLastPhotoId")
    seen_pin = seen.find_result_pin()
    if not seen_pin.is_valid():
        seen_pin = d.try_pin(seen, "Line", False)
    same = call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    connect(get_var(editor, "LastSeenPhoto"), pin_named(same, ("A",), True))
    connect(seen_pin, pin_named(same, ("B",), True))
    changed = editor.add_branch_node()
    connect(bool_not(editor, result_pin(same)), changed.find_condition_pin())
    chain.to(changed)
    stored = editor.add_set_member_variable_node("LastSeenPhoto")
    connect(seen_pin, pin_named(stored, ("LastSeenPhoto",), True))
    connect(changed.find_then_pin(), stored.find_execute_pin())
    refresh = call(editor, PHOTO_PATH + ".WBP_PhotoPanel_C:Refresh")
    panel = character_call(editor, Chain(stored.find_then_pin()), "GetPhotoPanel")
    panel_pin = panel.find_result_pin()
    if not panel_pin.is_valid():
        panel_pin = d.try_pin(panel, "Panel", False)
    connect(panel_pin, pin_named(refresh, ("self",), True))
    connect(panel.find_then_pin(), refresh.find_execute_pin())
    chain.pin = changed.find_else_pin()
    photo = character_call(editor, chain, "GetLastPhoto")
    photo_pin = photo.find_result_pin()
    if not photo_pin.is_valid():
        photo_pin = d.try_pin(photo, "Photo", False)
    valid = call(editor, "/Script/Engine.KismetSystemLibrary.IsValid")
    connect(photo_pin, d.first_pin(valid, ("Object",), True))
    branch = editor.add_branch_node()
    connect(result_pin(valid), branch.find_condition_pin())
    chain.to(branch)
    brush = call(editor, "/Script/UMG.Image.SetBrushFromTexture")
    connect(get_var(editor, "GalImage"), pin_named(brush, ("self",), True))
    connect(photo_pin, d.first_pin(brush, ("Texture", "InTexture"), True))
    connect(branch.find_then_pin(), brush.find_execute_pin())
    chain.pin = brush.find_then_pin()
    chain.to(show_widget(editor, "GalImage", True))
    chain.to(show_widget(editor, "GalEmpty", False))
    empty = Chain(branch.find_else_pin())
    empty.to(show_widget(editor, "GalImage", False))
    empty.to(show_widget(editor, "GalEmpty", True))
    log("RefreshHud")


def wire_tick(widget):
    if "Tick" in [str(name) for name in LIB.list_events(widget)]:
        log("Tick override already present")
    node = LIB.add_event_override(widget, "Tick", unreal.IntPoint(0, 0))
    if node is None:
        raise RuntimeError("Tick override missing")
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(widget, "EventGraph")
    if graph_mentions(editor, "DeskFrame"):
        log("Tick already calls DeskFrame")
        return
    called = self_call(editor, "DeskFrame")
    connect(node.find_then_pin(), called.find_execute_pin())
    log("Tick calls DeskFrame")


BUTTONS = [
    ("IconTerm", "PIconTerm", "ClickTerm"),
    ("IconGallery", "PIconGallery", "ClickGallery"),
    ("IconEditor", "PIconEditor", "ClickEditor"),
    ("IconArchive", "PIconArchive", "ClickArchive"),
    ("StartButton", "PStart", "ClickStart"),
    ("DeskClick", "PDesk", "CloseMenu"),
    ("MenuTerm", "PMenuTerm", "OpenTerm"),
    ("MenuGallery", "PMenuGallery", "OpenGallery"),
    ("MenuEditor", "PMenuEditor", "OpenEditor"),
    ("MenuArchive", "PMenuArchive", "OpenArchive"),
    ("MenuStand", "PMenuStand", "StandUp"),
    ("GalOpen", "PGalOpen", "OpenEditor"),
    ("TitleTerm", "PTitleTerm", "FocusTerm"),
    ("TitleGallery", "PTitleGallery", "FocusGallery"),
    ("TitleEditor", "PTitleEditor", "FocusEditor"),
    ("TitleArchive", "PTitleArchive", "FocusArchive"),
]


def extra_buttons():
    rows = list(BUTTONS)
    for key, _title, _x, _y, _w, _h in d.WINDOWS:
        rows.append(("Task" + key, "PTask" + key, "Task" + key))
        rows.append(("Close" + key, "PClose" + key, "Close" + key))
        rows.append(("Min" + key, "PMin" + key, "Min" + key))
        rows.append(("Max" + key, "PMax" + key, "Max" + key))
    for index in range(6):
        rows.append(("File{0}".format(index), "PFile{0}".format(index), "ShowFile{0}".format(index)))
    return rows


def ensure_widget_members(widget):
    kind_bool = basic("bool")
    kind_real = basic("real")
    kind_str = basic("string")
    for _button, was_name, _func in extra_buttons():
        ensure_member(widget, was_name, kind_bool)
    for key, _title, _x, _y, _w, _h in d.WINDOWS:
        ensure_member(widget, "bOpen" + key, kind_bool)
        ensure_member(widget, "bMin" + key, kind_bool)
        ensure_member(widget, "bMax" + key, kind_bool)
    ensure_member(widget, "bMenu", kind_bool)
    ensure_member(widget, "LastIcon", kind_str)
    ensure_member(widget, "FrontKey", kind_str)
    ensure_member(widget, "LastSeenPhoto", kind_str)
    ensure_member(widget, "LastClickTime", kind_real)


def prepend_gate(character, func_name, when_true):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, func_name)
    if graph_mentions(editor, "CommandBuffer"):
        log(func_name + " already watches the command")
        return
    entry = editor.find_graph_entry_pin()
    old = unlink_exec(entry)
    if old is None:
        raise RuntimeError(func_name + " entry is loose")
    length = call(editor, "/Script/Engine.KismetStringLibrary.Len")
    connect(get_var(editor, "CommandBuffer"), d.first_pin(length, ("S", "SourceString", "Source"), True))
    room = editor.add_branch_node()
    compare = call(editor, "/Script/Engine.KismetMathLibrary.Greater_IntInt")
    connect(result_pin(length), pin_named(compare, ("A",), True))
    connect(literal_int(editor, 0), pin_named(compare, ("B",), True))
    connect(result_pin(compare), room.find_condition_pin())
    connect(entry, room.find_execute_pin())
    called = call(editor, CHARACTER_CLASS + ":" + when_true)
    connect(room.find_then_pin(), called.find_execute_pin())
    connect(room.find_else_pin(), old)
    log("gated " + func_name)


def input_pin(editor, name, kind):
    entry = editor.find_graph_entry_pin().get_owning_node()
    pin = entry.find_output_pin(name)
    if pin is not None and pin.is_valid():
        return pin
    editor.add_graph_input_parameter(name, kind)
    editor_name = entry.get_graph().get_name() if hasattr(entry, "get_graph") else None
    return None


def fresh_input(character, func_name, pin_name, kind):
    editor = clear_function(character, func_name)
    entry = editor.find_graph_entry_pin().get_owning_node()
    pin = entry.find_output_pin(pin_name)
    if pin is None or not pin.is_valid():
        editor.add_graph_input_parameter(pin_name, kind)
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, func_name)
        entry = editor.find_graph_entry_pin().get_owning_node()
        pin = entry.find_output_pin(pin_name)
    if pin is None or not pin.is_valid():
        raise RuntimeError(func_name + " missing " + pin_name)
    return editor, pin


def add_output(editor, name, kind):
    try:
        editor.add_graph_output_parameter(name, kind)
    except Exception as error:
        log("output kept {0}".format(str(error).splitlines()[0][:160]))


def finish_named(editor, chain, pin_name, value_pin):
    node = editor.add_return_node()
    connect(value_pin, d.first_pin(node, (pin_name, "ReturnValue"), True))
    chain.to(node)


def string_editor(character, name):
    editor = clear_function(character, name)
    add_output(editor, "Line", basic("string"))
    return unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, name)


def concat(editor, left, right):
    node = call(editor, "/Script/Engine.KismetStringLibrary.Concat_StrStr")
    connect(left, pin_named(node, ("A",), True))
    connect(right, pin_named(node, ("B",), True))
    return result_pin(node)


def as_int_string(editor, source):
    node = call(editor, "/Script/Engine.KismetStringLibrary.Conv_IntToString")
    connect(source, d.first_pin(node, ("InInt", "Int"), True))
    return result_pin(node)


def array_at(editor, array_pin, index_pin):
    node = call(editor, "/Script/Engine.KismetArrayLibrary.Array_Get")
    connect(array_pin, d.first_pin(node, ("TargetArray",), True))
    connect(index_pin, d.first_pin(node, ("Index", "Dimension 1"), True))
    return result_pin(node)


def build_clock(editor):
    fraction = call(editor, "/Script/Engine.KismetMathLibrary.Divide_DoubleDouble")
    connect(get_var(editor, "ElapsedSeconds"), pin_named(fraction, ("A",), True))
    connect(get_var(editor, "NightLengthSeconds"), pin_named(fraction, ("B",), True))
    capped = call(editor, "/Script/Engine.KismetMathLibrary.FMin")
    connect(result_pin(fraction), pin_named(capped, ("A",), True))
    one = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralDouble")
    set_value(one, "Value", "1.0")
    connect(result_pin(one), pin_named(capped, ("B",), True))

    def scaled(number):
        mul = call(editor, "/Script/Engine.KismetMathLibrary.Multiply_DoubleDouble")
        connect(result_pin(capped), pin_named(mul, ("A",), True))
        lit = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralDouble")
        set_value(lit, "Value", str(number))
        connect(result_pin(lit), pin_named(mul, ("B",), True))
        trunc = call(editor, "/Script/Engine.KismetMathLibrary.FTrunc")
        connect(result_pin(mul), d.first_pin(trunc, ("A", "InFloat"), True))
        return result_pin(trunc)

    hours = scaled(6.0)
    minutes = scaled(360.0)
    tens_raw = scaled(36.0)
    tens = call(editor, "/Script/Engine.KismetMathLibrary.Percent_IntInt")
    connect(tens_raw, pin_named(tens, ("A",), True))
    connect(literal_int(editor, 6), pin_named(tens, ("B",), True))
    units = call(editor, "/Script/Engine.KismetMathLibrary.Percent_IntInt")
    connect(minutes, pin_named(units, ("A",), True))
    connect(literal_int(editor, 10), pin_named(units, ("B",), True))
    text = concat(editor, literal_string(editor, "0"), as_int_string(editor, hours))
    text = concat(editor, text, literal_string(editor, ":"))
    text = concat(editor, text, as_int_string(editor, result_pin(tens)))
    text = concat(editor, text, as_int_string(editor, result_pin(units)))
    return text


def build_character_functions(character):
    ensure_member(character, "ArchiveDepth", basic("int"))
    ensure_member(character, "CommandBuffer", basic("string"))
    ensure_member(character, "DesktopReply", basic("string"))
    ensure_member(character, "bTermOpen", basic("bool"))
    desktop_class = unreal.EditorAssetLibrary.load_asset(DESKTOP_PATH).generated_class()
    ensure_member(character, "DesktopWidget", LIB.get_object_reference_type(desktop_class))

    editor, flag = fresh_input(character, "SetTermOpen", "Open", basic("bool"))
    stored = editor.add_set_member_variable_node("bTermOpen")
    connect(flag, pin_named(stored, ("bTermOpen",), True))
    connect(editor.find_graph_entry_pin(), stored.find_execute_pin())
    log("SetTermOpen")

    editor, letter = fresh_input(character, "AppendCommand", "Letter", basic("string"))
    desk = editor.add_branch_node()
    connect(editor.find_graph_entry_pin(), desk.find_execute_pin())
    connect(get_var(editor, "bDesk"), desk.find_condition_pin())
    opened = editor.add_branch_node()
    connect(desk.find_then_pin(), opened.find_execute_pin())
    connect(get_var(editor, "bTermOpen"), opened.find_condition_pin())
    joined = call(editor, "/Script/Engine.KismetStringLibrary.Concat_StrStr")
    connect(get_var(editor, "CommandBuffer"), pin_named(joined, ("A",), True))
    connect(letter, pin_named(joined, ("B",), True))
    stored = editor.add_set_member_variable_node("CommandBuffer")
    connect(result_pin(joined), pin_named(stored, ("CommandBuffer",), True))
    connect(opened.find_then_pin(), stored.find_execute_pin())
    log("AppendCommand")

    editor = clear_function(character, "ChopCommand")
    chopped = call(editor, "/Script/Engine.KismetStringLibrary.LeftChop")
    connect(get_var(editor, "CommandBuffer"), d.first_pin(chopped, ("SourceString", "S"), True))
    connect(literal_int(editor, 1), d.first_pin(chopped, ("Count", "InCount"), True))
    stored = editor.add_set_member_variable_node("CommandBuffer")
    connect(result_pin(chopped), pin_named(stored, ("CommandBuffer",), True))
    connect(editor.find_graph_entry_pin(), stored.find_execute_pin())
    log("ChopCommand")

    editor = clear_function(character, "RaiseArchive")
    greater = call(editor, "/Script/Engine.KismetMathLibrary.Greater_IntInt")
    connect(get_var(editor, "StageIndex"), pin_named(greater, ("A",), True))
    connect(get_var(editor, "ArchiveDepth"), pin_named(greater, ("B",), True))
    branch = editor.add_branch_node()
    connect(result_pin(greater), branch.find_condition_pin())
    connect(editor.find_graph_entry_pin(), branch.find_execute_pin())
    stored = editor.add_set_member_variable_node("ArchiveDepth")
    connect(get_var(editor, "StageIndex"), pin_named(stored, ("ArchiveDepth",), True))
    connect(branch.find_then_pin(), stored.find_execute_pin())
    log("RaiseArchive")

    editor = clear_function(character, "GetArchiveDepth")
    add_output(editor, "Value", basic("int"))
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "GetArchiveDepth")
    finish_named(editor, Chain(editor.find_graph_entry_pin()), "Value", get_var(editor, "ArchiveDepth"))
    log("GetArchiveDepth")

    for name, member in (
        ("CodeLine", "CodeBuffer"),
        ("CommandLine", "CommandBuffer"),
        ("ReplyLine", "DesktopReply"),
        ("GetLastPhotoId", "LastPhotoId"),
    ):
        editor = string_editor(character, name)
        finish_named(editor, Chain(editor.find_graph_entry_pin()), "Line", get_var(editor, member))
        log(name)

    editor = string_editor(character, "ClockLine")
    finish_named(editor, Chain(editor.find_graph_entry_pin()), "Line", build_clock(editor))
    log("ClockLine")

    editor = string_editor(character, "StatusLine")
    plus = call(editor, "/Script/Engine.KismetMathLibrary.Add_IntInt")
    connect(get_var(editor, "StageIndex"), pin_named(plus, ("A",), True))
    connect(literal_int(editor, 1), pin_named(plus, ("B",), True))
    text = concat(editor, literal_string(editor, "ЭТАП "), as_int_string(editor, result_pin(plus)))
    text = concat(editor, text, literal_string(editor, "/5  "))
    text = concat(editor, text, build_clock(editor))
    text = concat(editor, text, literal_string(editor, "  ОШИБОК "))
    text = concat(editor, text, as_int_string(editor, get_var(editor, "ErrorCount")))
    finish_named(editor, Chain(editor.find_graph_entry_pin()), "Line", text)
    log("StatusLine")

    editor = string_editor(character, "HintLine")
    chain = Chain(editor.find_graph_entry_pin())
    over = call(editor, "/Script/Engine.KismetMathLibrary.Greater_IntInt")
    connect(get_var(editor, "StageIndex"), pin_named(over, ("A",), True))
    connect(literal_int(editor, 4), pin_named(over, ("B",), True))
    branch = editor.add_branch_node()
    connect(result_pin(over), branch.find_condition_pin())
    chain.to(branch)
    finish_named(editor, Chain(branch.find_then_pin()), "Line", literal_string(editor, ""))
    ident = array_at(editor, get_var(editor, "DeckIds"), get_var(editor, "StageIndex"))
    pending = branch.find_else_pin()
    for key, words in d.HINTS.items():
        same = call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
        connect(ident, pin_named(same, ("A",), True))
        connect(literal_string(editor, key), pin_named(same, ("B",), True))
        choice = editor.add_branch_node()
        connect(result_pin(same), choice.find_condition_pin())
        connect(pending, choice.find_execute_pin())
        finish_named(editor, Chain(choice.find_then_pin()), "Line", literal_string(editor, words))
        pending = choice.find_else_pin()
    finish_named(editor, Chain(pending), "Line", literal_string(editor, ""))
    log("HintLine")

    editor = string_editor(character, "AfterLine")
    chain = Chain(editor.find_graph_entry_pin())
    failed = editor.add_branch_node()
    connect(get_var(editor, "bErrorOn"), failed.find_condition_pin())
    chain.to(failed)
    finish_named(editor, Chain(failed.find_then_pin()), "Line", literal_string(editor, d.ERROR))
    pending = failed.find_else_pin()
    for index, words in d.AFTERS.items():
        same = call(editor, "/Script/Engine.KismetMathLibrary.EqualEqual_IntInt")
        connect(get_var(editor, "StageIndex"), pin_named(same, ("A",), True))
        connect(literal_int(editor, index), pin_named(same, ("B",), True))
        choice = editor.add_branch_node()
        connect(result_pin(same), choice.find_condition_pin())
        connect(pending, choice.find_execute_pin())
        finish_named(editor, Chain(choice.find_then_pin()), "Line", literal_string(editor, words))
        pending = choice.find_else_pin()
    finish_named(editor, Chain(pending), "Line", literal_string(editor, ""))
    log("AfterLine")

    editor = string_editor(character, "DevelopLine")
    chain = Chain(editor.find_graph_entry_pin())
    photo_ok = call(editor, "/Script/Engine.KismetSystemLibrary.IsValid")
    connect(get_var(editor, "LastPhoto"), d.first_pin(photo_ok, ("Object",), True))
    branch = editor.add_branch_node()
    connect(result_pin(photo_ok), branch.find_condition_pin())
    chain.to(branch)
    finish_named(editor, Chain(branch.find_else_pin()), "Line", literal_string(editor, "Проявлено: нет"))
    found = call(editor, "/Script/Engine.KismetArrayLibrary.Array_Find")
    connect(get_var(editor, "ClueIds"), d.first_pin(found, ("TargetArray",), True))
    connect(get_var(editor, "LastPhotoId"), d.first_pin(found, ("ItemToFind", "Item"), True))
    missing = call(editor, "/Script/Engine.KismetMathLibrary.Less_IntInt")
    connect(result_pin(found), pin_named(missing, ("A",), True))
    connect(literal_int(editor, 0), pin_named(missing, ("B",), True))
    known = editor.add_branch_node()
    connect(result_pin(missing), known.find_condition_pin())
    connect(branch.find_then_pin(), known.find_execute_pin())
    finish_named(editor, Chain(known.find_then_pin()), "Line", literal_string(editor, "Проявлено: нет"))
    target_b = array_at(editor, get_var(editor, "ClueBright"), result_pin(found))
    target_c = array_at(editor, get_var(editor, "ClueContrast"), result_pin(found))
    panel = get_var(editor, "PhotoPanelWidget")
    bright = call(editor, PHOTO_PATH + ".WBP_PhotoPanel_C:SliderBright")
    contrast = call(editor, PHOTO_PATH + ".WBP_PhotoPanel_C:SliderContrast")
    connect(panel, pin_named(bright, ("self",), True))
    connect(panel, pin_named(contrast, ("self",), True))

    def near(source, target):
        gap = call(editor, "/Script/Engine.KismetMathLibrary.Subtract_DoubleDouble")
        connect(source, pin_named(gap, ("A",), True))
        connect(target, pin_named(gap, ("B",), True))
        absolute = call(editor, "/Script/Engine.KismetMathLibrary.Abs")
        connect(result_pin(gap), d.first_pin(absolute, ("A", "InDouble"), True))
        check = call(editor, "/Script/Engine.KismetMathLibrary.LessEqual_DoubleDouble")
        connect(result_pin(absolute), pin_named(check, ("A",), True))
        limit = call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralDouble")
        set_value(limit, "Value", "0.05")
        connect(result_pin(limit), pin_named(check, ("B",), True))
        return result_pin(check)

    both = bool_and(editor, near(result_pin(bright), target_b), near(result_pin(contrast), target_c))
    ready = editor.add_branch_node()
    connect(both, ready.find_condition_pin())
    connect(known.find_else_pin(), ready.find_execute_pin())
    finish_named(editor, Chain(ready.find_then_pin()), "Line", literal_string(editor, "Проявлено: да"))
    finish_named(editor, Chain(ready.find_else_pin()), "Line", literal_string(editor, "Проявлено: нет"))
    log("DevelopLine")

    editor = clear_function(character, "GetLastPhoto")
    try:
        editor.remove_graph_output_parameter("Photo")
    except Exception:
        pass
    add_output(editor, "Photo", LIB.get_member_variable_type(character, "LastPhoto"))
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "GetLastPhoto")
    finish_named(editor, Chain(editor.find_graph_entry_pin()), "Photo", get_var(editor, "LastPhoto"))
    log("GetLastPhoto")

    editor = clear_function(character, "GetPhotoPanel")
    try:
        editor.remove_graph_output_parameter("Panel")
    except Exception:
        pass
    add_output(editor, "Panel", LIB.get_member_variable_type(character, "PhotoPanelWidget"))
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "GetPhotoPanel")
    finish_named(editor, Chain(editor.find_graph_entry_pin()), "Panel", get_var(editor, "PhotoPanelWidget"))
    log("GetPhotoPanel")

    compiled = LIB.compile_blueprint(character)
    log("lines compile " + str(compiled))
    editor = clear_function(character, "RunCommand")
    chain = Chain(editor.find_graph_entry_pin())
    lowered = call(editor, "/Script/Engine.KismetStringLibrary.ToLower")
    connect(get_var(editor, "CommandBuffer"), d.first_pin(lowered, ("SourceString", "S"), True))
    cleared = editor.add_set_member_variable_node("CommandBuffer")
    connect(literal_string(editor, ""), pin_named(cleared, ("CommandBuffer",), True))
    chain.to(cleared)
    current = chain.pin
    for word, words in (("help", "help\nhint\nlog"), ("hint", "")):
        same = call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
        connect(result_pin(lowered), pin_named(same, ("A",), True))
        connect(literal_string(editor, word), pin_named(same, ("B",), True))
        choice = editor.add_branch_node()
        connect(result_pin(same), choice.find_condition_pin())
        connect(current, choice.find_execute_pin())
        stored = editor.add_set_member_variable_node("DesktopReply")
        if word == "hint":
            hinted = call(editor, CHARACTER_CLASS + ":HintLine")
            source = hinted.find_result_pin()
            if not source.is_valid():
                source = d.try_pin(hinted, "Line", False)
        else:
            source = literal_string(editor, words)
        connect(source, pin_named(stored, ("DesktopReply",), True))
        connect(choice.find_then_pin(), stored.find_execute_pin())
        current = choice.find_else_pin()
    same = call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    connect(result_pin(lowered), pin_named(same, ("A",), True))
    connect(literal_string(editor, "log"), pin_named(same, ("B",), True))
    choice = editor.add_branch_node()
    connect(result_pin(same), choice.find_condition_pin())
    connect(current, choice.find_execute_pin())
    pending = choice.find_then_pin()
    for index, words in enumerate(d.LOGS):
        matched = call(editor, "/Script/Engine.KismetMathLibrary.EqualEqual_IntInt")
        connect(get_var(editor, "ArchiveDepth"), pin_named(matched, ("A",), True))
        connect(literal_int(editor, index), pin_named(matched, ("B",), True))
        pick = editor.add_branch_node()
        connect(result_pin(matched), pick.find_condition_pin())
        connect(pending, pick.find_execute_pin())
        stored = editor.add_set_member_variable_node("DesktopReply")
        connect(literal_string(editor, words), pin_named(stored, ("DesktopReply",), True))
        connect(pick.find_then_pin(), stored.find_execute_pin())
        pending = pick.find_else_pin()
    stored = editor.add_set_member_variable_node("DesktopReply")
    connect(literal_string(editor, d.LOGS[-1]), pin_named(stored, ("DesktopReply",), True))
    connect(pending, stored.find_execute_pin())
    unknown = editor.add_set_member_variable_node("DesktopReply")
    connect(literal_string(editor, "неизвестная команда"), pin_named(unknown, ("DesktopReply",), True))
    connect(choice.find_else_pin(), unknown.find_execute_pin())
    log("RunCommand")


def build_max(widget, key):
    editor = clear_function(widget, "Max" + key)
    chain = Chain(editor.find_graph_entry_pin())
    flipped = editor.add_set_member_variable_node("bMax" + key)
    connect(bool_not(editor, get_var(editor, "bMax" + key)), pin_named(flipped, ("bMax" + key,), True))
    chain.to(flipped)
    log("Max" + key)


def build_sliders(panel):
    for func_name, var_name in (("SliderBright", "BrightnessSlider"), ("SliderContrast", "ContrastSlider")):
        editor = clear_function(panel, func_name)
        add_output(editor, "Value", basic("real"))
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(panel, func_name)
        value = call(editor, "/Script/UMG.Slider.GetValue")
        connect(get_var(editor, var_name), pin_named(value, ("self",), True))
        finish_named(editor, Chain(editor.find_graph_entry_pin()), "Value", result_pin(value))
        log(func_name)


def build_attach(widget):
    editor = clear_function(widget, "AttachPhoto")
    chain = Chain(editor.find_graph_entry_pin())
    panel = character_call(editor, chain, "GetPhotoPanel")
    panel_pin = panel.find_result_pin()
    if not panel_pin.is_valid():
        panel_pin = d.try_pin(panel, "Panel", False)
    valid = call(editor, "/Script/Engine.KismetSystemLibrary.IsValid")
    connect(panel_pin, d.first_pin(valid, ("Object",), True))
    branch = editor.add_branch_node()
    connect(result_pin(valid), branch.find_condition_pin())
    chain.to(branch)
    removed = call(editor, "/Script/UMG.Widget.RemoveFromParent")
    connect(panel_pin, pin_named(removed, ("self",), True))
    connect(branch.find_then_pin(), removed.find_execute_pin())
    added = call(editor, "/Script/UMG.PanelWidget.AddChild")
    connect(get_var(editor, "EditorHost"), pin_named(added, ("self",), True))
    connect(panel_pin, d.first_pin(added, ("Content",), True))
    connect(removed.find_then_pin(), added.find_execute_pin())
    shown = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(panel_pin, pin_named(shown, ("self",), True))
    set_value(shown, "InVisibility", "Visible")
    connect(added.find_then_pin(), shown.find_execute_pin())
    active = call(editor, "/Script/UMG.WidgetSwitcher.SetActiveWidgetIndex")
    connect(get_var(editor, "EditorHost"), pin_named(active, ("self",), True))
    set_value(active, "Index", "0")
    connect(shown.find_then_pin(), active.find_execute_pin())
    log("AttachPhoto")


def widget_flag(editor, member, shown):
    node = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(get_var(editor, member), pin_named(node, ("self",), True))
    set_value(node, "InVisibility", "Visible" if shown else "Collapsed")
    return node


def build_desk_hooks(character):
    editor = clear_function(character, "ShowDesktop")
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(call(editor, CHARACTER_CLASS + ":HideTerminal"))
    chain.to(call(editor, CHARACTER_CLASS + ":HideDeskPanels"))
    valid = call(editor, "/Script/Engine.KismetSystemLibrary.IsValid")
    connect(get_var(editor, "DesktopWidget"), d.first_pin(valid, ("Object",), True))
    branch = editor.add_branch_node()
    connect(result_pin(valid), branch.find_condition_pin())
    chain.to(branch)
    shown = widget_flag(editor, "DesktopWidget", True)
    connect(branch.find_then_pin(), shown.find_execute_pin())
    created = call(editor, "/Script/UMG.WidgetBlueprintLibrary.Create")
    bind_world(editor, created)
    controller = call(editor, "/Script/Engine.GameplayStatics.GetPlayerController")
    bind_world(editor, controller)
    set_value(controller, "PlayerIndex", "0")
    connect(result_pin(controller), d.first_pin(created, ("OwningPlayer",), True))
    set_value(created, "WidgetType", DESKTOP_PATH + ".WBP_Desktop_C")
    stored = editor.add_set_member_variable_node("DesktopWidget")
    connect(result_pin(created), pin_named(stored, ("DesktopWidget",), True))
    added = call(editor, "/Script/UMG.UserWidget.AddToViewport")
    connect(result_pin(stored), pin_named(added, ("self",), True))
    set_value(added, "ZOrder", "20")
    connect(branch.find_else_pin(), created.find_execute_pin())
    connect(created.find_then_pin(), stored.find_execute_pin())
    connect(stored.find_then_pin(), added.find_execute_pin())
    for pin in (shown.find_then_pin(), added.find_then_pin()):
        attach = call(editor, DESKTOP_PATH + ".WBP_Desktop_C:AttachPhoto")
        connect(get_var(editor, "DesktopWidget"), pin_named(attach, ("self",), True))
        connect(pin, attach.find_execute_pin())
    log("ShowDesktop")

    editor = clear_function(character, "HideDesktop")
    chain = Chain(editor.find_graph_entry_pin())
    valid = call(editor, "/Script/Engine.KismetSystemLibrary.IsValid")
    connect(get_var(editor, "DesktopWidget"), d.first_pin(valid, ("Object",), True))
    branch = editor.add_branch_node()
    connect(result_pin(valid), branch.find_condition_pin())
    chain.to(branch)
    hidden = widget_flag(editor, "DesktopWidget", False)
    connect(branch.find_then_pin(), hidden.find_execute_pin())
    log("HideDesktop")

    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EnterDesk")
    if not graph_mentions(editor, "ShowDesktop"):
        Chain(tail_pin(editor)).to(call(editor, CHARACTER_CLASS + ":ShowDesktop"))
        log("EnterDesk shows the desktop")
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "ExitDesk")
    if not graph_mentions(editor, "HideDesktop"):
        Chain(tail_pin(editor)).to(call(editor, CHARACTER_CLASS + ":HideDesktop"))
        log("ExitDesk hides the desktop")


def mapping_list(context):
    data = context.get_editor_property("default_key_mappings")
    return data, list(data.get_editor_property("mappings"))


def drop_key(context, action, key_name):
    data, mappings = mapping_list(context)
    kept = []
    for mapping in mappings:
        existing = mapping.get_editor_property("action")
        key = str(mapping.get_editor_property("key").get_editor_property("key_name"))
        if existing == action and key == key_name:
            log("removed " + key_name)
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


def input_bound(character, action):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    try:
        nodes = list(event_editor.list_nodes_of_class(unreal.K2Node_EnhancedInputAction))
    except TypeError:
        nodes = []
        event_editor.list_nodes_of_class(nodes, unreal.K2Node_EnhancedInputAction)
    for node in nodes:
        try:
            if node.get_editor_property("InputAction") == action:
                return True
        except Exception:
            if action.get_name() in str(node.get_node_title()):
                return True
    return False


def wire_letter(character, action, letter):
    if input_bound(character, action):
        log("letter already bound " + letter)
        return
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    matches = [str(name) for name in event_editor.list_available_nodes([]) if action.get_name() in str(name)]
    if not matches:
        raise RuntimeError("input event missing " + action.get_name())
    node = event_editor.create_node_from_name(matches[0], unreal.Vector2D(0.0, 0.0), [])
    try:
        node.set_editor_property("InputAction", action)
    except Exception:
        log("input node keeps " + action.get_name())
    called = call(event_editor, CHARACTER_CLASS + ":AppendCommand")
    set_value(called, "Letter", letter.lower())
    connect(d.first_pin(node, ("Triggered",), False), called.find_execute_pin())
    log("wired " + letter)


def gate_digit(character):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "TypeDigit")
    if graph_mentions(editor, "CommandBuffer"):
        log("TypeDigit already watches the command")
        return
    entry = editor.find_graph_entry_pin()
    old = unlink_exec(entry)
    digit = entry.get_owning_node().find_output_pin("Digit")
    length = call(editor, "/Script/Engine.KismetStringLibrary.Len")
    connect(get_var(editor, "CommandBuffer"), d.first_pin(length, ("S", "SourceString", "Source"), True))
    room = editor.add_branch_node()
    compare = call(editor, "/Script/Engine.KismetMathLibrary.Greater_IntInt")
    connect(result_pin(length), pin_named(compare, ("A",), True))
    connect(literal_int(editor, 0), pin_named(compare, ("B",), True))
    connect(result_pin(compare), room.find_condition_pin())
    connect(entry, room.find_execute_pin())
    called = call(editor, CHARACTER_CLASS + ":AppendCommand")
    connect(digit, d.first_pin(called, ("Letter",), True))
    connect(room.find_then_pin(), called.find_execute_pin())
    connect(room.find_else_pin(), old)
    log("gated TypeDigit")


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nlogic\n")
    widget = d.create_desktop_asset()
    d.build_tree(widget)
    compiled = LIB.compile_blueprint(widget)
    log("tree compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    widget = unreal.EditorAssetLibrary.load_asset(DESKTOP_PATH)
    ensure_widget_members(widget)
    panel = unreal.EditorAssetLibrary.load_asset(PHOTO_PATH)
    build_sliders(panel)
    compiled = LIB.compile_blueprint(panel)
    log("slider compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(panel)
    character = unreal.EditorAssetLibrary.load_asset(d.CHARACTER_PATH)
    build_character_functions(character)
    compiled = LIB.compile_blueprint(character)
    log("character early compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    build_attach(widget)
    for key, _title, _x, _y, _w, _h in d.WINDOWS:
        build_focus(widget, key)
        build_open(widget, key)
        build_close(widget, key)
        build_min(widget, key)
        build_max(widget, key)
        build_task(widget, key)
        build_icon(widget, key)
    build_menu(widget)
    for index in range(6):
        build_file(widget, index)
    build_refresh(widget)
    build_tick(widget, extra_buttons())
    wire_tick(widget)
    compiled = LIB.compile_blueprint(widget)
    log("widget compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    character = unreal.EditorAssetLibrary.load_asset(d.CHARACTER_PATH)
    build_desk_hooks(character)
    context = unreal.EditorAssetLibrary.load_asset(IMC_PATH)
    stand = unreal.EditorAssetLibrary.load_asset(ACTION_DIR + "/IA_Stand")
    drop_key(context, stand, "Q")
    ensure_key(context, stand, "Escape")
    for letter in "abcdefghijklmnopqrstuvwxyz":
        action = ensure_action("IA_Letter" + letter.upper())
        ensure_key(context, action, letter.upper())
        wire_letter(character, action, letter)
    unreal.EditorAssetLibrary.save_loaded_asset(context)
    gate_digit(character)
    prepend_gate(character, "CommitCode", "RunCommand")
    prepend_gate(character, "EraseDigit", "ChopCommand")
    compiled = LIB.compile_blueprint(character)
    log("character compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("desktop logic saved")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
        raise
