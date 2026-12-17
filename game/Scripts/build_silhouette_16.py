# Slice 16. Silhouette appears after the fifth code, blocks the desk, and leaves on a photo.
import sys
import traceback

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import importlib
import build_desktop_12 as desk
importlib.reload(desk)

LOG_PATH = r"c:\cursor\code0x01\game\Saved\silhouette16.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CLASS = CHAR + ".BP_FirstPersonCharacter_C"
TARGET = "/Game/FirstPerson/Blueprints/BP_PhotoTarget.BP_PhotoTarget_C"
UI = "/Game/UI"
WIDGET = UI + "/WBP_NoSignal"
WIDGET_CLASS = WIDGET + ".WBP_NoSignal_C"
LIB = unreal.BlueprintEditorLibrary
MATH = "/Script/Engine.KismetMathLibrary."
SYS = "/Script/Engine.KismetSystemLibrary."
ACTOR = "/Script/Engine.Actor."
LINES = []


def log(text):
    LINES.append(str(text))
    print(text)


def flush():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


def set_prop(obj, names, value):
    if isinstance(names, str):
        names = (names,)
    for name in names:
        for candidate in (name, name[:1].lower() + name[1:], name[:1].upper() + name[1:]):
            try:
                obj.set_editor_property(candidate, value)
                return
            except Exception:
                pass


def call_first(editor, paths):
    last = None
    for path in paths:
        try:
            return desk.call(editor, path)
        except RuntimeError as error:
            last = error
    raise last


def bind_world(editor, node):
    world = node.find_input_pin("WorldContextObject")
    if world.is_valid() and not world.list_connected_pins():
        desk.connect(self_pin(editor), world)


def self_pin(editor):
    names = [str(name) for name in editor.list_available_nodes([])]
    for name in names:
        short = name.split("|")[-1].lower().replace(" ", "")
        if short in ("self", "this", "себя", "ссылканасебя", "получитьссылкунасебя"):
            node = editor.create_node_from_name(name, unreal.Vector2D(0.0, 0.0), [])
            pin = desk.try_pin(node, "self", False) or desk.try_pin(node, "ReturnValue", False)
            if pin is not None:
                return pin
    raise RuntimeError("no self node")


def spawn(editor, needles):
    names = [str(name) for name in editor.list_available_nodes([])]
    for needle in needles:
        matches = [name for name in names if needle in name]
        if not matches:
            loose = needle.lower().replace(" ", "")
            matches = [name for name in names if loose in name.lower().replace(" ", "")]
        if matches:
            node = editor.create_node_from_name(matches[0], unreal.Vector2D(0.0, 0.0), [])
            if node is not None:
                log("spawn " + matches[0])
                return node
    raise RuntimeError("no node " + ",".join(needles))


def out_pin(node, names):
    return desk.first_pin(node, names, False)


def lit_int(editor, number):
    return desk.literal_int(editor, number)


def lit_bool(editor, value):
    node = desk.call(editor, SYS + "MakeLiteralBool")
    desk.set_value(node, "Value", "true" if value else "false")
    return desk.result_pin(node)


def set_member(editor, name, source):
    node = editor.add_set_member_variable_node(name)
    desk.connect(source, desk.pin_named(node, name))
    return node


def compare_int(editor, left, op, right):
    node = desk.call(editor, MATH + op)
    desk.connect(left, desk.pin_named(node, "A"))
    if isinstance(right, int):
        desk.set_value(node, "B", str(right))
    else:
        desk.connect(right, desk.pin_named(node, "B"))
    return desk.result_pin(node)


def both(editor, left, right):
    node = desk.call(editor, MATH + "BooleanAND")
    desk.connect(left, desk.pin_named(node, "A"))
    desk.connect(right, desk.pin_named(node, "B"))
    return desk.result_pin(node)


def block_flag(editor):
    visible = desk.get_var(editor, "bSilVisible")
    seated = desk.get_var(editor, "bDesk")
    span = both(
        editor,
        compare_int(editor, desk.get_var(editor, "StageIndex"), "GreaterEqual_IntInt", 5),
        compare_int(editor, desk.get_var(editor, "StageIndex"), "LessEqual_IntInt", 8),
    )
    return both(editor, both(editor, visible, seated), span)


def insert_before(node, fresh):
    previous = desk.unlink_exec(node.find_execute_pin())
    desk.connect(previous, fresh.find_execute_pin())
    desk.connect(fresh.find_then_pin(), node.find_execute_pin())


def gate_entry(editor):
    entry = editor.find_graph_entry_pin()
    if not entry.list_connected_pins():
        raise RuntimeError("empty entry")
    branch = editor.add_branch_node()
    desk.connect(block_flag(editor), branch.find_condition_pin())
    insert_before_pin(entry, branch)
    desk.connect(branch.find_else_pin(), entry.list_connected_pins()[0])
    # insert_before_pin already moved the old link onto the branch execute.
    # The else must continue the old body. insert_before_pin connects branch.then
    # to the old target, which is wrong for a gate. Do it explicitly below.


def insert_before_pin(exec_pin, fresh):
    previous = desk.unlink_exec(exec_pin)
    desk.connect(previous, fresh.find_execute_pin())
    return previous


def gate_function(bp, name):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
    if desk.graph_mentions(editor, "bSilVisible"):
        log("gate already " + name)
        return
    entry = editor.find_graph_entry_pin()
    old = desk.unlink_exec(entry)
    branch = editor.add_branch_node()
    desk.connect(entry, branch.find_execute_pin())
    desk.connect(block_flag(editor), branch.find_condition_pin())
    desk.connect(branch.find_else_pin(), old)
    log("gated " + name)


def drop_loose_calls(editor, function):
    loose = []
    for node in desk.all_nodes(editor):
        if function not in str(node.get_node_title()):
            continue
        pin = node.find_execute_pin()
        if not pin.is_valid() or not list(pin.list_connected_pins()):
            loose.append(node)
    if loose:
        editor.remove_nodes(loose)
        log("removed loose " + function)


def splice_call_after(bp, graph, title, function):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    drop_loose_calls(editor, function)
    if desk.graph_mentions(editor, function):
        log("splice already " + graph + " " + function)
        return
    found = None
    for node in desk.all_nodes(editor):
        if str(node.get_node_title()) == title:
            found = node
            break
    if found is None:
        raise RuntimeError("no node {0} in {1}".format(title, graph))
    call = desk.call(editor, CLASS + ":" + function)
    then_pin = found.find_then_pin()
    nxt = None
    if then_pin.list_connected_pins():
        nxt = desk.unlink_exec(then_pin)
    desk.connect(then_pin, call.find_execute_pin())
    if nxt is not None:
        desk.connect(call.find_then_pin(), nxt)
    log("spliced " + function + " after " + title + " in " + graph)


def splice_call_entry(bp, graph, function):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    drop_loose_calls(editor, function)
    if desk.graph_mentions(editor, function):
        log("entry already " + graph + " " + function)
        return
    entry = editor.find_graph_entry_pin()
    call = desk.call(editor, CLASS + ":" + function)
    if entry.list_connected_pins():
        old = desk.unlink_exec(entry)
        desk.connect(entry, call.find_execute_pin())
        desk.connect(call.find_then_pin(), old)
    else:
        desk.connect(entry, call.find_execute_pin())
    log("entry " + function + " in " + graph)


def build_widget():
    if unreal.EditorAssetLibrary.does_asset_exist(WIDGET):
        unreal.EditorAssetLibrary.delete_asset(WIDGET)
    factory = unreal.WidgetBlueprintFactory()
    set_prop(factory, ("root_widget_class", "RootWidgetClass"), unreal.CanvasPanel.static_class())
    widget = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "WBP_NoSignal", UI, unreal.WidgetBlueprint, factory
    )
    if widget is None:
        raise RuntimeError("widget was not created")
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    tree = unreal.load_object(None, WIDGET + ".WBP_NoSignal:WidgetTree")
    if tree is None:
        raise RuntimeError("no widget tree")
    root = None
    for obj in unreal.ObjectIterator(unreal.Widget):
        path = str(obj.get_path_name())
        if path.endswith("WBP_NoSignal:WidgetTree.VerticalBox_0"):
            root = obj
            break
    if root is None:
        raise RuntimeError("no root box")
    border = unreal.new_object(unreal.Border, tree, "SignalShade")
    border.set_editor_property("brush_color", unreal.LinearColor(0.02, 0.02, 0.02, 0.94))
    slot = root.add_child(border)
    try:
        size = slot.get_editor_property("size")
        size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
        size.set_editor_property("value", 1.0)
        slot.set_editor_property("size", size)
    except Exception as error:
        log("slot size " + str(error).splitlines()[0])
    text = unreal.new_object(unreal.TextBlock, tree, "SignalText")
    text.set_editor_property("text", "Нет сигнала")
    text.set_editor_property("justification", unreal.TextJustify.CENTER)
    font = text.get_editor_property("font")
    face = unreal.load_asset("/Game/UI/Fonts/Tiny5Font")
    if face is not None:
        font.set_editor_property("font_object", face)
        font.set_editor_property("typeface_font_name", "Regular")
    font.set_editor_property("size", 42)
    text.set_editor_property("font", font)
    tint = text.get_editor_property("color_and_opacity")
    tint.set_editor_property("specified_color", unreal.LinearColor(0.75, 0.82, 0.75, 1))
    text.set_editor_property("color_and_opacity", tint)
    border.add_child(text)
    unreal.EditorAssetLibrary.save_asset(WIDGET)
    LIB.compile_blueprint(widget)
    log("widget created")


def add_members(bp):
    desk.ensure_member(bp, "bSilVisible", desk.basic("bool"))
    desk.ensure_member(bp, "SilRemain", desk.basic("real"))
    desk.ensure_member(bp, "SilStamp", desk.basic("real"))
    kind = LIB.get_object_reference_type(unreal.EditorAssetLibrary.load_blueprint_class(WIDGET))
    desk.ensure_member(bp, "NoSignalWidget", kind)


def apply_mesh(editor, chain):
    actors = desk.call(editor, "/Script/Engine.GameplayStatics.GetAllActorsOfClass")
    bind_world(editor, actors)
    desk.set_value(actors, "ActorClass", "/Script/Engine.StaticMeshActor")
    loop = spawn(editor, ("ForEachLoop", "ForEach", "Длякаждого", "Для каждого"))
    desk.connect(desk.result_pin(actors), desk.first_pin(loop, ("Array",), True))
    chain.to(actors)
    desk.connect(actors.find_then_pin(), desk.first_pin(loop, ("Exec", "execute"), True))
    element = out_pin(loop, ("Array Element", "ArrayElement"))
    body = out_pin(loop, ("LoopBody", "Loop Body"))
    comp = desk.call(editor, ACTOR + "GetComponentByClass")
    desk.connect(element, desk.pin_named(comp, "self"))
    desk.set_value(comp, "ComponentClass", TARGET)
    valid = desk.call(editor, SYS + "IsValid")
    desk.connect(desk.result_pin(comp), desk.first_pin(valid, ("Object",), True))
    gate = editor.add_branch_node()
    desk.connect(body, gate.find_execute_pin())
    desk.connect(desk.result_pin(valid), gate.find_condition_pin())
    ident = desk.call(editor, TARGET + ":GetTargetId")
    desk.connect(desk.result_pin(comp), desk.pin_named(ident, "self"))
    same = desk.call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    desk.connect(desk.result_pin(ident), desk.pin_named(same, "A"))
    desk.set_value(same, "B", "silhouette")
    match = editor.add_branch_node()
    desk.connect(gate.find_then_pin(), ident.find_execute_pin())
    desk.connect(ident.find_then_pin(), match.find_execute_pin())
    desk.connect(desk.result_pin(same), match.find_condition_pin())
    flipped = desk.call(editor, MATH + "Not_PreBool")
    desk.connect(desk.get_var(editor, "bSilVisible"), desk.pin_named(flipped, "A"))
    parent = desk.call(editor, ACTOR + "GetAttachParentActor")
    desk.connect(element, desk.pin_named(parent, "self"))
    has_parent = desk.call(editor, SYS + "IsValid")
    desk.connect(desk.result_pin(parent), desk.first_pin(has_parent, ("Object",), True))
    choose = editor.add_branch_node()
    desk.connect(match.find_then_pin(), choose.find_execute_pin())
    desk.connect(desk.result_pin(has_parent), choose.find_condition_pin())
    alone = paint_actor(editor, element, desk.result_pin(flipped), desk.get_var(editor, "bSilVisible"))
    desk.connect(choose.find_else_pin(), alone.find_execute_pin())
    listed = desk.call(editor, ACTOR + "GetAttachedActors")
    desk.connect(desk.result_pin(parent), desk.pin_named(listed, "self"))
    desk.set_value(listed, "bResetArray", "true")
    parts = spawn(editor, ("ForEachLoop", "ForEach", "Длякаждого", "Для каждого"))
    desk.connect(
        desk.first_pin(listed, ("OutActors", "ReturnValue", "AttachedActors"), False),
        desk.first_pin(parts, ("Array",), True),
    )
    desk.connect(choose.find_then_pin(), desk.first_pin(parts, ("Exec", "execute"), True))
    part = out_pin(parts, ("Array Element", "ArrayElement"))
    part_body = out_pin(parts, ("LoopBody", "Loop Body"))
    part_comp = desk.call(editor, ACTOR + "GetComponentByClass")
    desk.connect(part, desk.pin_named(part_comp, "self"))
    desk.set_value(part_comp, "ComponentClass", TARGET)
    part_ok = desk.call(editor, SYS + "IsValid")
    desk.connect(desk.result_pin(part_comp), desk.first_pin(part_ok, ("Object",), True))
    part_gate = editor.add_branch_node()
    desk.connect(part_body, part_gate.find_execute_pin())
    desk.connect(desk.result_pin(part_ok), part_gate.find_condition_pin())
    part_id = desk.call(editor, TARGET + ":GetTargetId")
    desk.connect(desk.result_pin(part_comp), desk.pin_named(part_id, "self"))
    part_same = desk.call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    desk.connect(desk.result_pin(part_id), desk.pin_named(part_same, "A"))
    desk.set_value(part_same, "B", "silhouette")
    part_match = editor.add_branch_node()
    desk.connect(part_gate.find_then_pin(), part_id.find_execute_pin())
    desk.connect(part_id.find_then_pin(), part_match.find_execute_pin())
    desk.connect(desk.result_pin(part_same), part_match.find_condition_pin())
    shown = paint_actor(editor, part, desk.result_pin(flipped), desk.get_var(editor, "bSilVisible"))
    desk.connect(part_match.find_then_pin(), shown.find_execute_pin())
    parked_missing = paint_actor(editor, part, lit_bool(editor, True), lit_bool(editor, False))
    desk.connect(part_gate.find_else_pin(), parked_missing.find_execute_pin())
    parked_other = paint_actor(editor, part, lit_bool(editor, True), lit_bool(editor, False))
    desk.connect(part_match.find_else_pin(), parked_other.find_execute_pin())


def paint_actor(editor, actor_pin, hidden_pin, solid_pin):
    hidden = desk.call(editor, ACTOR + "SetActorHiddenInGame")
    desk.connect(actor_pin, desk.pin_named(hidden, "self"))
    desk.connect(hidden_pin, desk.pin_named(hidden, "bNewHidden"))
    solid = desk.call(editor, ACTOR + "SetActorEnableCollision")
    desk.connect(actor_pin, desk.pin_named(solid, "self"))
    desk.connect(solid_pin, desk.pin_named(solid, "bNewActorEnableCollision"))
    desk.connect(hidden.find_then_pin(), solid.find_execute_pin())
    return hidden


def build_apply(bp):
    editor = desk.clear_function(bp, "SilApply")
    apply_mesh(editor, desk.Chain(editor.find_graph_entry_pin()))
    log("SilApply")


def build_hide_show(bp):
    for name, shown in (("SilHide", False), ("SilShow", True)):
        editor = desk.clear_function(bp, name)
        chain = desk.Chain(editor.find_graph_entry_pin())
        chain.to(set_member(editor, "bSilVisible", lit_bool(editor, shown)))
        chain.to(desk.call(editor, CLASS + ":SilApply"))
        log(name)


def build_roll(bp):
    editor = desk.clear_function(bp, "SilRoll")
    chain = desk.Chain(editor.find_graph_entry_pin())
    chain.to(desk.call(editor, CLASS + ":SilHide"))
    roll = desk.call(editor, MATH + "RandomIntegerInRange")
    desk.set_value(roll, "Min", "40")
    desk.set_value(roll, "Max", "90")
    number = call_first(
        editor,
        (MATH + "Conv_IntToDouble", MATH + "Conv_IntToFloat"),
    )
    desk.connect(desk.result_pin(roll), desk.pin_named(number, "InInt"))
    chain.to(set_member(editor, "SilRemain", desk.result_pin(number)))
    chain.to(set_member(editor, "SilStamp", desk.get_var(editor, "ElapsedSeconds")))
    text = desk.call(editor, "/Script/Engine.KismetStringLibrary.Conv_IntToString")
    desk.connect(desk.result_pin(roll), desk.pin_named(text, "InInt"))
    line = desk.call(editor, "/Script/Engine.KismetStringLibrary.Concat_StrStr")
    desk.set_value(line, "A", "sil roll ")
    desk.connect(desk.result_pin(text), desk.pin_named(line, "B"))
    printed = desk.call(editor, SYS + "PrintString")
    bind_world(editor, printed)
    desk.connect(desk.result_pin(line), desk.pin_named(printed, "InString"))
    desk.set_value(printed, "bPrintToScreen", "false")
    desk.set_value(printed, "bPrintToLog", "true")
    chain.to(printed)
    log("SilRoll")


def build_clear(bp):
    editor = desk.clear_function(bp, "SilClear")
    chain = desk.Chain(editor.find_graph_entry_pin())
    chain.to(set_member(editor, "SilRemain", desk.literal_float(editor, 0)))
    chain.to(set_member(editor, "SilStamp", desk.get_var(editor, "ElapsedSeconds")))
    chain.to(desk.call(editor, CLASS + ":SilHide"))
    chain.to(desk.call(editor, CLASS + ":SilSync"))
    log("SilClear")


def build_note(bp):
    editor = desk.clear_function(bp, "SilNote")
    entry = editor.find_graph_entry_pin()
    five = editor.add_branch_node()
    desk.connect(entry, five.find_execute_pin())
    desk.connect(
        compare_int(editor, desk.get_var(editor, "StageIndex"), "EqualEqual_IntInt", 5),
        five.find_condition_pin(),
    )
    desk.connect(five.find_then_pin(), desk.call(editor, CLASS + ":SilRoll").find_execute_pin())
    nine = editor.add_branch_node()
    desk.connect(five.find_else_pin(), nine.find_execute_pin())
    desk.connect(
        compare_int(editor, desk.get_var(editor, "StageIndex"), "EqualEqual_IntInt", 9),
        nine.find_condition_pin(),
    )
    show = desk.call(editor, CLASS + ":SilShow")
    desk.connect(nine.find_then_pin(), show.find_execute_pin())
    remain = set_member(editor, "SilRemain", desk.literal_float(editor, 0))
    desk.connect(show.find_then_pin(), remain.find_execute_pin())
    sync = desk.call(editor, CLASS + ":SilSync")
    desk.connect(remain.find_then_pin(), sync.find_execute_pin())
    log("SilNote")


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
    names = []
    for pin in node.list_output_pins():
        name = str(pin.get_pin_name())
        names.append(name)
        low = name.lower()
        if low in ("then", "execute", "exec"):
            continue
        if "fail" in low or "else" in low:
            continue
        return pin
    raise RuntimeError("cast output missing " + ",".join(names))


def paint_signal(editor, chain, widget):
    show = editor.add_branch_node()
    playing = compare_int(editor, desk.get_var(editor, "GamePhase"), "EqualEqual_IntInt", 1)
    desk.connect(both(editor, block_flag(editor), playing), show.find_condition_pin())
    chain.to(show)
    visible = desk.call(editor, "/Script/UMG.Widget.SetVisibility")
    desk.connect(widget, desk.pin_named(visible, "self"))
    desk.set_value(visible, "InVisibility", "Visible")
    hidden = desk.call(editor, "/Script/UMG.Widget.SetVisibility")
    desk.connect(widget, desk.pin_named(hidden, "self"))
    desk.set_value(hidden, "InVisibility", "Collapsed")
    desk.connect(show.find_then_pin(), visible.find_execute_pin())
    desk.connect(show.find_else_pin(), hidden.find_execute_pin())


def build_sync(bp):
    editor = desk.clear_function(bp, "SilSync")
    chain = desk.Chain(editor.find_graph_entry_pin())
    valid = desk.call(editor, SYS + "IsValid")
    desk.connect(desk.get_var(editor, "NoSignalWidget"), desk.first_pin(valid, ("Object",), True))
    missing = editor.add_branch_node()
    desk.connect(desk.result_pin(valid), missing.find_condition_pin())
    chain.to(missing)
    held = dynamic_cast(editor, unreal.UserWidget.static_class())
    desk.connect(desk.get_var(editor, "NoSignalWidget"), desk.first_pin(held, ("Object",), True))
    desk.connect(missing.find_then_pin(), held.find_execute_pin())
    paint_signal(editor, desk.Chain(held.find_then_pin()), cast_out(held))
    created = desk.call(editor, "/Script/UMG.WidgetBlueprintLibrary.Create")
    bind_world(editor, created)
    controller = desk.call(editor, "/Script/Engine.GameplayStatics.GetPlayerController")
    bind_world(editor, controller)
    desk.set_value(controller, "PlayerIndex", "0")
    desk.connect(desk.result_pin(controller), desk.first_pin(created, ("OwningPlayer",), True))
    desk.set_value(created, "WidgetType", WIDGET_CLASS)
    widget_class = unreal.EditorAssetLibrary.load_blueprint_class(WIDGET)
    cast = dynamic_cast(editor, widget_class)
    desk.connect(desk.result_pin(created), desk.first_pin(cast, ("Object",), True))
    stored = set_member(editor, "NoSignalWidget", cast_out(cast))
    added = desk.call(editor, "/Script/UMG.UserWidget.AddToViewport")
    desk.connect(cast_out(cast), desk.pin_named(added, "self"))
    desk.set_value(added, "ZOrder", "220")
    collapsed = desk.call(editor, "/Script/UMG.Widget.SetVisibility")
    desk.connect(cast_out(cast), desk.pin_named(collapsed, "self"))
    desk.set_value(collapsed, "InVisibility", "Collapsed")
    desk.connect(missing.find_else_pin(), created.find_execute_pin())
    desk.connect(created.find_then_pin(), cast.find_execute_pin())
    desk.connect(cast.find_then_pin(), stored.find_execute_pin())
    desk.connect(stored.find_then_pin(), added.find_execute_pin())
    desk.connect(added.find_then_pin(), collapsed.find_execute_pin())
    paint_signal(editor, desk.Chain(collapsed.find_then_pin()), cast_out(cast))
    log("SilSync")


def timer_node(editor, kind, function_name, seconds=None):
    node = desk.call(editor, SYS + kind)
    bind_world(editor, node)
    owner = node.find_input_pin("Object")
    if owner.is_valid() and not owner.list_connected_pins():
        desk.connect(self_pin(editor), owner)
    desk.set_value(node, "FunctionName", function_name)
    if seconds is not None:
        desk.set_value(node, "Time", seconds)
        desk.set_value(node, "bLooping", "false")
    return node


def build_caption(editor, chain):
    widget = editor.add_get_member_variable_node("CaptionWidget")
    shown = desk.call(editor, "/Script/UMG.Widget.SetVisibility")
    desk.connect(desk.result_pin(widget), desk.pin_named(shown, "self"))
    desk.set_value(shown, "InVisibility", "HitTestInvisible")
    chain.to(shown)
    chain.to(timer_node(editor, "K2_ClearTimer", "HidePhotoCaption"))
    chain.to(timer_node(editor, "K2_SetTimer", "HidePhotoCaption", "2.0"))


def build_dismiss(bp):
    editor = desk.clear_function(bp, "SilDismiss")
    chain = desk.Chain(editor.find_graph_entry_pin())
    chain.to(desk.call(editor, CLASS + ":SilRoll"))
    chain.to(desk.call(editor, CLASS + ":SilSync"))
    build_caption(editor, chain)
    log("SilDismiss")


def build_tick(bp):
    editor = desk.clear_function(bp, "SilTick")
    entry = editor.find_graph_entry_pin()
    nine = editor.add_branch_node()
    desk.connect(entry, nine.find_execute_pin())
    desk.connect(
        compare_int(editor, desk.get_var(editor, "StageIndex"), "EqualEqual_IntInt", 9),
        nine.find_condition_pin(),
    )
    show = desk.call(editor, CLASS + ":SilShow")
    desk.connect(nine.find_then_pin(), show.find_execute_pin())
    remain = set_member(editor, "SilRemain", desk.literal_float(editor, 0))
    desk.connect(show.find_then_pin(), remain.find_execute_pin())
    sync = desk.call(editor, CLASS + ":SilSync")
    desk.connect(remain.find_then_pin(), sync.find_execute_pin())
    outside = editor.add_branch_node()
    desk.connect(nine.find_else_pin(), outside.find_execute_pin())
    low = compare_int(editor, desk.get_var(editor, "StageIndex"), "Less_IntInt", 5)
    high = compare_int(editor, desk.get_var(editor, "StageIndex"), "Greater_IntInt", 8)
    either = desk.call(editor, MATH + "BooleanOR")
    desk.connect(low, desk.pin_named(either, "A"))
    desk.connect(high, desk.pin_named(either, "B"))
    desk.connect(desk.result_pin(either), outside.find_condition_pin())
    seen = editor.add_branch_node()
    desk.connect(outside.find_else_pin(), seen.find_execute_pin())
    desk.connect(desk.get_var(editor, "bSilVisible"), seen.find_condition_pin())
    desk.connect(seen.find_then_pin(), desk.call(editor, CLASS + ":SilSync").find_execute_pin())
    waiting = editor.add_branch_node()
    desk.connect(seen.find_else_pin(), waiting.find_execute_pin())
    pending = call_first(
        editor,
        (MATH + "Greater_DoubleDouble", MATH + "Greater_FloatFloat"),
    )
    desk.connect(desk.get_var(editor, "SilRemain"), desk.pin_named(pending, "A"))
    desk.set_value(pending, "B", "0.0")
    desk.connect(desk.result_pin(pending), waiting.find_condition_pin())
    delta = call_first(
        editor,
        (MATH + "Subtract_DoubleDouble", MATH + "Subtract_FloatFloat"),
    )
    desk.connect(desk.get_var(editor, "ElapsedSeconds"), desk.pin_named(delta, "A"))
    desk.connect(desk.get_var(editor, "SilStamp"), desk.pin_named(delta, "B"))
    left = call_first(
        editor,
        (MATH + "Subtract_DoubleDouble", MATH + "Subtract_FloatFloat"),
    )
    desk.connect(desk.get_var(editor, "SilRemain"), desk.pin_named(left, "A"))
    desk.connect(desk.result_pin(delta), desk.pin_named(left, "B"))
    stored = set_member(editor, "SilRemain", desk.result_pin(left))
    desk.connect(waiting.find_then_pin(), stored.find_execute_pin())
    stamp = set_member(editor, "SilStamp", desk.get_var(editor, "ElapsedSeconds"))
    desk.connect(stored.find_then_pin(), stamp.find_execute_pin())
    due = editor.add_branch_node()
    desk.connect(stamp.find_then_pin(), due.find_execute_pin())
    done = call_first(
        editor,
        (MATH + "LessEqual_DoubleDouble", MATH + "LessEqual_FloatFloat"),
    )
    desk.connect(desk.result_pin(left), desk.pin_named(done, "A"))
    desk.set_value(done, "B", "0.0")
    desk.connect(desk.result_pin(done), due.find_condition_pin())
    appear = desk.call(editor, CLASS + ":SilShow")
    desk.connect(due.find_then_pin(), appear.find_execute_pin())
    desk.connect(appear.find_then_pin(), desk.call(editor, CLASS + ":SilSync").find_execute_pin())
    log("SilTick")


def aim_target_id(editor):
    aim = editor.add_get_member_variable_node("AimActor")
    comp = desk.call(editor, ACTOR + "GetComponentByClass")
    desk.connect(desk.result_pin(aim), desk.pin_named(comp, "self"))
    desk.set_value(comp, "ComponentClass", TARGET)
    ident = desk.call(editor, TARGET + ":GetTargetId")
    desk.connect(desk.result_pin(comp), desk.pin_named(ident, "self"))
    return comp, ident


def dismiss_flag(editor, ident):
    same = desk.call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
    desk.connect(desk.result_pin(ident), desk.pin_named(same, "A"))
    desk.set_value(same, "B", "silhouette")
    span = both(
        editor,
        compare_int(editor, desk.get_var(editor, "StageIndex"), "GreaterEqual_IntInt", 5),
        compare_int(editor, desk.get_var(editor, "StageIndex"), "LessEqual_IntInt", 8),
    )
    return both(editor, both(editor, desk.result_pin(same), desk.get_var(editor, "bSilVisible")), span)


def splice_capture(bp):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "TryCapture")
    drop_loose_calls(editor, "SilDismiss")
    if desk.graph_mentions(editor, "SilDismiss"):
        log("capture already")
        return
    photo = None
    for node in desk.all_nodes(editor):
        if str(node.get_node_title()) == "Set LastPhoto":
            photo = node
            break
    if photo is None:
        raise RuntimeError("Set LastPhoto missing")
    _comp, ident = aim_target_id(editor)
    choice = editor.add_branch_node()
    desk.connect(dismiss_flag(editor, ident), choice.find_condition_pin())
    previous = desk.unlink_exec(photo.find_execute_pin())
    desk.connect(previous, ident.find_execute_pin())
    desk.connect(ident.find_then_pin(), choice.find_execute_pin())
    desk.connect(choice.find_else_pin(), photo.find_execute_pin())
    gone = desk.call(editor, CLASS + ":SilDismiss")
    desk.connect(choice.find_then_pin(), gone.find_execute_pin())
    log("capture branch")


def compile_bp(bp):
    LIB.compile_blueprint(bp)
    log("compile step")


def main():
    try:
        build_widget()
        bp = unreal.EditorAssetLibrary.load_asset(CHAR)
        add_members(bp)
        build_apply(bp)
        compile_bp(bp)
        build_hide_show(bp)
        build_sync(bp)
        compile_bp(bp)
        build_roll(bp)
        build_clear(bp)
        compile_bp(bp)
        build_note(bp)
        build_dismiss(bp)
        build_tick(bp)
        compile_bp(bp)
        splice_call_after(bp, "CommitCode", "Set StageIndex", "SilNote")
        splice_call_after(bp, "TickNight", "Set ElapsedSeconds", "SilTick")
        splice_call_entry(bp, "StartNight", "SilClear")
        splice_call_entry(bp, "ResetNight", "SilClear")
        splice_call_entry(bp, "EnterShell", "SilClear")
        splice_call_after(bp, "EnterDesk", "Set bDesk", "SilSync")
        splice_call_after(bp, "ExitDesk", "Set bDesk", "SilSync")
        splice_call_after(bp, "ShowReport", "Set GamePhase", "SilSync")
        for name in ("TypeDigit", "EraseDigit", "CommitCode", "OpenPause"):
            gate_function(bp, name)
        splice_capture(bp)
        LIB.compile_blueprint(bp)
        unreal.EditorAssetLibrary.save_asset(CHAR)
        log("compiled")
    except Exception:
        log(traceback.format_exc())
    flush()


main()
