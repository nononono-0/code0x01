# One-shot editor script for slice 03. Gameplay stays Blueprint; this only builds it.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\focus03.log"
MAP_PATH = "/Game/Maps/Apartment"
CHARACTER_PATH = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
WIDGET_PATH = "/Game/UI/WBP_DeskStub"
HINT_PATH = "/Game/UI/WBP_DeskHint"
IMC_PATH = "/Game/Input/IMC_Default"
ACTION_DIR = "/Game/Input/Actions"
LIB = unreal.BlueprintEditorLibrary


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
    if want_input:
        found = node.find_input_pin(name)
    else:
        found = node.find_output_pin(name)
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
    else:
        titles.append("(pins unavailable)")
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


def spawn_node(editor, needle):
    names = [str(name) for name in editor.list_available_nodes([])]
    exact = [name for name in names if name == needle]
    matches = exact or [name for name in names if needle in name]
    if not matches:
        loose = needle.lower().replace(" ", "")
        matches = [
            name
            for name in names
            if loose in str(name).lower().replace(" ", "")
        ]
    log("node search {0} -> {1}".format(needle, ", ".join(matches[:6])))
    if not matches:
        raise RuntimeError("node menu has no " + needle)
    node = editor.create_node_from_name(matches[0], unreal.Vector2D(0.0, 0.0), [])
    if node is None:
        raise RuntimeError("node spawn failed " + matches[0])
    return node


def self_pin(editor):
    names = [str(name) for name in editor.list_available_nodes([])]
    for name in names:
        short = name.split("|")[-1].lower().replace(" ", "")
        if short in ("self", "this", "себя", "ссылканасебя", "получитьссылкунасебя"):
            node = editor.create_node_from_name(name, unreal.Vector2D(0.0, 0.0), [])
            pin = try_pin(node, "self", False) or try_pin(node, "ReturnValue", False)
            if pin is not None:
                return pin
    shorts = [name.split("|")[-1] for name in names if "себ" in name.lower() or "|self" in name.lower()]
    log("self menu: " + ", ".join(shorts[:15]))
    raise RuntimeError("no self node in menu")


def bind_world(editor, node):
    world = node.find_input_pin("WorldContextObject")
    if not world.is_valid():
        return
    if not world.list_connected_pins():
        connect(self_pin(editor), world)


def result_pin(node):
    if node is None:
        raise RuntimeError("graph node is missing")
    found = node.find_result_pin()
    if found.is_valid():
        return found
    return pin_named(node, "ReturnValue")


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
    names = LIB.list_graph_names(blueprint)
    return [str(name) for name in names]


def ensure_action(name):
    path = ACTION_DIR + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.EditorAssetLibrary.load_asset(path)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    factory = unreal.DataAssetFactory()
    factory.set_editor_property("data_asset_class", unreal.InputAction)
    action = tools.create_asset(name, ACTION_DIR, unreal.InputAction, factory)
    action.set_editor_property("value_type", unreal.InputActionValueType.BOOLEAN)
    unreal.EditorAssetLibrary.save_loaded_asset(action)
    log("created " + path)
    return action


def mapping_list(context):
    data = context.get_editor_property("default_key_mappings")
    return data, list(data.get_editor_property("mappings"))


def ensure_key(context, action, key_name):
    data, mappings = mapping_list(context)
    for mapping in mappings:
        existing = mapping.get_editor_property("action")
        key = mapping.get_editor_property("key")
        if existing == action and str(key.get_editor_property("key_name")) == key_name:
            log("key already mapped " + key_name)
            return
    mapping = unreal.EnhancedActionKeyMapping()
    mapping.set_editor_property("action", action)
    key = unreal.Key()
    key.set_editor_property("key_name", key_name)
    mapping.set_editor_property("key", key)
    trigger = unreal.new_object(unreal.InputTriggerPressed, context)
    mapping.set_editor_property("triggers", [trigger])
    mappings.append(mapping)
    data.set_editor_property("mappings", mappings)
    context.set_editor_property("default_key_mappings", data)
    log("mapped " + key_name)


def set_prop(obj, name, value):
    for candidate in (name, name[:1].upper() + name[1:]):
        try:
            obj.set_editor_property(candidate, value)
            return
        except Exception as error:
            last = error
    names = [item for item in dir(obj) if "root" in item.lower() or "widget" in item.lower()]
    log("set {0} failed on {1}: {2}; attrs {3}".format(name, obj.get_class().get_name(), last, ", ".join(names)))
    raise last


def widget_tree(widget):
    return widget_tree_at(widget, WIDGET_PATH)


def widget_tree_at(widget, path):
    candidates = [
        "{0}.{1}:WidgetTree".format(path, widget.get_name()),
    ]
    for path in candidates:
        found = unreal.find_object(None, path)
        if found is None:
            found = unreal.load_object(None, path)
        log("tree lookup {0} -> {1}".format(path, found))
        if found is not None:
            return found
    raise RuntimeError("widget tree object not found")


def make_text(tree, box, name, words, top_padding, size=32):
    block = unreal.new_object(unreal.TextBlock, tree, name)
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)
    block.set_editor_property("justification", unreal.TextJustify.CENTER)
    font = block.get_editor_property("font")
    font.set_editor_property("size", size)
    block.set_editor_property("font", font)
    slot = box.add_child(block)
    for prop, value in (
        ("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER),
        ("HorizontalAlignment", unreal.HorizontalAlignment.H_ALIGN_CENTER),
        ("padding", unreal.Margin(0.0, top_padding, 0.0, 0.0)),
        ("Padding", unreal.Margin(0.0, top_padding, 0.0, 0.0)),
    ):
        try:
            slot.set_editor_property(prop, value)
        except Exception:
            pass
    return block


def objects_of(kind):
    return list(unreal.ObjectIterator(kind))


def widget_named(tree, name):
    for obj in objects_of(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() == name:
            return obj
    return None


def member_names(blueprint):
    names = LIB.list_member_variable_names(blueprint)
    return [str(name) for name in names]


def assign_tree_root(tree, box):
    for prop in ("root_widget", "RootWidget"):
        try:
            tree.set_editor_property(prop, box)
            log("assigned tree root via " + prop)
            return True
        except Exception as error:
            log("root assign {0}: {1}".format(prop, error))
    for prop in ("all_widgets", "AllWidgets"):
        try:
            tree.set_editor_property(prop, [box])
            log("assigned tree via " + prop)
            return True
        except Exception as error:
            log("all widgets assign {0}: {1}".format(prop, error))
    return False


def ensure_text_bindings(widget, names):
    text_type = LIB.get_object_reference_type(unreal.TextBlock.static_class())
    for name in names:
        if name in member_names(widget):
            continue
        if not LIB.add_member_variable(widget, name, text_type):
            raise RuntimeError("failed to add widget member " + name)
        log("added widget member " + name)


def ensure_root_box(tree):
    for prop in ("root_widget", "RootWidget"):
        try:
            root = tree.get_editor_property(prop)
            if root is not None:
                return root
        except Exception:
            pass
    for obj in objects_of(unreal.VerticalBox):
        if obj.get_outer() == tree:
            if assign_tree_root(tree, obj):
                return obj
            return obj
    box = unreal.new_object(unreal.VerticalBox, tree, "RootBox")
    assign_tree_root(tree, box)
    for obj in objects_of(unreal.VerticalBox):
        if obj.get_outer() == tree:
            return obj
    raise RuntimeError("widget root is not a vertical box")


def vertical_box_class():
    box_class = getattr(unreal, "VerticalBox", None)
    if box_class is None:
        box_class = unreal.load_class(None, "/Script/UMG.VerticalBox")
    if box_class is None:
        raise RuntimeError("VerticalBox class missing")
    return box_class


def create_widget_asset(name="WBP_DeskStub"):
    unreal.EditorAssetLibrary.make_directory("/Game/UI")
    factory = unreal.WidgetBlueprintFactory()
    box_class = vertical_box_class()
    for prop in ("root_widget_class", "RootWidgetClass"):
        try:
            factory.set_editor_property(prop, box_class)
            log("factory root via " + prop)
            break
        except Exception as error:
            log("factory root {0} skipped: {1}".format(prop, error))
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    return tools.create_asset(name, "/Game/UI", unreal.WidgetBlueprint, factory)


def tree_root(tree):
    boxes = [o for o in objects_of(unreal.VerticalBox) if o.get_outer() == tree]
    for obj in boxes:
        if obj.get_parent() is None:
            return obj
    raise RuntimeError("widget tree has no root vertical box")


def ensure_widget():
    """Terminal panel: dark background, title and how to stand up. Static, no bindings."""
    widget = unreal.EditorAssetLibrary.load_asset(WIDGET_PATH)
    tree = widget_tree(widget)
    if widget_named(tree, "TerminalPanel"):
        log("terminal widget already built")
        return widget
    root = tree_root(tree)
    root.clear_children()
    root.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    panel = unreal.new_object(unreal.Border, tree, "TerminalPanel")
    panel.set_editor_property("brush_color", unreal.LinearColor(0.0, 0.0, 0.0, 0.88))
    panel.set_editor_property("padding", unreal.Margin(48.0, 28.0, 48.0, 28.0))
    panel.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    inner = unreal.new_object(unreal.VerticalBox, tree, "PanelBox")
    make_text(tree, inner, "TerminalTitle", "ТЕРМИНАЛ", 0.0, 44)
    make_text(tree, inner, "StandHint", "Чтобы встать, нажмите Esc", 14.0, 24)
    panel.set_content(inner)
    slot = root.add_child(panel)
    for prop, value in (
        ("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER),
        ("padding", unreal.Margin(0.0, 140.0, 0.0, 0.0)),
    ):
        try:
            slot.set_editor_property(prop, value)
        except Exception as error:
            log("terminal slot {0}: {1}".format(prop, error))
    compiled = LIB.compile_blueprint(widget)
    log("terminal widget compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    return widget


def ensure_hint_widget():
    """Prompt near the crosshair, shown while looking at the monitor in Walk."""
    if unreal.EditorAssetLibrary.does_asset_exist(HINT_PATH):
        widget = unreal.EditorAssetLibrary.load_asset(HINT_PATH)
        tree = widget_tree_at(widget, HINT_PATH)
        if widget_named(tree, "HintLine"):
            log("hint widget already built")
            return widget
        unreal.EditorAssetLibrary.delete_asset(HINT_PATH)
    widget = create_widget_asset("WBP_DeskHint")
    tree = widget_tree_at(widget, HINT_PATH)
    root = tree_root(tree)
    root.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    make_text(tree, root, "HintLine", "E — сесть", 400.0, 30)
    compiled = LIB.compile_blueprint(widget)
    log("hint widget compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    return widget


def add_bool_function(widget, func_name, text_name, shown_visibility):
    if func_name in graph_names(widget):
        LIB.remove_function_graph(widget, func_name)
    editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(widget, func_name)
    bool_type = LIB.get_basic_type_by_name("bool")
    editor.add_graph_input_parameter("bShown", bool_type)
    entry = editor.find_graph_entry_pin()
    branch = editor.add_branch_node()
    connect(entry, branch.find_execute_pin())
    # The input pin lives on the function entry node.
    entry_node = entry.get_owning_node()
    connect(pin_named(entry_node, "bShown"), branch.find_condition_pin())
    text_get = editor.add_get_member_variable_node(text_name)
    show = call(editor, "/Script/UMG.Widget.SetVisibility")
    hide = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result_pin(text_get), pin_named(show, "self"))
    connect(result_pin(text_get), pin_named(hide, "self"))
    set_value(show, "InVisibility", shown_visibility)
    set_value(hide, "InVisibility", "Collapsed")
    connect(branch.find_then_pin(), show.find_execute_pin())
    connect(branch.find_else_pin(), hide.find_execute_pin())
    log("widget function " + func_name)


def player_controller(editor):
    node = call(editor, "/Script/Engine.GameplayStatics.GetPlayerController")
    bind_world(editor, node)
    set_value(node, "PlayerIndex", "0")
    return node


def target_call(editor, path, target):
    node = call(editor, path)
    connect(result_pin(target), pin_named(node, "self"))
    return node


def set_flag(editor, name, value):
    node = editor.add_set_member_variable_node(name)
    set_value(node, name, "true" if value else "false")
    return node


def mesh_visibility(editor, visible):
    getter = editor.add_get_member_variable_node("FirstPersonMesh")
    node = call(editor, "/Script/Engine.SceneComponent.SetVisibility")
    connect(result_pin(getter), pin_named(node, "self"))
    set_value(node, "bNewVisibility", "true" if visible else "false")
    set_value(node, "bPropagateToChildren", "true")
    return node


def widget_func_path(widget_class, func_name):
    paths = (
        "{0}.{1}:{2}".format(WIDGET_PATH, widget_class.get_name(), func_name),
        "{0}.{1}.{2}".format(WIDGET_PATH, widget_class.get_name(), func_name),
        "/Game/UI/WBP_DeskStub.WBP_DeskStub_C:" + func_name,
        "/Game/UI/WBP_DeskStub.WBP_DeskStub_C." + func_name,
    )
    return paths


def widget_call(editor, func_name, shown, widget_class=None):
    """Show or hide a whole widget; no inner bindings needed."""
    var = "DeskWidget" if func_name == "SetTerminalShown" else "HintWidget"
    getter = editor.add_get_member_variable_node(var)
    node = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result_pin(getter), pin_named(node, "self"))
    set_value(node, "InVisibility", "HitTestInvisible" if shown else "Collapsed")
    return node


def build_enter(character, widget_class):
    editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(character, "EnterDesk")
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(set_flag(editor, "bDesk", True))
    controller = player_controller(editor)
    move = target_call(editor, "/Script/Engine.Controller.SetIgnoreMoveInput", controller)
    set_value(move, "bNewMoveInput", "true")
    chain.to(move)
    look = target_call(editor, "/Script/Engine.Controller.SetIgnoreLookInput", controller)
    set_value(look, "bNewLookInput", "true")
    chain.to(look)
    cursor = editor.add_set_member_variable_node("bShowMouseCursor", "/Script/Engine.PlayerController")
    connect(result_pin(controller), pin_named(cursor, "self"))
    set_value(cursor, "bShowMouseCursor", "true")
    chain.to(cursor)
    mode = call(editor, "/Script/UMG.WidgetBlueprintLibrary.SetInputMode_GameAndUIEx")
    connect(result_pin(controller), pin_named(mode, "PlayerController"))
    set_value(mode, "InMouseLockMode", "DoNotLock")
    set_value(mode, "bHideCursorDuringCapture", "false")
    set_value(mode, "bFlushInput", "false")
    chain.to(mode)
    chain.to(widget_call(editor, "SetTerminalShown", True, widget_class))
    chain.to(widget_call(editor, "SetHintShown", False, widget_class))
    chain.to(mesh_visibility(editor, False))
    log("EnterDesk")


def build_exit(character, widget_class):
    editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(character, "ExitDesk")
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(set_flag(editor, "bDesk", False))
    controller = player_controller(editor)
    move = target_call(editor, "/Script/Engine.Controller.ResetIgnoreMoveInput", controller)
    chain.to(move)
    look = target_call(editor, "/Script/Engine.Controller.ResetIgnoreLookInput", controller)
    chain.to(look)
    cursor = editor.add_set_member_variable_node("bShowMouseCursor", "/Script/Engine.PlayerController")
    connect(result_pin(controller), pin_named(cursor, "self"))
    set_value(cursor, "bShowMouseCursor", "false")
    chain.to(cursor)
    mode = call(editor, "/Script/UMG.WidgetBlueprintLibrary.SetInputMode_GameOnly")
    connect(result_pin(controller), pin_named(mode, "PlayerController"))
    set_value(mode, "bFlushInput", "false")
    chain.to(mode)
    chain.to(widget_call(editor, "SetTerminalShown", False, widget_class))
    chain.to(mesh_visibility(editor, True))
    log("ExitDesk")


def build_hint(character, widget_class):
    editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(character, "HintTick")
    entry = editor.find_graph_entry_pin()
    gate = editor.add_branch_node()
    connect(entry, gate.find_execute_pin())
    desk = editor.add_get_member_variable_node("bDesk")
    connect(result_pin(desk), gate.find_condition_pin())
    camera = editor.add_get_member_variable_node("FirstPersonCamera")
    start = call(editor, "/Script/Engine.SceneComponent.K2_GetComponentLocation")
    forward = call(editor, "/Script/Engine.SceneComponent.GetForwardVector")
    connect(result_pin(camera), pin_named(start, "self"))
    connect(result_pin(camera), pin_named(forward, "self"))
    scaled = call(editor, "/Script/Engine.KismetMathLibrary.Multiply_VectorFloat")
    connect(result_pin(forward), pin_named(scaled, "A"))
    set_value(scaled, "B", "800.0, 800.0, 800.0")
    end = call(editor, "/Script/Engine.KismetMathLibrary.Add_VectorVector")
    connect(result_pin(start), pin_named(end, "A"))
    connect(result_pin(scaled), pin_named(end, "B"))
    trace = call(editor, "/Script/Engine.KismetSystemLibrary.LineTraceSingle")
    bind_world(editor, trace)
    start_pin = first_pin(trace, ("Start", "TraceStart"), True)
    end_pin = first_pin(trace, ("End", "TraceEnd"), True)
    connect(result_pin(start), start_pin)
    connect(result_pin(end), end_pin)
    if try_pin(trace, "TraceChannel", True) is not None:
        set_value(trace, "TraceChannel", "Visibility")
    if try_pin(trace, "bTraceComplex", True) is not None:
        set_value(trace, "bTraceComplex", "false")
    if try_pin(trace, "DrawDebugType", True) is not None:
        set_value(trace, "DrawDebugType", "None")
    if try_pin(trace, "bIgnoreSelf", True) is not None:
        set_value(trace, "bIgnoreSelf", "true")
    hit_branch = editor.add_branch_node()
    trace_exec = trace.find_execute_pin()
    if trace_exec.is_valid():
        connect(gate.find_else_pin(), trace_exec)
        then_pin = trace.find_then_pin()
        if then_pin.is_valid():
            connect(then_pin, hit_branch.find_execute_pin())
        else:
            connect(gate.find_else_pin(), hit_branch.find_execute_pin())
    else:
        connect(gate.find_else_pin(), hit_branch.find_execute_pin())
    hit_bool = first_pin(trace, ("ReturnValue", "bHit", "Hit"), False)
    connect(hit_bool, hit_branch.find_condition_pin())
    hide_while_seated = widget_call(editor, "SetHintShown", False, widget_class)
    connect(gate.find_then_pin(), hide_while_seated.find_execute_pin())
    broken = call(editor, "/Script/Engine.GameplayStatics.BreakHitResult")
    broken_hit = first_pin(broken, ("Hit", "InHit", "In Hit"), True)
    out_hit = first_pin(trace, ("OutHit", "HitResult", "Out Hit"), False)
    connect(out_hit, broken_hit)
    tagged = call(editor, "/Script/Engine.Actor.ActorHasTag")
    actor_pin = first_pin(broken, ("HitActor", "Hit Actor", "Actor"), False)
    connect(actor_pin, pin_named(tagged, "self"))
    set_value(tagged, "Tag", "Monitor")
    tag_branch = editor.add_branch_node()
    connect(hit_branch.find_then_pin(), tag_branch.find_execute_pin())
    connect(result_pin(tagged), tag_branch.find_condition_pin())
    zone_branch = editor.add_branch_node()
    zone_flag = editor.add_get_member_variable_node("bInZone")
    connect(tag_branch.find_then_pin(), zone_branch.find_execute_pin())
    connect(result_pin(zone_flag), zone_branch.find_condition_pin())
    show = widget_call(editor, "SetHintShown", True, widget_class)
    hide_miss = widget_call(editor, "SetHintShown", False, widget_class)
    hide_other = widget_call(editor, "SetHintShown", False, widget_class)
    hide_far = widget_call(editor, "SetHintShown", False, widget_class)
    connect(zone_branch.find_then_pin(), show.find_execute_pin())
    connect(zone_branch.find_else_pin(), hide_far.find_execute_pin())
    connect(tag_branch.find_else_pin(), hide_other.find_execute_pin())
    connect(hit_branch.find_else_pin(), hide_miss.find_execute_pin())
    log("HintTick")


def dynamic_cast_node(editor, widget_class):
    options = []
    for name in editor.list_available_nodes([]):
        text = str(name)
        low = text.lower()
        if "cast" in low or "привед" in low:
            options.append(text)
    log("cast menu: " + ", ".join(options[:12]))
    if not options:
        raise RuntimeError("no cast node in menu")
    node = editor.create_node_from_name(options[0], unreal.Vector2D(0.0, 0.0), [])
    base = unreal.load_class(None, "/Script/CoreUObject.Object")
    editor.retarget_node_class(node, base, widget_class)
    return node


def cast_result_pin(node, widget_class):
    return first_pin(
        node,
        (widget_class.get_name(), "AsWBP_DeskStub", "ReturnValue", "Object"),
        False,
    )


def create_widget_node(editor):
    widgets = []
    for name in editor.list_available_nodes([]):
        text = str(name)
        low = text.lower().replace(" ", "")
        if ("create" in low or "создать" in low) and ("widget" in low or "виджет" in low):
            widgets.append(text)
    log("widget create menu: " + ", ".join(widgets[:12]))
    if widgets:
        return editor.create_node_from_name(widgets[0], unreal.Vector2D(0.0, 0.0), [])
    node = call(editor, "/Script/UMG.WidgetBlueprintLibrary.Create")
    bind_world(editor, node)
    return node


def build_setup(character, widget_class):
    editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(character, "SetupDeskUi")
    chain = Chain(editor.find_graph_entry_pin())
    controller = player_controller(editor)
    for var, asset_path in (("DeskWidget", WIDGET_PATH), ("HintWidget", HINT_PATH)):
        created = create_widget_node(editor)
        bind_world(editor, created)
        owning = first_pin(created, ("OwningPlayer", "Player"), True)
        connect(result_pin(controller), owning)
        class_pin = first_pin(created, ("WidgetType", "Class"), True)
        class_path = "{0}.{1}_C".format(asset_path, asset_path.split("/")[-1])
        if not class_pin.set_pin_value(class_path):
            set_value(created, class_pin.get_pin_name(), class_path)
        stored = editor.add_set_member_variable_node(var)
        connect(result_pin(created), pin_named(stored, var))
        chain.to(created)
        chain.to(stored)
        added = call(editor, "/Script/UMG.UserWidget.AddToViewport")
        connect(result_pin(stored), pin_named(added, "self"))
        chain.to(added)
    chain.to(widget_call(editor, "SetTerminalShown", False))
    chain.to(widget_call(editor, "SetHintShown", False))
    timer = call(editor, "/Script/Engine.KismetSystemLibrary.K2_SetTimer")
    bind_world(editor, timer)
    object_pin = timer.find_input_pin("Object")
    if object_pin.is_valid() and not object_pin.list_connected_pins():
        connect(self_pin(editor), object_pin)
    set_value(timer, "FunctionName", "HintTick")
    set_value(timer, "Time", "0.1")
    set_value(timer, "bLooping", "true")
    chain.to(timer)
    log("SetupDeskUi")


def hook_begin_play(character):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    begin = event_editor.find_event_node("ReceiveBeginPlay")
    if begin is None:
        begin = LIB.add_event_override(character, "ReceiveBeginPlay", unreal.IntPoint(0, 800))
        event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    then_pin = begin.find_then_pin()
    guard = 0
    while then_pin.list_connected_pins() and guard < 30:
        then_pin = then_pin.list_connected_pins()[0].get_owning_node().find_then_pin()
        guard += 1
        if not then_pin.is_valid():
            raise RuntimeError("BeginPlay chain has no free then pin")
    setup = call(event_editor, CHARACTER_PATH + ".BP_FirstPersonCharacter_C:SetupDeskUi")
    connect(then_pin, setup.find_execute_pin())
    log("BeginPlay hooks SetupDeskUi")


def list_k2_nodes(event_editor, node_class):
    try:
        return list(event_editor.list_nodes_of_class(node_class))
    except TypeError:
        nodes = []
        event_editor.list_nodes_of_class(nodes, node_class)
        return list(nodes)


def enhanced_input_bound(character, action):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    nodes = list_k2_nodes(event_editor, unreal.K2Node_EnhancedInputAction)
    for node in nodes:
        for prop in ("InputAction", "input_action"):
            try:
                bound = node.get_editor_property(prop)
            except Exception:
                bound = None
        if bound == action:
            return True
        title = str(node.get_node_title())
        if action.get_name() in title:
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
            node = spawn_node(event_editor, needle)
            break
        except RuntimeError:
            continue
    if node is None:
        raise RuntimeError("input event missing " + action_name)
    try:
        set_prop(node, "InputAction", action)
    except Exception:
        log("input node keeps spawned action for " + action_name)
    return event_editor, node


def build_interact(character, interact, exit_action):
    event_editor, sit = input_event(character, interact)
    triggered = pin_named(sit, "Triggered")
    gate_zone = event_editor.add_branch_node()
    connect(triggered, gate_zone.find_execute_pin())
    zone = event_editor.add_get_member_variable_node("bInZone")
    connect(result_pin(zone), gate_zone.find_condition_pin())
    gate_walk = event_editor.add_branch_node()
    connect(gate_zone.find_then_pin(), gate_walk.find_execute_pin())
    desk = event_editor.add_get_member_variable_node("bDesk")
    inverted = call(event_editor, "/Script/Engine.KismetMathLibrary.Not_PreBool")
    connect(result_pin(desk), pin_named(inverted, "A"))
    connect(result_pin(inverted), gate_walk.find_condition_pin())
    enter = call(event_editor, CHARACTER_PATH + ".BP_FirstPersonCharacter_C:EnterDesk")
    connect(gate_walk.find_then_pin(), enter.find_execute_pin())

    event_editor, stand = input_event(character, exit_action)
    stand_gate = event_editor.add_branch_node()
    connect(pin_named(stand, "Triggered"), stand_gate.find_execute_pin())
    desk_stand = event_editor.add_get_member_variable_node("bDesk")
    connect(result_pin(desk_stand), stand_gate.find_condition_pin())
    leave = call(event_editor, CHARACTER_PATH + ".BP_FirstPersonCharacter_C:ExitDesk")
    connect(stand_gate.find_then_pin(), leave.find_execute_pin())
    log("input events")


def splice_jump(character):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    nodes = list_k2_nodes(event_editor, unreal.K2Node_EnhancedInputAction)
    jump_action = unreal.EditorAssetLibrary.load_asset(ACTION_DIR + "/IA_Jump")
    jump_name = jump_action.get_name()
    for node in nodes:
        matched = False
        for prop in ("InputAction", "input_action"):
            try:
                if node.get_editor_property(prop) == jump_action:
                    matched = True
                    break
            except Exception:
                pass
        if not matched:
            title = str(node.get_node_title())
            if jump_name not in title and "Jump" not in title:
                continue
        gated = False
        for pin_name in ("Started", "Triggered", "Completed"):
            pin = node.find_output_pin(pin_name)
            if not pin.is_valid() or not pin.list_connected_pins():
                continue
            targets = pin.list_connected_pins()
            branch = event_editor.add_branch_node()
            desk = event_editor.add_get_member_variable_node("bDesk")
            inverted = call(event_editor, "/Script/Engine.KismetMathLibrary.Not_PreBool")
            connect(result_pin(desk), pin_named(inverted, "A"))
            connect(result_pin(inverted), branch.find_condition_pin())
            pin.break_pin_links()
            connect(pin, branch.find_execute_pin())
            for target in targets:
                connect(branch.find_then_pin(), target)
            log("jump gated on " + pin_name)
            gated = True
        if gated:
            return
    log("jump gate skipped, IA_Jump has no wired pins")


def overlap_event(character, event_name, in_zone):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    if event_editor.find_event_node(event_name) is not None:
        log("overlap event exists " + event_name)
        return
    node = LIB.add_event_override(character, event_name, unreal.IntPoint(0, 1600 if in_zone else 1900))
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    tagged = call(event_editor, "/Script/Engine.Actor.ActorHasTag")
    connect(pin_named(node, "OtherActor"), pin_named(tagged, "self"))
    set_value(tagged, "Tag", "MonitorZone")
    branch = event_editor.add_branch_node()
    connect(node.find_then_pin(), branch.find_execute_pin())
    connect(result_pin(tagged), branch.find_condition_pin())
    setter = set_flag(event_editor, "bInZone", in_zone)
    connect(branch.find_then_pin(), setter.find_execute_pin())
    log(event_name)


def refresh_hint_setup(character, widget_class):
    if "HintWidget" not in member_names(character):
        hint_class = unreal.EditorAssetLibrary.load_asset(HINT_PATH).generated_class()
        LIB.add_member_variable(character, "HintWidget", LIB.get_object_reference_type(hint_class))
    for existing in graph_names(character):
        if existing.split("_")[0] in ("HintTick", "SetupDeskUi", "EnterDesk", "ExitDesk"):
            LIB.remove_function_graph(character, existing)
            log("removed graph " + existing)
    LIB.compile_blueprint(character)
    log("graphs after removal: " + ", ".join(graph_names(character)))
    build_enter(character, widget_class)
    build_exit(character, widget_class)
    build_hint(character, widget_class)
    build_setup(character, widget_class)
    compiled = LIB.compile_blueprint(character)
    log("refresh hint setup compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(character)


def build_character(widget_class):
    if widget_class is None:
        widget_class = unreal.EditorAssetLibrary.load_blueprint_class(WIDGET_PATH)
    character = unreal.EditorAssetLibrary.load_asset(CHARACTER_PATH)
    names = graph_names(character)
    interact = unreal.EditorAssetLibrary.load_asset(ACTION_DIR + "/IA_Sit")
    leave = unreal.EditorAssetLibrary.load_asset(ACTION_DIR + "/IA_Stand")
    if "EnterDesk" in names:
        if enhanced_input_bound(character, interact):
            log("character logic already present")
            refresh_hint_setup(character, widget_class)
            return character
        log("character desk functions exist, adding input")
    bool_type = LIB.get_basic_type_by_name("bool")
    widget_type = LIB.get_object_reference_type(widget_class)
    vars_on_char = member_names(character)
    if "bDesk" not in vars_on_char:
        LIB.add_member_variable(character, "bDesk", bool_type)
    if "bInZone" not in vars_on_char:
        LIB.add_member_variable(character, "bInZone", bool_type)
    if "DeskWidget" not in vars_on_char:
        LIB.add_member_variable(character, "DeskWidget", widget_type)
    if "EnterDesk" not in names:
        build_enter(character, widget_class)
        build_exit(character, widget_class)
        build_hint(character, widget_class)
        build_setup(character, widget_class)
        LIB.compile_blueprint(character)
        hook_begin_play(character)
    if not enhanced_input_bound(character, interact):
        build_interact(character, interact, leave)
    splice_jump(character)
    overlap_event(character, "ReceiveActorBeginOverlap", True)
    overlap_event(character, "ReceiveActorEndOverlap", False)
    compiled = LIB.compile_blueprint(character)
    log("character compile " + str(compiled))
    if not compiled:
        error_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
        try:
            bad = list(error_editor.list_nodes_with_errors())
        except TypeError:
            bad = []
            error_editor.list_nodes_with_errors(bad)
        log("character compile errors " + str(len(bad)))
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    return character


def ensure_zone():
    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    zone = None
    monitor = None
    for actor in actors.get_all_level_actors():
        label = actor.get_actor_label()
        if label == "MonitorZone":
            zone = actor
        if label == "Monitor":
            monitor = actor
    if monitor is None:
        raise RuntimeError("Monitor actor missing")
    if not monitor.actor_has_tag("Monitor"):
        tags = list(monitor.tags)
        tags.append("Monitor")
        monitor.tags = tags
        log("tagged Monitor")
    else:
        log("Monitor already tagged")
    if zone is None:
        zone = actors.spawn_actor_from_class(
            unreal.TriggerBox, unreal.Vector(416.0, 220.0, 100.0), unreal.Rotator(0.0, 0.0, 0.0)
        )
        zone.set_actor_label("MonitorZone")
        log("spawned MonitorZone")
    zone.set_actor_location(unreal.Vector(416.0, 220.0, 100.0), False, False)
    tags = list(zone.tags)
    if "MonitorZone" not in [str(tag) for tag in tags]:
        tags.append("MonitorZone")
        zone.tags = tags
    box = zone.get_component_by_class(unreal.BoxComponent)
    box.set_box_extent(unreal.Vector(80.0, 90.0, 120.0), True)
    box.set_collision_profile_name("OverlapAllDynamic")
    box.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    try:
        ignore = getattr(unreal.CollisionResponse, "ECR_IGNORE", None)
        if ignore is None:
            ignore = getattr(unreal.CollisionResponseType, "ECR_IGNORE", 0)
        box.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, ignore)
        log("zone visibility response ignore")
    except Exception as error:
        log("visibility response skipped: " + str(error))
    set_prop(box, "generate_overlap_events", True)
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    log("zone saved")


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("focus 03\n")
    sit = ensure_action("IA_Sit")
    stand = ensure_action("IA_Stand")
    context = unreal.EditorAssetLibrary.load_asset(IMC_PATH)
    ensure_key(context, sit, "E")
    ensure_key(context, stand, "Escape")
    unreal.EditorAssetLibrary.save_loaded_asset(context)
    widget = ensure_widget()
    ensure_hint_widget()
    compiled = LIB.compile_blueprint(widget)
    log("widget compile final " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    widget_class = widget.generated_class()
    if widget_class is None:
        widget_class = unreal.EditorAssetLibrary.load_blueprint_class(WIDGET_PATH)
    log("widget class " + str(widget_class.get_name()) if widget_class else "widget class missing")
    build_character(widget_class)
    ensure_zone()
    log("done")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
        raise
