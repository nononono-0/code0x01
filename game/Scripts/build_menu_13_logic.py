# Slice 13. Character flow: boot, menu, pause, report. Widgets are polled, not given graphs.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\menu13_logic.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CLASS = CHAR + ".BP_FirstPersonCharacter_C"
LIB = unreal.BlueprintEditorLibrary
MATH = "/Script/Engine.KismetMathLibrary."
SYS = "/Script/Engine.KismetSystemLibrary."
STR = "/Script/Engine.KismetStringLibrary."
UMG = "/Script/UMG."


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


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


def member_names(blueprint):
    return [str(name) for name in LIB.list_member_variable_names(blueprint)]


def basic(name):
    kind = LIB.get_basic_type_by_name(name)
    if kind is None:
        raise RuntimeError("no type " + name)
    return kind


def ensure_member(blueprint, name, type_object):
    if name in member_names(blueprint):
        return
    if not LIB.add_member_variable(blueprint, name, type_object):
        raise RuntimeError("failed member " + name)
    log("member " + name)


def struct_type(struct_name):
    struct = unreal.load_object(None, "/Script/CoreUObject." + struct_name)
    if struct is None:
        raise RuntimeError("no struct " + struct_name)
    return LIB.get_struct_type(struct)


def force_struct(blueprint, name, struct_name):
    kind = struct_type(struct_name)
    if name not in member_names(blueprint):
        ensure_member(blueprint, name, kind)
        return
    LIB.change_member_variable_type(blueprint, name, kind)
    log("retype " + name + " " + struct_name)


def editor_of(blueprint, name):
    return unreal.BlueprintGraphEditor.get_graph_editor_by_name(blueprint, name)


def clear_function(blueprint, name):
    names = [str(item) for item in LIB.list_graph_names(blueprint)]
    if name not in names:
        editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(blueprint, name)
        log("created " + name)
        return editor
    editor = editor_of(blueprint, name)
    entry = editor.find_graph_entry_pin().get_owning_node().get_name()
    editor.remove_nodes([node for node in all_nodes(editor) if node.get_name() != entry])
    log("cleared " + name)
    return editor


def self_pin(editor):
    for name in editor.list_available_nodes([]):
        short = str(name).split("|")[-1].lower().replace(" ", "")
        if short in ("self", "this", "себя", "ссылканасебя", "получитьссылкунасебя"):
            node = editor.create_node_from_name(str(name), unreal.Vector2D(0, 0), [])
            pin = try_pin(node, "self", False) or try_pin(node, "ReturnValue", False)
            if pin is not None:
                return pin
    raise RuntimeError("no self node")


def bind_world(editor, node):
    world = node.find_input_pin("WorldContextObject")
    if world.is_valid() and not world.list_connected_pins():
        connect(self_pin(editor), world)


def get_var(editor, name):
    return result_pin(editor.add_get_member_variable_node(name))


def set_var(editor, name, value_pin):
    node = editor.add_set_member_variable_node(name)
    connect(value_pin, pin_named(node, name))
    return node


def literal(editor, path, value):
    node = call(editor, path)
    set_value(node, "Value", value)
    return result_pin(node)


def lit_int(editor, number):
    return literal(editor, SYS + "MakeLiteralInt", str(number))


def lit_bool(editor, flag):
    return literal(editor, SYS + "MakeLiteralBool", "true" if flag else "false")


def lit_real(editor, number):
    return literal(editor, SYS + "MakeLiteralDouble", str(number))


def lit_str(editor, text):
    return literal(editor, SYS + "MakeLiteralString", text)


def player_controller(editor):
    node = call(editor, "/Script/Engine.GameplayStatics.GetPlayerController")
    bind_world(editor, node)
    set_value(node, "PlayerIndex", "0")
    return node


def dynamic_cast(editor, class_object):
    options = []
    for name in editor.list_available_nodes([]):
        text = str(name)
        low = text.lower()
        if "cast" in low or "привед" in low:
            options.append(text)
    if not options:
        raise RuntimeError("no cast node")
    node = editor.create_node_from_name(options[0], unreal.Vector2D(0, 0), [])
    base = unreal.load_class(None, "/Script/CoreUObject.Object")
    editor.retarget_node_class(node, base, class_object)
    return node


def cast_out(node):
    then_pin = node.find_then_pin()
    for pin in node.list_output_pins():
        if pin == then_pin:
            continue
        name = str(pin.get_pin_name()).lower()
        if name in ("then", "execute") or "fail" in name or "else" in name:
            continue
        return pin
    raise RuntimeError("cast output missing")


class Fan(object):
    def __init__(self, pins):
        self.pins = [pin for pin in pins if pin is not None and pin.is_valid()]

    def to(self, node):
        target = node.find_execute_pin()
        for pin in self.pins:
            connect(pin, target)
        nxt = node.find_then_pin()
        self.pins = [nxt] if nxt.is_valid() else []
        return node


GETTERS = {}


def index_getters(editor):
    GETTERS.clear()
    for name in editor.list_available_nodes([]):
        text = str(name)
        if "Получить" in text and "WBP" in text:
            GETTERS[text] = text
    log("getters " + str(len(GETTERS)))


def find_getter(var_name):
    tail = "Получить" + var_name
    matches = [name for name in GETTERS if name.endswith(tail)]
    if len(matches) != 1:
        raise RuntimeError("getter {0} -> {1}".format(var_name, ", ".join(matches[:6])))
    return matches[0]


# Text, borders and boxes are not blueprint variables in this editor build.
# Reach them from a sibling that is: parent, then child index.
WALKS = {
    "TxtBios": ("BarBoot", ("up", ("at", 1))),
    "TxtLogo": ("BarBoot", ("up", ("at", 2))),
    "Sheet": ("SldSound", ("up", "up")),
    "TxtTitle": ("SldSound", ("up", ("at", 0))),
    "TxtBody": ("SldSound", ("up", ("at", 1))),
    "LblSound": ("SldSound", ("up", ("at", 2))),
    "LblMouse": ("SldSound", ("up", ("at", 4))),
    "BoxKeys": ("BtnGo", ("up",)),
    "BoxTune": ("BtnGo", ("up", "up", ("at", 2))),
    "BtnYesText": ("BtnYes", (("at", 0),)),
    "TxtTitleR": ("BtnAgain", ("up", ("at", 1))),
    "TxtLineA": ("BtnAgain", ("up", ("at", 2))),
    "TxtLineB": ("BtnAgain", ("up", ("at", 3))),
    "TxtStats": ("BtnAgain", ("up", ("at", 4))),
}


def widget_getter(editor, parent_pin, name):
    node = editor.create_node_from_name(find_getter(name), unreal.Vector2D(0, 0), [])
    linked = False
    for pin in node.list_input_pins():
        low = str(pin.get_pin_name()).lower()
        if "exec" in low or low in ("then", "execute"):
            continue
        connect(parent_pin, pin)
        linked = True
        break
    if not linked:
        raise RuntimeError("getter has no target " + name)
    return result_pin(node)


def walk_widget(editor, parent_pin, name):
    anchor, steps = WALKS[name]
    pin = widget_getter(editor, parent_pin, anchor)
    for step in steps:
        if step == "up":
            node = call(editor, UMG + "Widget.GetParent")
            connect(pin, pin_named(node, "self"))
            pin = result_pin(node)
            continue
        node = call(editor, UMG + "PanelWidget.GetChildAt")
        connect(pin, pin_named(node, "self"))
        set_value(node, "Index", str(step[1]))
        pin = result_pin(node)
    return pin


def named_widget(editor, parent_pin, name):
    if name in WALKS:
        return walk_widget(editor, parent_pin, name)
    return widget_getter(editor, parent_pin, name)


def show_named(editor, parent_pin, name, shown):
    node = call(editor, UMG + "Widget.SetVisibility")
    connect(named_widget(editor, parent_pin, name), pin_named(node, "self"))
    set_value(node, "InVisibility", "Visible" if shown else "Collapsed")
    return node


def set_named_text(editor, parent_pin, name, text_pin):
    cast = dynamic_cast(editor, unreal.TextBlock.static_class())
    connect(named_widget(editor, parent_pin, name), first_pin(cast, ("Object",), True))
    converted = call(editor, "/Script/Engine.KismetTextLibrary.Conv_StringToText")
    connect(text_pin, first_pin(converted, ("InString", "SourceString"), True))
    writer = call(editor, UMG + "TextBlock.SetText")
    connect(cast_out(cast), pin_named(writer, "self"))
    connect(result_pin(converted), first_pin(writer, ("InText", "Text"), True))
    return cast, writer


def timer_set(editor, function_name, seconds_pin, looping):
    node = call(editor, SYS + "K2_SetTimer")
    bind_world(editor, node)
    object_pin = node.find_input_pin("Object")
    if object_pin.is_valid():
        connect(self_pin(editor), object_pin)
    set_value(node, "FunctionName", function_name)
    connect(seconds_pin, pin_named(node, "Time"))
    set_value(node, "bLooping", "true" if looping else "false")
    return node


def timer_clear(editor, function_name):
    node = call(editor, SYS + "K2_ClearTimer")
    bind_world(editor, node)
    object_pin = node.find_input_pin("Object")
    if object_pin.is_valid():
        connect(self_pin(editor), object_pin)
    set_value(node, "FunctionName", function_name)
    return node


def now_pin(editor):
    node = call(editor, SYS + "GetGameTimeInSeconds")
    bind_world(editor, node)
    return result_pin(node)


def compare_int(editor, left, right, op):
    node = call(editor, MATH + op)
    connect(left, pin_named(node, "A"))
    connect(right, pin_named(node, "B"))
    return result_pin(node)


def phase_is(editor, number):
    return compare_int(editor, get_var(editor, "GamePhase"), lit_int(editor, number), "EqualEqual_IntInt")


def cursor_and_mode(editor, show, game_only):
    controller = player_controller(editor)
    cursor = editor.create_node_from_name(
        "Класс|PlayerController|ЗадатьShowMouseCursor", unreal.Vector2D(0, 0), []
    )
    connect(result_pin(controller), pin_named(cursor, "self"))
    set_value(cursor, "bShowMouseCursor", "true" if show else "false")
    path = UMG + "WidgetBlueprintLibrary." + ("SetInputMode_GameOnly" if game_only else "SetInputMode_GameAndUIEx")
    mode = call(editor, path)
    bind_world(editor, mode)
    player = first_pin(mode, ("PlayerController", "Target"), True)
    connect(result_pin(controller), player)
    if not game_only:
        lock = try_pin(mode, "InMouseLockMode", True)
        if lock is not None:
            lock.set_pin_value("DoNotLock")
        hide = try_pin(mode, "bHideCursorDuringCapture", True)
        if hide is not None:
            hide.set_pin_value("false")
    return cursor, mode


def ignore_pair(editor, flag):
    move = call(editor, "/Script/Engine.Controller.SetIgnoreMoveInput")
    look = call(editor, "/Script/Engine.Controller.SetIgnoreLookInput")
    controller = player_controller(editor)
    for node in (move, look):
        connect(result_pin(controller), pin_named(node, "self"))
        set_value(node, "bNewMoveInput" if node is move else "bNewLookInput", "true" if flag else "false")
    return move, look


def reset_ignore(editor):
    move = call(editor, "/Script/Engine.Controller.ResetIgnoreMoveInput")
    look = call(editor, "/Script/Engine.Controller.ResetIgnoreLookInput")
    controller = player_controller(editor)
    for node in (move, look):
        connect(result_pin(controller), pin_named(node, "self"))
    return move, look


def button_pressed(editor, parent_pin, name):
    cast = dynamic_cast(editor, unreal.Button.static_class())
    connect(named_widget(editor, parent_pin, name), first_pin(cast, ("Object",), True))
    pressed = call(editor, UMG + "Button.IsPressed")
    connect(cast_out(cast), pin_named(pressed, "self"))
    return cast, result_pin(pressed)


def click_step(editor, fan, parent_pin, widget_name, hold_name):
    cast, pressed = button_pressed(editor, parent_pin, widget_name)
    fan.to(cast)
    old = get_var(editor, hold_name)
    negated = call(editor, MATH + "Not_PreBool")
    connect(old, pin_named(negated, "A"))
    both = call(editor, MATH + "BooleanAND")
    connect(pressed, pin_named(both, "A"))
    connect(result_pin(negated), pin_named(both, "B"))
    branch = editor.add_branch_node()
    connect(result_pin(both), branch.find_condition_pin())
    fan.to(branch)
    yes = Fan([branch.find_then_pin()])
    yes.to(set_var(editor, hold_name, lit_bool(editor, True)))
    no = Fan([branch.find_else_pin()])
    no.to(set_var(editor, hold_name, pressed))
    return yes, no


def hide_widget(editor, var_name):
    return show_var(editor, var_name, False)


def show_var(editor, var_name, shown):
    node = call(editor, UMG + "Widget.SetVisibility")
    connect(get_var(editor, var_name), pin_named(node, "self"))
    set_value(node, "InVisibility", "Visible" if shown else "Collapsed")
    return node


def ensure_widget(editor, fan, var_name, asset_path, z_order):
    valid = call(editor, SYS + "IsValid")
    connect(get_var(editor, var_name), first_pin(valid, ("Object",), True))
    branch = editor.add_branch_node()
    connect(result_pin(valid), branch.find_condition_pin())
    fan.to(branch)
    created = call(editor, UMG + "WidgetBlueprintLibrary.Create")
    bind_world(editor, created)
    controller = player_controller(editor)
    connect(result_pin(controller), first_pin(created, ("OwningPlayer",), True))
    set_value(created, "WidgetType", asset_path)
    widget_class = unreal.EditorAssetLibrary.load_blueprint_class(asset_path.split(".")[0])
    cast = dynamic_cast(editor, widget_class)
    connect(result_pin(created), first_pin(cast, ("Object",), True))
    stored = set_var(editor, var_name, cast_out(cast))
    added = call(editor, UMG + "UserWidget.AddToViewport")
    connect(get_var(editor, var_name), pin_named(added, "self"))
    set_value(added, "ZOrder", str(z_order))
    hidden = hide_widget(editor, var_name)
    connect(branch.find_else_pin(), created.find_execute_pin())
    connect(created.find_then_pin(), cast.find_execute_pin())
    connect(cast.find_then_pin(), stored.find_execute_pin())
    connect(stored.find_then_pin(), added.find_execute_pin())
    connect(added.find_then_pin(), hidden.find_execute_pin())
    return Fan([branch.find_then_pin(), hidden.find_then_pin()])


def check_pose_types(character):
    editor = editor_of(character, "CloseSheet")
    nodes = []
    for name, needle in (("HomeLocation", "\"x\""), ("HomeRotation", "\"pitch\"")):
        node = editor.add_get_member_variable_node(name)
        nodes.append(node)
        schema = node.list_output_pins()[0].get_pin_type_as_json_schema()
        log(name + " " + " ".join(schema.split()))
        if needle not in schema:
            raise RuntimeError(name + " is still the wrong type")
    editor.remove_nodes(nodes)


def build_members(character):
    ensure_member(character, "GamePhase", basic("int"))
    ensure_member(character, "bBoot", basic("bool"))
    ensure_member(character, "bPauseLocked", basic("bool"))
    ensure_member(character, "bPauseTune", basic("bool"))
    ensure_member(character, "bHomeSaved", basic("bool"))
    ensure_member(character, "BootStart", basic("real"))
    ensure_member(character, "PauseBegan", basic("real"))
    ensure_member(character, "SoundVolume", basic("real"))
    ensure_member(character, "MouseSens", basic("real"))
    ensure_member(character, "LookScale", basic("real"))
    ensure_member(character, "ClockLabel", basic("string"))
    ensure_member(character, "SheetMode", basic("int"))
    force_struct(character, "HomeLocation", "Vector")
    force_struct(character, "HomeRotation", "Rotator")
    check_pose_types(character)
    for name, path in (
        ("BootWidget", "/Game/UI/WBP_Boot"),
        ("MenuWidget", "/Game/UI/WBP_MainMenu"),
        ("PauseWidget", "/Game/UI/WBP_Pause"),
        ("ReportWidget", "/Game/UI/WBP_Report"),
    ):
        kind = LIB.get_object_reference_type(unreal.EditorAssetLibrary.load_blueprint_class(path))
        ensure_member(character, name, kind)
    for name in (
        "HoldNight", "HoldAbout", "HoldSet", "HoldQuit", "HoldYes", "HoldNo",
        "HoldGo", "HoldTune", "HoldBack", "HoldShut", "HoldAgain", "HoldHome", "HoldStart",
    ):
        ensure_member(character, name, basic("bool"))


def build_apply_look(character):
    editor = clear_function(character, "ApplyLook")
    fan = Fan([editor.find_graph_entry_pin()])
    sens = get_var(editor, "MouseSens")
    half = lit_real(editor, 50)
    low = call(editor, MATH + "LessEqual_DoubleDouble")
    connect(sens, pin_named(low, "A"))
    connect(half, pin_named(low, "B"))
    branch = editor.add_branch_node()
    connect(result_pin(low), branch.find_condition_pin())
    fan.to(branch)
    slow = call(editor, MATH + "Add_DoubleDouble")
    quarter = lit_real(editor, 0.25)
    ratio = call(editor, MATH + "Divide_DoubleDouble")
    connect(sens, pin_named(ratio, "A"))
    connect(half, pin_named(ratio, "B"))
    span = call(editor, MATH + "Multiply_DoubleDouble")
    connect(result_pin(ratio), pin_named(span, "A"))
    connect(lit_real(editor, 0.75), pin_named(span, "B"))
    connect(quarter, pin_named(slow, "A"))
    connect(result_pin(span), pin_named(slow, "B"))
    slow_set = set_var(editor, "LookScale", result_pin(slow))
    connect(branch.find_then_pin(), slow_set.find_execute_pin())
    fast_ratio = call(editor, MATH + "Divide_DoubleDouble")
    minus = call(editor, MATH + "Subtract_DoubleDouble")
    connect(sens, pin_named(minus, "A"))
    connect(half, pin_named(minus, "B"))
    connect(result_pin(minus), pin_named(fast_ratio, "A"))
    connect(half, pin_named(fast_ratio, "B"))
    fast = call(editor, MATH + "Add_DoubleDouble")
    connect(lit_real(editor, 1), pin_named(fast, "A"))
    connect(result_pin(fast_ratio), pin_named(fast, "B"))
    fast_set = set_var(editor, "LookScale", result_pin(fast))
    connect(branch.find_else_pin(), fast_set.find_execute_pin())
    log("ApplyLook")


def build_any_key(character):
    editor = clear_function(character, "AnyKey")
    editor.add_graph_output_parameter("Down", basic("bool"))
    keys = ["SpaceBar", "Enter", "Escape", "BackSpace", "Left", "Right", "Up", "Down"]
    keys += [chr(code) for code in range(ord("A"), ord("Z") + 1)]
    keys += ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"]
    controller = player_controller(editor)
    acc = lit_bool(editor, False)
    for key in keys:
        pressed = call(editor, "/Script/Engine.PlayerController.WasInputKeyJustPressed")
        connect(result_pin(controller), pin_named(pressed, "self"))
        set_value(pressed, "Key", key)
        either = call(editor, MATH + "BooleanOR")
        connect(acc, pin_named(either, "A"))
        connect(result_pin(pressed), pin_named(either, "B"))
        acc = result_pin(either)
    back = editor.add_return_node()
    connect(acc, first_pin(back, ("Down", "ReturnValue"), True))
    connect(editor.find_graph_entry_pin(), back.find_execute_pin())
    log("AnyKey")


def build_enter_shell(character):
    editor = clear_function(character, "EnterShell")
    fan = Fan([editor.find_graph_entry_pin()])
    saved = editor.add_branch_node()
    connect(get_var(editor, "bHomeSaved"), saved.find_condition_pin())
    fan.to(saved)
    loc = call(editor, "/Script/Engine.Actor.K2_GetActorLocation")
    connect(self_pin(editor), pin_named(loc, "self"))
    rot = call(editor, "/Script/Engine.Actor.K2_GetActorRotation")
    connect(self_pin(editor), pin_named(rot, "self"))
    put_loc = set_var(editor, "HomeLocation", result_pin(loc))
    put_rot = set_var(editor, "HomeRotation", result_pin(rot))
    mark = set_var(editor, "bHomeSaved", lit_bool(editor, True))
    connect(saved.find_else_pin(), put_loc.find_execute_pin())
    connect(put_loc.find_then_pin(), put_rot.find_execute_pin())
    connect(put_rot.find_then_pin(), mark.find_execute_pin())
    fan = Fan([saved.find_then_pin(), mark.find_then_pin()])
    fan.to(set_var(editor, "GamePhase", lit_int(editor, 0)))
    fan.to(timer_clear(editor, "TickNight"))
    fan.to(timer_clear(editor, "NightDefeat"))
    fan.to(set_var(editor, "NightStart", now_pin(editor)))
    fan.to(call(editor, CLASS + ":TickNight"))
    fan.to(set_var(editor, "SoundVolume", lit_real(editor, 50)))
    fan.to(set_var(editor, "MouseSens", lit_real(editor, 50)))
    fan.to(call(editor, CLASS + ":ApplyLook"))
    move, look = ignore_pair(editor, True)
    fan.to(move)
    fan.to(look)
    cursor, mode = cursor_and_mode(editor, True, False)
    fan.to(cursor)
    fan.to(mode)
    fan = ensure_widget(editor, fan, "BootWidget", "/Game/UI/WBP_Boot.WBP_Boot_C", 30)
    fan = ensure_widget(editor, fan, "MenuWidget", "/Game/UI/WBP_MainMenu.WBP_MainMenu_C", 20)
    fan = ensure_widget(editor, fan, "PauseWidget", "/Game/UI/WBP_Pause.WBP_Pause_C", 80)
    fan = ensure_widget(editor, fan, "ReportWidget", "/Game/UI/WBP_Report.WBP_Report_C", 100)
    fan.to(show_var(editor, "BootWidget", True))
    fan.to(hide_widget(editor, "MenuWidget"))
    fan.to(hide_widget(editor, "PauseWidget"))
    fan.to(hide_widget(editor, "ReportWidget"))
    fan.to(set_var(editor, "bBoot", lit_bool(editor, True)))
    fan.to(set_var(editor, "BootStart", now_pin(editor)))
    fan.to(set_var(editor, "SheetMode", lit_int(editor, 0)))
    log("EnterShell")


def build_finish_boot(character):
    editor = clear_function(character, "FinishBoot")
    fan = Fan([editor.find_graph_entry_pin()])
    fan.to(set_var(editor, "bBoot", lit_bool(editor, False)))
    fan.to(hide_widget(editor, "BootWidget"))
    fan.to(show_var(editor, "MenuWidget", True))
    log("FinishBoot")


def build_close_sheet(character):
    editor = clear_function(character, "CloseSheet")
    fan = Fan([editor.find_graph_entry_pin()])
    fan.to(set_var(editor, "SheetMode", lit_int(editor, 0)))
    fan.to(show_named(editor, get_var(editor, "MenuWidget"), "Sheet", False))
    log("CloseSheet")


def build_open_sheet(character):
    editor = clear_function(character, "OpenSheet")
    try:
        editor.add_graph_input_parameter("Mode", basic("int"))
    except Exception:
        pass
    editor = editor_of(character, "OpenSheet")
    entry = editor.find_graph_entry_pin().get_owning_node()
    mode = entry.find_output_pin("Mode")
    fan = Fan([editor.find_graph_entry_pin()])
    fan.to(set_var(editor, "SheetMode", mode))
    parent = get_var(editor, "MenuWidget")
    fan.to(show_named(editor, parent, "Sheet", True))
    launch = compare_int(editor, mode, lit_int(editor, 1), "EqualEqual_IntInt")
    about = compare_int(editor, mode, lit_int(editor, 2), "EqualEqual_IntInt")
    tune = compare_int(editor, mode, lit_int(editor, 3), "EqualEqual_IntInt")
    title_cast, title_set = set_named_text(editor, parent, "TxtTitle", lit_str(editor, "Запустить 0x01.exe?"))
    # The title above is only the launch string. Branches below overwrite it.
    fan.to(title_cast)
    fan.to(title_set)
    branch_launch = editor.add_branch_node()
    connect(launch, branch_launch.find_condition_pin())
    fan.to(branch_launch)
    launch_fan = Fan([branch_launch.find_then_pin()])
    body_cast, body_set = set_named_text(editor, parent, "TxtBody", lit_str(editor, "Дверь будет заблокирована."))
    yes_cast, yes_set = set_named_text(editor, parent, "BtnYesText", lit_str(editor, "Запуск"))
    launch_fan.to(body_cast)
    launch_fan.to(body_set)
    launch_fan.to(yes_cast)
    launch_fan.to(yes_set)
    launch_fan.to(show_named(editor, parent, "BtnNo", True))
    launch_fan.to(show_named(editor, parent, "LblSound", False))
    launch_fan.to(show_named(editor, parent, "SldSound", False))
    launch_fan.to(show_named(editor, parent, "LblMouse", False))
    launch_fan.to(show_named(editor, parent, "SldMouse", False))
    rest = Fan([branch_launch.find_else_pin()])
    about_branch = editor.add_branch_node()
    connect(about, about_branch.find_condition_pin())
    rest.to(about_branch)
    about_fan = Fan([about_branch.find_then_pin()])
    about_title = set_named_text(editor, parent, "TxtTitle", lit_str(editor, "Об игре"))
    about_body = set_named_text(
        editor, parent, "TxtBody",
        lit_str(editor, "Код 0x01\nНочь в квартире. Пять кодов до 06:00.\nНеверный код сбрасывает ночь. Время не откатывается."),
    )
    about_yes = set_named_text(editor, parent, "BtnYesText", lit_str(editor, "Закрыть"))
    for cast_node, writer in (about_title, about_body, about_yes):
        about_fan.to(cast_node)
        about_fan.to(writer)
    about_fan.to(show_named(editor, parent, "BtnNo", False))
    about_fan.to(show_named(editor, parent, "LblSound", False))
    about_fan.to(show_named(editor, parent, "SldSound", False))
    about_fan.to(show_named(editor, parent, "LblMouse", False))
    about_fan.to(show_named(editor, parent, "SldMouse", False))
    tune_fan = Fan([about_branch.find_else_pin()])
    tune_branch = editor.add_branch_node()
    connect(tune, tune_branch.find_condition_pin())
    tune_fan.to(tune_branch)
    shown = Fan([tune_branch.find_then_pin()])
    tune_title = set_named_text(editor, parent, "TxtTitle", lit_str(editor, "Настройки"))
    tune_body = set_named_text(editor, parent, "TxtBody", lit_str(editor, ""))
    tune_yes = set_named_text(editor, parent, "BtnYesText", lit_str(editor, "Закрыть"))
    for cast_node, writer in (tune_title, tune_body, tune_yes):
        shown.to(cast_node)
        shown.to(writer)
    shown.to(show_named(editor, parent, "BtnNo", False))
    for widget_name in ("LblSound", "SldSound", "LblMouse", "SldMouse"):
        shown.to(show_named(editor, parent, widget_name, True))
    log("OpenSheet")


def build_start_night(character):
    editor = clear_function(character, "StartNight")
    fan = Fan([editor.find_graph_entry_pin()])
    fan.to(call(editor, CLASS + ":CloseSheet"))
    fan.to(hide_widget(editor, "MenuWidget"))
    fan.to(hide_widget(editor, "BootWidget"))
    fan.to(hide_widget(editor, "PauseWidget"))
    fan.to(hide_widget(editor, "ReportWidget"))
    seated = editor.add_branch_node()
    connect(get_var(editor, "bDesk"), seated.find_condition_pin())
    fan.to(seated)
    stood = call(editor, CLASS + ":ExitDesk")
    connect(seated.find_then_pin(), stood.find_execute_pin())
    fan = Fan([seated.find_else_pin(), stood.find_then_pin()])
    fan.to(call(editor, CLASS + ":ClearViewfinder"))
    fan.to(set_var(editor, "ErrorCount", lit_int(editor, 0)))
    fan.to(set_var(editor, "FalsePhotoCount", lit_int(editor, 0)))
    fan.to(set_var(editor, "StageIndex", lit_int(editor, 0)))
    fan.to(set_var(editor, "bNightOver", lit_bool(editor, False)))
    fan.to(set_var(editor, "CodeBuffer", lit_str(editor, "")))
    fan.to(set_var(editor, "LastPhotoId", lit_str(editor, "")))
    fan.to(call(editor, CLASS + ":BuildDeck"))
    fan.to(call(editor, CLASS + ":ApplyPrompt"))
    fan.to(call(editor, CLASS + ":ApplyCodeBuffer"))
    fan.to(call(editor, CLASS + ":HideTerminal"))
    move_to = call(editor, "/Script/Engine.Actor.K2_SetActorLocation")
    connect(self_pin(editor), pin_named(move_to, "self"))
    connect(get_var(editor, "HomeLocation"), first_pin(move_to, ("NewLocation", "NewLoc"), True))
    set_value(move_to, "bSweep", "false")
    fan.to(move_to)
    turn = call(editor, "/Script/Engine.Actor.K2_SetActorRotation")
    connect(self_pin(editor), pin_named(turn, "self"))
    connect(get_var(editor, "HomeRotation"), first_pin(turn, ("NewRotation", "NewRot"), True))
    fan.to(turn)
    controller = player_controller(editor)
    aim = call(editor, "/Script/Engine.Controller.SetControlRotation")
    connect(result_pin(controller), pin_named(aim, "self"))
    connect(get_var(editor, "HomeRotation"), first_pin(aim, ("NewRotation", "NewRot"), True))
    fan.to(aim)
    fan.to(set_var(editor, "GamePhase", lit_int(editor, 1)))
    fan.to(set_var(editor, "bPauseLocked", lit_bool(editor, False)))
    fan.to(set_var(editor, "bBoot", lit_bool(editor, False)))
    reset_move, reset_look = reset_ignore(editor)
    fan.to(reset_move)
    fan.to(reset_look)
    cursor, mode = cursor_and_mode(editor, False, True)
    fan.to(cursor)
    fan.to(mode)
    fan.to(set_var(editor, "NightStart", now_pin(editor)))
    fan.to(timer_clear(editor, "TickNight"))
    fan.to(timer_clear(editor, "NightDefeat"))
    fan.to(timer_set(editor, "TickNight", lit_real(editor, 0.1), True))
    fan.to(timer_set(editor, "NightDefeat", get_var(editor, "NightLengthSeconds"), False))
    fan.to(call(editor, CLASS + ":TickNight"))
    log("StartNight")


def build_open_pause(character):
    editor = clear_function(character, "OpenPause")
    fan = Fan([editor.find_graph_entry_pin()])
    playing = editor.add_branch_node()
    connect(phase_is(editor, 1), playing.find_condition_pin())
    fan.to(playing)
    body = Fan([playing.find_then_pin()])
    seeing = editor.add_branch_node()
    connect(get_var(editor, "bViewfinder"), seeing.find_condition_pin())
    body.to(seeing)
    cleared = call(editor, CLASS + ":ClearViewfinder")
    connect(seeing.find_then_pin(), cleared.find_execute_pin())
    body = Fan([seeing.find_else_pin(), cleared.find_then_pin()])
    body.to(set_var(editor, "PauseBegan", now_pin(editor)))
    body.to(timer_clear(editor, "TickNight"))
    body.to(timer_clear(editor, "NightDefeat"))
    body.to(set_var(editor, "GamePhase", lit_int(editor, 2)))
    seated = editor.add_branch_node()
    connect(get_var(editor, "bDesk"), seated.find_condition_pin())
    body.to(seated)
    move, look = ignore_pair(editor, True)
    connect(seated.find_else_pin(), move.find_execute_pin())
    connect(move.find_then_pin(), look.find_execute_pin())
    locked = set_var(editor, "bPauseLocked", lit_bool(editor, True))
    connect(look.find_then_pin(), locked.find_execute_pin())
    body = Fan([seated.find_then_pin(), locked.find_then_pin()])
    cursor, mode = cursor_and_mode(editor, True, False)
    body.to(cursor)
    body.to(mode)
    body.to(show_var(editor, "PauseWidget", True))
    parent = get_var(editor, "PauseWidget")
    body.to(show_named(editor, parent, "BoxKeys", True))
    body.to(show_named(editor, parent, "BoxTune", False))
    log("OpenPause")


def build_resume(character):
    editor = clear_function(character, "ResumeNight")
    fan = Fan([editor.find_graph_entry_pin()])
    paused = editor.add_branch_node()
    connect(phase_is(editor, 2), paused.find_condition_pin())
    fan.to(paused)
    body = Fan([paused.find_then_pin()])
    elapsed = call(editor, MATH + "Subtract_DoubleDouble")
    connect(now_pin(editor), pin_named(elapsed, "A"))
    connect(get_var(editor, "PauseBegan"), pin_named(elapsed, "B"))
    shifted = call(editor, MATH + "Add_DoubleDouble")
    connect(get_var(editor, "NightStart"), pin_named(shifted, "A"))
    connect(result_pin(elapsed), pin_named(shifted, "B"))
    body.to(set_var(editor, "NightStart", result_pin(shifted)))
    body.to(set_var(editor, "GamePhase", lit_int(editor, 1)))
    body.to(set_var(editor, "bPauseTune", lit_bool(editor, False)))
    remain = call(editor, MATH + "Subtract_DoubleDouble")
    connect(get_var(editor, "NightLengthSeconds"), pin_named(remain, "A"))
    spent = call(editor, MATH + "Subtract_DoubleDouble")
    connect(now_pin(editor), pin_named(spent, "A"))
    connect(get_var(editor, "NightStart"), pin_named(spent, "B"))
    connect(result_pin(spent), pin_named(remain, "B"))
    body.to(timer_clear(editor, "TickNight"))
    body.to(timer_clear(editor, "NightDefeat"))
    body.to(timer_set(editor, "TickNight", lit_real(editor, 0.1), True))
    body.to(timer_set(editor, "NightDefeat", result_pin(remain), False))
    locked = editor.add_branch_node()
    connect(get_var(editor, "bPauseLocked"), locked.find_condition_pin())
    body.to(locked)
    move, look = ignore_pair(editor, False)
    connect(locked.find_then_pin(), move.find_execute_pin())
    connect(move.find_then_pin(), look.find_execute_pin())
    unlock = set_var(editor, "bPauseLocked", lit_bool(editor, False))
    connect(look.find_then_pin(), unlock.find_execute_pin())
    body = Fan([locked.find_else_pin(), unlock.find_then_pin()])
    body.to(hide_widget(editor, "PauseWidget"))
    seated = editor.add_branch_node()
    connect(get_var(editor, "bDesk"), seated.find_condition_pin())
    body.to(seated)
    cursor, mode = cursor_and_mode(editor, False, True)
    connect(seated.find_else_pin(), cursor.find_execute_pin())
    connect(cursor.find_then_pin(), mode.find_execute_pin())
    log("ResumeNight")


def build_go_menu(character):
    editor = clear_function(character, "GoMenu")
    fan = Fan([editor.find_graph_entry_pin()])
    seated = editor.add_branch_node()
    connect(get_var(editor, "bDesk"), seated.find_condition_pin())
    fan.to(seated)
    stood = call(editor, CLASS + ":ExitDesk")
    connect(seated.find_then_pin(), stood.find_execute_pin())
    fan = Fan([seated.find_else_pin(), stood.find_then_pin()])
    fan.to(call(editor, CLASS + ":ClearViewfinder"))
    fan.to(timer_clear(editor, "TickNight"))
    fan.to(timer_clear(editor, "NightDefeat"))
    fan.to(set_var(editor, "GamePhase", lit_int(editor, 0)))
    fan.to(set_var(editor, "bNightOver", lit_bool(editor, True)))
    fan.to(set_var(editor, "bBoot", lit_bool(editor, False)))
    fan.to(set_var(editor, "bPauseLocked", lit_bool(editor, False)))
    fan.to(set_var(editor, "bPauseTune", lit_bool(editor, False)))
    reset_move, reset_look = reset_ignore(editor)
    fan.to(reset_move)
    fan.to(reset_look)
    move, look = ignore_pair(editor, True)
    fan.to(move)
    fan.to(look)
    cursor, mode = cursor_and_mode(editor, True, False)
    fan.to(cursor)
    fan.to(mode)
    fan.to(hide_widget(editor, "PauseWidget"))
    fan.to(hide_widget(editor, "ReportWidget"))
    fan.to(hide_widget(editor, "BootWidget"))
    fan.to(show_var(editor, "MenuWidget", True))
    fan.to(call(editor, CLASS + ":CloseSheet"))
    fan.to(set_var(editor, "NightStart", now_pin(editor)))
    fan.to(call(editor, CLASS + ":TickNight"))
    log("GoMenu")


def build_show_report(character):
    editor = clear_function(character, "ShowReport")
    try:
        editor.add_graph_input_parameter("bWin", basic("bool"))
    except Exception:
        pass
    editor = editor_of(character, "ShowReport")
    entry = editor.find_graph_entry_pin().get_owning_node()
    win = entry.find_output_pin("bWin")
    fan = Fan([editor.find_graph_entry_pin()])
    fan.to(set_var(editor, "GamePhase", lit_int(editor, 3)))
    fan.to(set_var(editor, "bNightOver", lit_bool(editor, True)))
    fan.to(timer_clear(editor, "TickNight"))
    fan.to(timer_clear(editor, "NightDefeat"))
    fan.to(call(editor, CLASS + ":ClearViewfinder"))
    fan.to(hide_widget(editor, "MenuWidget"))
    fan.to(hide_widget(editor, "PauseWidget"))
    fan.to(hide_widget(editor, "BootWidget"))
    fan.to(show_var(editor, "ReportWidget", True))
    parent = get_var(editor, "ReportWidget")
    branch = editor.add_branch_node()
    connect(win, branch.find_condition_pin())
    fan.to(branch)
    won = Fan([branch.find_then_pin()])
    for cast_node, writer in (
        set_named_text(editor, parent, "TxtTitleR", lit_str(editor, "VERIFICATION COMPLETE")),
        set_named_text(editor, parent, "TxtLineA", lit_str(editor, "Копирование сектора 0x01… 100%")),
        set_named_text(editor, parent, "TxtLineB", lit_str(editor, "Перенос завершён.")),
    ):
        won.to(cast_node)
        won.to(writer)
    lost = Fan([branch.find_else_pin()])
    for cast_node, writer in (
        set_named_text(editor, parent, "TxtTitleR", lit_str(editor, "TIME EXPIRED")),
        set_named_text(editor, parent, "TxtLineA", lit_str(editor, "C:\\> Сектор 0x01 отформатирован.")),
        set_named_text(editor, parent, "TxtLineB", lit_str(editor, "")),
    ):
        lost.to(cast_node)
        lost.to(writer)
    fan = Fan(won.pins + lost.pins)
    errors = call(editor, STR + "Conv_IntToString")
    connect(get_var(editor, "ErrorCount"), first_pin(errors, ("InInt",), True))
    photos = call(editor, STR + "Conv_IntToString")
    connect(get_var(editor, "FalsePhotoCount"), first_pin(photos, ("InInt",), True))
    line = lit_str(editor, "Время: ")
    for piece in (get_var(editor, "ClockLabel"), lit_str(editor, "\nОшибки: "), result_pin(errors), lit_str(editor, "\nЛожные снимки: "), result_pin(photos)):
        joined = call(editor, STR + "Concat_StrStr")
        connect(line, pin_named(joined, "A"))
        connect(piece, pin_named(joined, "B"))
        line = result_pin(joined)
    stats_cast, stats_set = set_named_text(editor, parent, "TxtStats", line)
    fan.to(stats_cast)
    fan.to(stats_set)
    move, look = ignore_pair(editor, True)
    fan.to(move)
    fan.to(look)
    cursor, mode = cursor_and_mode(editor, True, False)
    fan.to(cursor)
    fan.to(mode)
    log("ShowReport")


def build_quit(character):
    editor = clear_function(character, "QuitPlay")
    fan = Fan([editor.find_graph_entry_pin()])
    node = call(editor, SYS + "QuitGame")
    bind_world(editor, node)
    controller = player_controller(editor)
    connect(result_pin(controller), first_pin(node, ("SpecificPlayer", "Player"), True))
    set_value(node, "QuitPreference", "Quit")
    set_value(node, "bIgnorePlatformRestrictions", "true")
    fan.to(node)
    log("QuitPlay")


def slider_value(editor, parent_pin, name):
    cast = dynamic_cast(editor, unreal.Slider.static_class())
    connect(named_widget(editor, parent_pin, name), first_pin(cast, ("Object",), True))
    value = call(editor, UMG + "Slider.GetValue")
    connect(cast_out(cast), pin_named(value, "self"))
    return cast, result_pin(value)


def build_read_sliders(character):
    editor = clear_function(character, "ReadSliders")
    fan = Fan([editor.find_graph_entry_pin()])
    menu_tune = compare_int(editor, get_var(editor, "SheetMode"), lit_int(editor, 3), "EqualEqual_IntInt")
    menu_phase = phase_is(editor, 0)
    menu_on = call(editor, MATH + "BooleanAND")
    connect(menu_tune, pin_named(menu_on, "A"))
    connect(menu_phase, pin_named(menu_on, "B"))
    branch = editor.add_branch_node()
    connect(result_pin(menu_on), branch.find_condition_pin())
    fan.to(branch)
    sound_cast, sound = slider_value(editor, get_var(editor, "MenuWidget"), "SldSound")
    mouse_cast, mouse = slider_value(editor, get_var(editor, "MenuWidget"), "SldMouse")
    yes = Fan([branch.find_then_pin()])
    yes.to(sound_cast)
    yes.to(set_var(editor, "SoundVolume", sound))
    yes.to(mouse_cast)
    yes.to(set_var(editor, "MouseSens", mouse))
    yes.to(call(editor, CLASS + ":ApplyLook"))
    pause_branch = editor.add_branch_node()
    connect(get_var(editor, "bPauseTune"), pause_branch.find_condition_pin())
    Fan([branch.find_else_pin()] + yes.pins).to(pause_branch)
    ps_cast, psound = slider_value(editor, get_var(editor, "PauseWidget"), "SldSoundP")
    pm_cast, pmouse = slider_value(editor, get_var(editor, "PauseWidget"), "SldMouseP")
    pause_yes = Fan([pause_branch.find_then_pin()])
    pause_yes.to(ps_cast)
    pause_yes.to(set_var(editor, "SoundVolume", psound))
    pause_yes.to(pm_cast)
    pause_yes.to(set_var(editor, "MouseSens", pmouse))
    pause_yes.to(call(editor, CLASS + ":ApplyLook"))
    log("ReadSliders")


def push_slider(editor, parent_pin, name, value_pin):
    cast = dynamic_cast(editor, unreal.Slider.static_class())
    connect(named_widget(editor, parent_pin, name), first_pin(cast, ("Object",), True))
    node = call(editor, UMG + "Slider.SetValue")
    connect(cast_out(cast), pin_named(node, "self"))
    connect(value_pin, pin_named(node, "InValue"))
    return cast, node


def build_boot_visual(character):
    editor = clear_function(character, "PaintBoot")
    fan = Fan([editor.find_graph_entry_pin()])
    age = call(editor, MATH + "Subtract_DoubleDouble")
    connect(now_pin(editor), pin_named(age, "A"))
    connect(get_var(editor, "BootStart"), pin_named(age, "B"))
    done = call(editor, MATH + "GreaterEqual_DoubleDouble")
    connect(result_pin(age), pin_named(done, "A"))
    connect(lit_real(editor, 5), pin_named(done, "B"))
    key = call(editor, CLASS + ":AnyKey")
    either = call(editor, MATH + "BooleanOR")
    connect(result_pin(done), pin_named(either, "A"))
    connect(result_pin(key), pin_named(either, "B"))
    branch = editor.add_branch_node()
    connect(result_pin(either), branch.find_condition_pin())
    fan.to(key)
    fan.to(branch)
    connect(branch.find_then_pin(), call(editor, CLASS + ":FinishBoot").find_execute_pin())
    early = call(editor, MATH + "Less_DoubleDouble")
    connect(result_pin(age), pin_named(early, "A"))
    connect(lit_real(editor, 3), pin_named(early, "B"))
    bios = editor.add_branch_node()
    connect(result_pin(early), bios.find_condition_pin())
    connect(branch.find_else_pin(), bios.find_execute_pin())
    parent = get_var(editor, "BootWidget")
    show_bios = Fan([bios.find_then_pin()])
    show_bios.to(show_named(editor, parent, "TxtBios", True))
    show_bios.to(show_named(editor, parent, "TxtLogo", False))
    show_bios.to(show_named(editor, parent, "BarBoot", False))
    logo = Fan([bios.find_else_pin()])
    logo.to(show_named(editor, parent, "TxtBios", False))
    logo.to(show_named(editor, parent, "TxtLogo", True))
    logo.to(show_named(editor, parent, "BarBoot", True))
    span = call(editor, MATH + "Subtract_DoubleDouble")
    connect(result_pin(age), pin_named(span, "A"))
    connect(lit_real(editor, 3), pin_named(span, "B"))
    frac = call(editor, MATH + "Divide_DoubleDouble")
    connect(result_pin(span), pin_named(frac, "A"))
    connect(lit_real(editor, 2), pin_named(frac, "B"))
    cast = dynamic_cast(editor, unreal.ProgressBar.static_class())
    connect(named_widget(editor, parent, "BarBoot"), first_pin(cast, ("Object",), True))
    percent = call(editor, UMG + "ProgressBar.SetPercent")
    connect(cast_out(cast), pin_named(percent, "self"))
    connect(result_pin(frac), pin_named(percent, "InPercent"))
    logo.to(cast)
    logo.to(percent)
    log("PaintBoot")


def open_mode(editor, mode):
    node = call(editor, CLASS + ":OpenSheet")
    connect(lit_int(editor, mode), pin_named(node, "Mode"))
    return node


def build_poll(character):
    editor = clear_function(character, "PollShell")
    fan = Fan([editor.find_graph_entry_pin()])
    boot = editor.add_branch_node()
    connect(get_var(editor, "bBoot"), boot.find_condition_pin())
    fan.to(boot)
    connect(boot.find_then_pin(), call(editor, CLASS + ":PaintBoot").find_execute_pin())
    fan = Fan([boot.find_else_pin()])
    menu = editor.add_branch_node()
    connect(phase_is(editor, 0), menu.find_condition_pin())
    fan.to(menu)
    parent = get_var(editor, "MenuWidget")
    chain = Fan([menu.find_then_pin()])
    actions = (
        ("BtnNight", "HoldNight", open_mode(editor, 1)),
        ("BtnAbout", "HoldAbout", open_mode(editor, 2)),
        ("BtnSet", "HoldSet", open_mode(editor, 3)),
        ("BtnQuit", "HoldQuit", call(editor, CLASS + ":QuitPlay")),
        ("BtnYes", "HoldYes", call(editor, CLASS + ":AcceptSheet")),
        ("BtnNo", "HoldNo", call(editor, CLASS + ":CloseSheet")),
    )
    for widget_name, hold, action in actions:
        yes, chain = click_step(editor, chain, parent, widget_name, hold)
        yes.to(action)
    chain.to(call(editor, CLASS + ":ReadSliders"))
    rest = Fan(chain.pins + [menu.find_else_pin()])
    paused = editor.add_branch_node()
    connect(phase_is(editor, 2), paused.find_condition_pin())
    rest.to(paused)
    pause_parent = get_var(editor, "PauseWidget")
    pause_chain = Fan([paused.find_then_pin()])
    for widget_name, hold, action in (
        ("BtnGo", "HoldGo", call(editor, CLASS + ":ResumeNight")),
        ("BtnTune", "HoldTune", call(editor, CLASS + ":ShowPauseSettings")),
        ("BtnBack", "HoldBack", call(editor, CLASS + ":GoMenu")),
        ("BtnShut", "HoldShut", call(editor, CLASS + ":HidePauseSettings")),
    ):
        yes, pause_chain = click_step(editor, pause_chain, pause_parent, widget_name, hold)
        yes.to(action)
    pause_chain.to(call(editor, CLASS + ":ReadSliders"))
    ended = Fan(pause_chain.pins + [paused.find_else_pin()])
    over = editor.add_branch_node()
    connect(phase_is(editor, 3), over.find_condition_pin())
    ended.to(over)
    report_parent = get_var(editor, "ReportWidget")
    report_chain = Fan([over.find_then_pin()])
    for widget_name, hold, action in (
        ("BtnAgain", "HoldAgain", call(editor, CLASS + ":StartNight")),
        ("BtnHome", "HoldHome", call(editor, CLASS + ":GoMenu")),
    ):
        yes, report_chain = click_step(editor, report_chain, report_parent, widget_name, hold)
        yes.to(action)
    playing = Fan([over.find_else_pin()])
    live = editor.add_branch_node()
    connect(phase_is(editor, 1), live.find_condition_pin())
    playing.to(live)
    seated = editor.add_branch_node()
    connect(get_var(editor, "bDesk"), seated.find_condition_pin())
    connect(live.find_then_pin(), seated.find_execute_pin())
    yes, _idle = click_step(editor, Fan([seated.find_then_pin()]), get_var(editor, "DesktopWidget"), "StartButton", "HoldStart")
    yes.to(call(editor, CLASS + ":OpenPause"))
    log("PollShell")


def build_accept(character):
    editor = clear_function(character, "AcceptSheet")
    fan = Fan([editor.find_graph_entry_pin()])
    launch = editor.add_branch_node()
    connect(compare_int(editor, get_var(editor, "SheetMode"), lit_int(editor, 1), "EqualEqual_IntInt"), launch.find_condition_pin())
    fan.to(launch)
    connect(launch.find_then_pin(), call(editor, CLASS + ":StartNight").find_execute_pin())
    connect(launch.find_else_pin(), call(editor, CLASS + ":CloseSheet").find_execute_pin())
    log("AcceptSheet")


def build_pause_settings(character):
    editor = clear_function(character, "ShowPauseSettings")
    fan = Fan([editor.find_graph_entry_pin()])
    fan.to(set_var(editor, "bPauseTune", lit_bool(editor, True)))
    parent = get_var(editor, "PauseWidget")
    fan.to(show_named(editor, parent, "BoxKeys", False))
    fan.to(show_named(editor, parent, "BoxTune", True))
    sound_cast, sound_set = push_slider(editor, parent, "SldSoundP", get_var(editor, "SoundVolume"))
    mouse_cast, mouse_set = push_slider(editor, parent, "SldMouseP", get_var(editor, "MouseSens"))
    fan.to(sound_cast)
    fan.to(sound_set)
    fan.to(mouse_cast)
    fan.to(mouse_set)
    log("ShowPauseSettings")
    editor = clear_function(character, "HidePauseSettings")
    fan = Fan([editor.find_graph_entry_pin()])
    fan.to(set_var(editor, "bPauseTune", lit_bool(editor, False)))
    parent = get_var(editor, "PauseWidget")
    fan.to(show_named(editor, parent, "BoxTune", False))
    fan.to(show_named(editor, parent, "BoxKeys", True))
    log("HidePauseSettings")


def gate_playing(character, func_name):
    editor = editor_of(character, func_name)
    if graph_mentions(editor, "GamePhase"):
        log("gate kept " + func_name)
        return
    entry = editor.find_graph_entry_pin()
    nxt = entry.list_connected_pins()
    old = nxt[0] if nxt else None
    if old is not None:
        entry.break_pin_links()
        if entry.list_connected_pins():
            raise RuntimeError("cannot unlink " + func_name)
    branch = editor.add_branch_node()
    connect(phase_is(editor, 1), branch.find_condition_pin())
    connect(entry, branch.find_execute_pin())
    if old is not None:
        connect(branch.find_then_pin(), old)
    log("gated " + func_name)


def unlink_all(pin):
    if not pin.list_connected_pins():
        return
    pin.break_pin_links()
    if pin.list_connected_pins():
        raise RuntimeError("unlink failed " + str(pin.get_pin_name()))


def hook_setup(character):
    editor = editor_of(character, "SetupNight")
    if graph_mentions(editor, "EnterShell"):
        log("SetupNight already enters the shell")
        return
    pin = editor.find_graph_entry_pin()
    guard = 0
    while pin and pin.is_valid() and pin.list_connected_pins() and guard < 200:
        node = pin.list_connected_pins()[0].get_owning_node()
        nxt = node.find_then_pin()
        if not nxt.is_valid():
            break
        pin = nxt
        guard += 1
    connect(pin, call(editor, CLASS + ":EnterShell").find_execute_pin())
    log("SetupNight tail EnterShell")


def hook_hint(character):
    editor = editor_of(character, "HintTick")
    if graph_mentions(editor, "PollShell"):
        log("HintTick already polls")
        return
    for node in all_nodes(editor):
        if str(node.get_node_title()) == "PollDesk":
            then = node.find_then_pin()
            if then.list_connected_pins():
                raise RuntimeError("PollDesk then is busy")
            connect(then, call(editor, CLASS + ":PollShell").find_execute_pin())
            log("HintTick polls the shell")
            return
    raise RuntimeError("PollDesk missing")


def hook_stand(character):
    editor = editor_of(character, "EventGraph")
    if graph_mentions(editor, "OpenPause"):
        log("stand already pauses")
        return
    stand = None
    for node in all_nodes(editor):
        if "IA_Stand" in str(node.get_node_title()):
            stand = node
            break
    if stand is None:
        raise RuntimeError("IA_Stand missing")
    triggered = None
    for pin in stand.list_output_pins():
        if "Triggered" in str(pin.get_pin_name()) and pin.list_connected_pins():
            triggered = pin
            break
    if triggered is None:
        raise RuntimeError("IA_Stand Triggered is loose")
    old = triggered.list_connected_pins()[0]
    unlink_all(triggered)
    branch = editor.add_branch_node()
    connect(phase_is(editor, 1), branch.find_condition_pin())
    connect(triggered, branch.find_execute_pin())
    connect(branch.find_then_pin(), old)
    desk = old.get_owning_node()
    other = desk.find_else_pin()
    if other.is_valid() and not other.list_connected_pins():
        connect(other, call(editor, CLASS + ":OpenPause").find_execute_pin())
    log("stand pauses while walking")


def hook_end(character, graph_name, win):
    editor = editor_of(character, graph_name)
    if graph_mentions(editor, "ShowReport"):
        log(graph_name + " already reports")
        return
    target = None
    for node in all_nodes(editor):
        title = str(node.get_node_title())
        if graph_name == "NightWin" and "Создать виджет" in title:
            target = node.find_execute_pin()
            break
        if graph_name == "NightDefeat" and title.startswith("AddToViewport"):
            target = node.find_execute_pin()
            break
    if target is None or not target.list_connected_pins():
        raise RuntimeError(graph_name + " end node missing")
    source = target.list_connected_pins()[0]
    unlink_all(source)
    report = call(editor, CLASS + ":ShowReport")
    set_value(report, "bWin", "true" if win else "false")
    connect(source, report.find_execute_pin())
    log(graph_name + " shows the report")


def hook_clock(character):
    editor = editor_of(character, "TickNight")
    if graph_mentions(editor, "ClockLabel"):
        log("clock label already stored")
        return
    writer = None
    built = None
    for node in all_nodes(editor):
        title = str(node.get_node_title())
        if title == "Set Text":
            writer = node
        if title.startswith("Build String") and "Integer" in title:
            built = node
    if writer is None or built is None:
        raise RuntimeError("clock string missing")
    stored = set_var(editor, "ClockLabel", result_pin(built))
    connect(writer.find_then_pin(), stored.find_execute_pin())
    log("TickNight stores the clock")


def hook_aim(character):
    editor = editor_of(character, "Aim")
    if graph_mentions(editor, "LookScale"):
        log("aim already scaled")
        return
    for needle in ("AddControllerYawInput", "AddControllerPitchInput"):
        node = None
        for item in all_nodes(editor):
            if needle in str(item.get_node_title()):
                node = item
                break
        if node is None:
            raise RuntimeError(needle + " missing")
        val = first_pin(node, ("Val", "Value"), True)
        source = val.list_connected_pins()[0]
        unlink_all(val)
        scale = call(editor, MATH + "Multiply_DoubleDouble")
        connect(source, pin_named(scale, "A"))
        connect(get_var(editor, "LookScale"), pin_named(scale, "B"))
        connect(result_pin(scale), val)
    log("aim uses LookScale")


def main():
    open(LOG_PATH, "w", encoding="utf-8").close()
    character = unreal.EditorAssetLibrary.load_asset(CHAR)
    build_members(character)
    for name in (
        "ApplyLook", "AnyKey", "EnterShell", "FinishBoot", "CloseSheet", "OpenSheet",
        "StartNight", "OpenPause", "ResumeNight", "GoMenu", "ShowReport", "QuitPlay",
        "ReadSliders", "PaintBoot", "PollShell", "AcceptSheet", "ShowPauseSettings", "HidePauseSettings",
    ):
        clear_function(character, name)
    index_getters(editor_of(character, "CloseSheet"))
    compiled = LIB.compile_blueprint(character)
    log("compiled empty graphs " + str(compiled))
    build_apply_look(character)
    build_any_key(character)
    build_finish_boot(character)
    build_close_sheet(character)
    build_quit(character)
    build_open_sheet(character)
    build_start_night(character)
    build_open_pause(character)
    build_resume(character)
    build_go_menu(character)
    build_show_report(character)
    build_read_sliders(character)
    build_boot_visual(character)
    build_accept(character)
    build_pause_settings(character)
    build_poll(character)
    for name in ("EnterDesk", "ToggleViewfinder_2", "TryCapture", "TypeDigit", "CommitCode", "EraseDigit", "ApplyZoom"):
        gate_playing(character, name)
    hook_setup(character)
    hook_hint(character)
    hook_stand(character)
    hook_end(character, "NightWin", True)
    hook_end(character, "NightDefeat", False)
    hook_clock(character)
    hook_aim(character)
    LIB.compile_blueprint(character)
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("logic ready")


def hooks_only():
    character = unreal.EditorAssetLibrary.load_asset(CHAR)
    log("compile before hooks " + str(LIB.compile_blueprint(character)))
    editor = editor_of(character, "CloseSheet")
    for extra in ("PoseProbeload", "PoseProbestatic"):
        if extra in member_names(character):
            editor.remove_member_variable(extra)
            log("removed " + extra)
    for name in ("EnterDesk", "ToggleViewfinder_2", "TryCapture", "TypeDigit", "CommitCode", "EraseDigit", "ApplyZoom"):
        gate_playing(character, name)
    hook_setup(character)
    hook_hint(character)
    hook_stand(character)
    hook_end(character, "NightWin", True)
    hook_end(character, "NightDefeat", False)
    hook_clock(character)
    hook_aim(character)
    compiled = LIB.compile_blueprint(character)
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("hooks ready " + str(compiled))


def drop_extra_inputs(character, graph_name, keep):
    editor = editor_of(character, graph_name)
    entry = editor.find_graph_entry_pin().get_owning_node()
    extras = []
    for pin in entry.list_output_pins():
        name = str(pin.get_pin_name())
        if name in keep or name.lower() in ("then", "execute"):
            continue
        extras.append(name)
    for name in extras:
        editor.remove_graph_input_parameter(name)
        log("dropped " + graph_name + " " + name)


def repair():
    character = unreal.EditorAssetLibrary.load_asset(CHAR)
    drop_extra_inputs(character, "OpenSheet", ("Mode", "Mode1", "Mode2", "Mode3"))
    index_getters(editor_of(character, "CloseSheet"))
    build_enter_shell(character)
    build_boot_visual(character)
    compiled = LIB.compile_blueprint(character)
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("repair " + str(compiled))


try:
    repair()
except Exception:
    log(traceback.format_exc())
    raise
