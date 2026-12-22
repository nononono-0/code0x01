# Name prompt for photo targets: shown in Walk, close to the item, hidden in the viewfinder.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\item_hint.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CLASS = CHAR + ".BP_FirstPersonCharacter_C"
TARGET = "/Game/FirstPerson/Blueprints/BP_PhotoTarget.BP_PhotoTarget_C"
SOURCE_WIDGET = "/Game/UI/WBP_DeskHint"
WIDGET = "/Game/UI/WBP_ItemHint"
WIDGET_CLASS = WIDGET + ".WBP_ItemHint_C"
LIB = unreal.BlueprintEditorLibrary
MATH = "/Script/Engine.KismetMathLibrary."
RANGE = "200.0, 200.0, 200.0"

# The silhouette is deliberately absent: no entry, no prompt.
NAMES = {
    "vhs": "видеокассета",
    "radio": "радио",
    "frame": "рамка",
    "kettle": "чайник",
    "clock": "часы",
    "calendar": "календарь",
    "cds": "диски",
    "cactus": "кактус",
    "panel": "щиток",
    "tape": "аудиокассета",
    "phone": "телефон",
    "mug": "кружка",
    "mirror": "зеркало",
    "alarm": "будильник",
    "poster": "плакат",
    "books": "книги",
    "ficus": "фикус",
    "meter": "счётчик",
}


def log(message):
    print(str(message))
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(str(message) + "\n")


def try_pin(node, name, want_input=True):
    pins = node.list_input_pins() if want_input else node.list_output_pins()
    for pin in pins:
        text = str(pin.get_pin_name())
        if (text == name or text == 'Name("{0}")'.format(name)) and pin.is_valid():
            return pin
    return None


def pin_in(node, name):
    found = try_pin(node, name, True)
    if found is None:
        names = [str(p.get_pin_name()) for p in node.list_input_pins()]
        raise RuntimeError("no input {0} on {1} {2}".format(name, node.get_node_title(), names))
    return found


def pin_out(node, name):
    found = try_pin(node, name, False)
    if found is None:
        names = [str(p.get_pin_name()) for p in node.list_output_pins()]
        raise RuntimeError("no output {0} on {1} {2}".format(name, node.get_node_title(), names))
    return found


def result(node):
    found = node.find_result_pin()
    if found.is_valid():
        return found
    return pin_out(node, "ReturnValue")


def connect(source, target):
    if not source.try_create_connection(target):
        raise RuntimeError("connect failed {0} -> {1}".format(source.get_pin_name(), target.get_pin_name()))


def set_value(node, name, value):
    if not pin_in(node, name).set_pin_value(str(value)):
        raise RuntimeError("value {0}={1} rejected".format(name, value))


def call(editor, path):
    node = editor.add_call_function_node(path)
    if node is None:
        raise RuntimeError("missing function " + path)
    return node


def getter(editor, name):
    return editor.add_get_member_variable_node(name)


def chain(source_pin, node):
    connect(source_pin, node.find_execute_pin())
    return node.find_then_pin()


def widgets_of(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[str(obj.get_name())] = obj
    return asset, found


def build_widget():
    if not unreal.EditorAssetLibrary.does_asset_exist(WIDGET):
        if unreal.EditorAssetLibrary.duplicate_asset(SOURCE_WIDGET, WIDGET) is None:
            raise RuntimeError("duplicate failed")
    asset, found = widgets_of(WIDGET)
    line = found["HintLine"]
    host = line.get_parent()
    if not isinstance(host, unreal.WidgetSwitcher):
        # A TextBlock is not a Blueprint variable, a WidgetSwitcher is, and it draws nothing.
        tree = line.get_outer()
        root = host.get_parent() if isinstance(host, unreal.Border) else host
        outer = host if isinstance(host, unreal.Border) else line
        old = outer.get_editor_property("slot")
        kept = {key: old.get_editor_property(key)
                for key in ("padding", "size", "horizontal_alignment", "vertical_alignment")}
        line.remove_from_parent()
        if outer is not line:
            outer.remove_from_parent()
        box = unreal.new_object(unreal.WidgetSwitcher, tree, "NameSlot")
        slot = root.add_child(box)
        for key, value in kept.items():
            slot.set_editor_property(key, value)
        box.add_child(line)
    LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    source = widgets_of(SOURCE_WIDGET)[1]["HintLine"]
    for label, block in (("desk", source), ("item", line)):
        font = block.get_editor_property("font")
        log("{0} font size {1} face {2}".format(
            label, font.get_editor_property("size"), font.get_editor_property("font_object").get_name()))


def set_names(character):
    cdo = unreal.get_default_object(unreal.load_class(None, CLASS))
    cdo.set_editor_property("ItemNames", NAMES)
    log("names stored " + str(len(cdo.get_editor_property("ItemNames"))))


def fresh_graph(character, name):
    if name in [str(n) for n in LIB.list_graph_names(character)]:
        LIB.remove_function_graph(character, name)
    return unreal.BlueprintGraphEditor.create_and_edit_function_graph(character, name)


def build_tick(character):
    editor = fresh_graph(character, "ItemHintTick")

    hide = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result(getter(editor, "ItemHintWidget")), pin_in(hide, "self"))
    set_value(hide, "InVisibility", "Collapsed")
    off = hide.find_execute_pin()

    night = call(editor, MATH + "EqualEqual_IntInt")
    connect(result(getter(editor, "GamePhase")), pin_in(night, "A"))
    set_value(night, "B", "1")
    in_night = editor.add_branch_node()
    connect(editor.find_graph_entry_pin(), in_night.find_execute_pin())
    connect(result(night), in_night.find_condition_pin())
    connect(in_night.find_else_pin(), off)

    lens = editor.add_branch_node()
    connect(in_night.find_then_pin(), lens.find_execute_pin())
    connect(result(getter(editor, "bViewfinder")), lens.find_condition_pin())
    connect(lens.find_then_pin(), off)

    desk = editor.add_branch_node()
    connect(lens.find_else_pin(), desk.find_execute_pin())
    connect(result(getter(editor, "bDesk")), desk.find_condition_pin())
    connect(desk.find_then_pin(), off)

    camera = getter(editor, "FirstPersonCamera")
    start = call(editor, "/Script/Engine.SceneComponent.K2_GetComponentLocation")
    forward = call(editor, "/Script/Engine.SceneComponent.GetForwardVector")
    connect(result(camera), pin_in(start, "self"))
    connect(result(camera), pin_in(forward, "self"))
    reach = call(editor, MATH + "Multiply_VectorVector")
    connect(result(forward), pin_in(reach, "A"))
    set_value(reach, "B", RANGE)
    end = call(editor, MATH + "Add_VectorVector")
    connect(result(start), pin_in(end, "A"))
    connect(result(reach), pin_in(end, "B"))

    trace = call(editor, "/Script/Engine.KismetSystemLibrary.LineTraceSingle")
    connect(result(start), pin_in(trace, "Start"))
    connect(result(end), pin_in(trace, "End"))
    set_value(trace, "TraceChannel", "TraceTypeQuery1")
    set_value(trace, "DrawDebugType", "None")
    set_value(trace, "bIgnoreSelf", "true")
    connect(desk.find_else_pin(), trace.find_execute_pin())
    hit = editor.add_branch_node()
    connect(trace.find_then_pin(), hit.find_execute_pin())
    connect(pin_out(trace, "ReturnValue"), hit.find_condition_pin())
    connect(hit.find_else_pin(), off)

    broken = call(editor, "/Script/Engine.GameplayStatics.BreakHitResult")
    connect(pin_out(trace, "OutHit"), pin_in(broken, "Hit"))
    part = call(editor, "/Script/Engine.Actor.GetComponentByClass")
    connect(pin_out(broken, "HitActor"), pin_in(part, "self"))
    set_value(part, "ComponentClass", TARGET)
    valid = call(editor, "/Script/Engine.KismetSystemLibrary.IsValid")
    connect(result(part), pin_in(valid, "Object"))
    target = editor.add_branch_node()
    connect(hit.find_then_pin(), target.find_execute_pin())
    connect(result(valid), target.find_condition_pin())
    connect(target.find_else_pin(), off)

    ident = call(editor, TARGET + ":GetTargetId")
    connect(result(part), pin_in(ident, "self"))
    after_ident = chain(target.find_then_pin(), ident)

    lookup = call(editor, "/Script/Engine.BlueprintMapLibrary.Map_Find")
    connect(result(getter(editor, "ItemNames")), pin_in(lookup, "TargetMap"))
    connect(pin_out(ident, "Id"), pin_in(lookup, "Key"))
    known = editor.add_branch_node()
    connect(after_ident, known.find_execute_pin())
    connect(pin_out(lookup, "ReturnValue"), known.find_condition_pin())
    connect(known.find_else_pin(), off)

    words = call(editor, "/Script/Engine.KismetTextLibrary.Conv_StringToText")
    connect(pin_out(lookup, "Value"), pin_in(words, "InString"))
    box = editor.add_get_member_variable_node("NameSlot", WIDGET_CLASS)
    connect(result(getter(editor, "ItemHintWidget")), pin_in(box, "self"))
    inner = call(editor, "/Script/UMG.WidgetSwitcher.GetActiveWidget")
    connect(pin_out(box, "NameSlot"), pin_in(inner, "self"))
    cast = cast_to_text(editor)
    connect(result(inner), pin_in(cast, "Object"))
    text_pins = [p for p in cast.list_output_pins() if str(p.get_pin_name()).startswith("As")]
    if len(text_pins) != 1:
        raise RuntimeError("cast output " + str([str(p.get_pin_name()) for p in cast.list_output_pins()]))
    write = call(editor, "/Script/UMG.TextBlock.SetText")
    connect(text_pins[0], pin_in(write, "self"))
    connect(result(words), pin_in(write, "InText"))
    show = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result(getter(editor, "ItemHintWidget")), pin_in(show, "self"))
    set_value(show, "InVisibility", "HitTestInvisible")
    connect(chain(chain(known.find_then_pin(), cast), write), show.find_execute_pin())


def cast_to_text(editor):
    for name in editor.list_available_nodes([]):
        if str(name).endswith("|CastToTextBlock"):
            return editor.create_node_from_name(str(name), unreal.Vector2D(0.0, 0.0), [])
    raise RuntimeError("no TextBlock cast node")


def create_widget_node(editor):
    for name in editor.list_available_nodes([]):
        text = str(name)
        if text.split("|")[-1].lower().replace(" ", "") in ("createwidget", "создатьвиджет"):
            return editor.create_node_from_name(text, unreal.Vector2D(0.0, 0.0), [])
    raise RuntimeError("no create widget node")


def build_setup(character):
    editor = fresh_graph(character, "SetupItemHint")
    owner = call(editor, "/Script/Engine.GameplayStatics.GetPlayerController")
    set_value(owner, "PlayerIndex", "0")
    made = create_widget_node(editor)
    class_pin = try_pin(made, "Class") or pin_in(made, "WidgetType")
    if not class_pin.set_pin_value(WIDGET_CLASS):
        raise RuntimeError("widget class rejected")
    connect(result(owner), pin_in(made, "OwningPlayer"))
    flow = chain(editor.find_graph_entry_pin(), made)
    stored = editor.add_set_member_variable_node("ItemHintWidget")
    connect(result(made), pin_in(stored, "ItemHintWidget"))
    flow = chain(flow, stored)
    added = call(editor, "/Script/UMG.UserWidget.AddToViewport")
    connect(result(getter(editor, "ItemHintWidget")), pin_in(added, "self"))
    flow = chain(flow, added)
    hidden = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result(getter(editor, "ItemHintWidget")), pin_in(hidden, "self"))
    set_value(hidden, "InVisibility", "Collapsed")
    flow = chain(flow, hidden)
    timer = call(editor, "/Script/Engine.KismetSystemLibrary.K2_SetTimer")
    set_value(timer, "FunctionName", "ItemHintTick")
    set_value(timer, "Time", "0.05")
    set_value(timer, "bLooping", "true")
    chain(flow, timer)


def hook_setup(character):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "SetupDeskUi")
    nodes = list(editor.list_all_nodes())
    titles = [str(n.get_node_title()).replace(" ", "") for n in nodes]
    if any("SetupItemHint" in t for t in titles):
        log("hook already present")
        return
    last = [n for n, t in zip(nodes, titles) if "HudMake" in t]
    if len(last) != 1:
        raise RuntimeError("HudMake node count " + str(len(last)))
    node = call(editor, CLASS + ":SetupItemHint")
    connect(last[0].find_then_pin(), node.find_execute_pin())
    log("hooked after HudMake")


def main():
    open(LOG_PATH, "w", encoding="utf-8").close()
    build_widget()
    character = unreal.EditorAssetLibrary.load_asset(CHAR)
    have = [str(n) for n in LIB.list_member_variable_names(character)]
    if "ItemHintWidget" not in have:
        widget_class = unreal.load_class(None, WIDGET_CLASS)
        if not LIB.add_member_variable(character, "ItemHintWidget", LIB.get_object_reference_type(widget_class)):
            raise RuntimeError("ItemHintWidget not added")
    if "ItemNames" not in have:
        raise RuntimeError("add the ItemNames string map first")
    LIB.compile_blueprint(character)
    build_tick(character)
    build_setup(character)
    LIB.compile_blueprint(character)
    hook_setup(character)
    if LIB.compile_blueprint(character) is False:
        raise RuntimeError("character compile failed")
    set_names(character)
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("done")


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
