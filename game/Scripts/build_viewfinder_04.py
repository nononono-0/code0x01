# One-shot editor script for slice 04. Gameplay stays Blueprint; this only builds it.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\viewfinder04.log"
MAP_PATH = "/Game/Maps/Apartment"
CHARACTER_PATH = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
TARGET_PATH = "/Game/FirstPerson/Blueprints/BP_PhotoTarget"
FRAME_PATH = "/Game/UI/WBP_Viewfinder"
CAPTION_PATH = "/Game/UI/WBP_PhotoCaption"
RT_PATH = "/Game/UI/RT_Viewfinder"
IMC_PATH = "/Game/Input/IMC_Default"
ACTION_DIR = "/Game/Input/Actions"
CHAR_CLASS = CHARACTER_PATH + ".BP_FirstPersonCharacter_C"
CAPTURE_VAR = "PhotoCapture"
TARGET_CLASS = TARGET_PATH + ".BP_PhotoTarget_C"
LIB = unreal.BlueprintEditorLibrary
VIEWFINDER_FUNCS = (
    "ClearViewfinder",
    "HidePhotoCaption",
    "ToggleViewfinder",
    "ApplyZoom",
    "ConsiderTarget",
    "TryCapture",
    "SetupViewfinder",
)
FUNC_NAMES = {}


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
    for pin in node.list_all_pins():
        titles.append("{0}:{1}".format(pin.get_pin_name(), pin.get_pin_direction()))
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


def self_fn(name):
    return CHAR_CLASS + ":" + FUNC_NAMES.get(name, name)


def spawn_any(editor, needles):
    last = None
    for needle in needles:
        try:
            return spawn_node(editor, needle)
        except RuntimeError as error:
            last = error
    raise last


def spawn_node(editor, needle):
    names = [str(name) for name in editor.list_available_nodes([])]
    exact = [name for name in names if name == needle]
    matches = exact or [name for name in names if needle in name]
    if not matches:
        loose = needle.lower().replace(" ", "")
        matches = [name for name in names if loose in str(name).lower().replace(" ", "")]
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
    return [str(name) for name in LIB.list_graph_names(blueprint)]


def member_names(blueprint):
    return [str(name) for name in LIB.list_member_variable_names(blueprint)]


def ensure_member(blueprint, name, type_object, refresh=False):
    if name in member_names(blueprint) and refresh:
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(blueprint, "EventGraph")
        if editor is None or not editor.remove_member_variable(name):
            raise RuntimeError("could not reset member " + name)
        log("reset member " + name)
    if name in member_names(blueprint):
        return
    if not LIB.add_member_variable(blueprint, name, type_object):
        raise RuntimeError("failed to add member " + name)
    log("added member " + name)


def basic(name):
    kind = LIB.get_basic_type_by_name(name)
    if kind is None:
        raise RuntimeError("no basic type " + name)
    return kind


def object_type(class_object):
    return LIB.get_object_reference_type(class_object)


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


def set_linked(editor, name, source):
    node = editor.add_set_member_variable_node(name)
    connect(source, pin_named(node, name))
    return node


def mesh_visibility(editor, visible):
    getter = editor.add_get_member_variable_node("FirstPersonMesh")
    node = call(editor, "/Script/Engine.SceneComponent.SetVisibility")
    connect(result_pin(getter), pin_named(node, "self"))
    set_value(node, "bNewVisibility", "true" if visible else "false")
    set_value(node, "bPropagateToChildren", "true")
    return node


def widget_visibility(editor, var_name, shown):
    getter = editor.add_get_member_variable_node(var_name)
    node = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result_pin(getter), pin_named(node, "self"))
    set_value(node, "InVisibility", "HitTestInvisible" if shown else "Collapsed")
    return node


def camera_fov_get(editor):
    camera = editor.add_get_member_variable_node("FirstPersonCamera")
    node = editor.add_get_member_variable_node("FieldOfView", "/Script/Engine.CameraComponent")
    if node is None:
        raise RuntimeError("FieldOfView get missing")
    connect(result_pin(camera), first_pin(node, ("self", "Target"), True))
    return node


def camera_fov_set(editor, source):
    camera = editor.add_get_member_variable_node("FirstPersonCamera")
    try:
        node = target_call(editor, "/Script/Engine.CameraComponent.SetFieldOfView", camera)
        fov_pin = first_pin(node, ("InFieldOfView", "FieldOfView", "FOV"), True)
        connect(source, fov_pin)
        return node
    except RuntimeError as error:
        log("SetFieldOfView call skipped: " + str(error))
    node = editor.add_set_member_variable_node("FieldOfView", "/Script/Engine.CameraComponent")
    if node is None:
        raise RuntimeError("FieldOfView set missing")
    connect(result_pin(camera), first_pin(node, ("self", "Target"), True))
    connect(source, pin_named(node, "FieldOfView"))
    return node


def capture_node(editor):
    node = editor.add_get_member_variable_node(CAPTURE_VAR)
    if node is not None:
        return node
    log("capture variable get failed for " + CAPTURE_VAR)
    node = call(editor, "/Script/Engine.Actor.GetComponentByClass")
    set_value(node, "ComponentClass", "/Script/Engine.SceneCaptureComponent2D")
    return node


def all_nodes(editor):
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        nodes = []
        editor.list_all_nodes(nodes)
        return list(nodes)


def fresh_function(character, name):
    actual = FUNC_NAMES.get(name, name)
    if actual not in graph_names(character):
        editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(character, name)
        FUNC_NAMES[name] = str(editor.get_graph().get_name())
        log("created function " + FUNC_NAMES[name])
        return editor
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, actual)
    entry = editor.find_graph_entry_pin().get_owning_node().get_name()
    editor.remove_nodes([node for node in all_nodes(editor) if node.get_name() != entry])
    FUNC_NAMES[name] = actual
    log("cleared function " + actual)
    return editor


def input_param(editor, name, kind):
    entry_node = editor.find_graph_entry_pin().get_owning_node()
    found = try_pin(entry_node, name, False)
    if found is None:
        editor.add_graph_input_parameter(name, kind)
        entry_node = editor.find_graph_entry_pin().get_owning_node()
        found = try_pin(entry_node, name, False)
    if found is None:
        pins = [str(pin.get_pin_name()) for pin in entry_node.list_all_pins()]
        raise RuntimeError("input {0} missing, entry has {1}".format(name, pins))
    return found


def drop_stale_graphs(character):
    names = graph_names(character)
    for base in VIEWFINDER_FUNCS:
        copies = []
        for graph in names:
            stem, _, tail = graph.rpartition("_")
            if stem == base and tail.isdigit():
                copies.append((int(tail), graph))
        copies.sort()
        if base not in names and copies:
            FUNC_NAMES[base] = copies.pop()[1]
            log("keeping {0} as {1}".format(FUNC_NAMES[base], base))
        for _, graph in copies:
            LIB.remove_function_graph(character, graph)
            log("removed stale graph " + graph)


def compare(editor, path_options, left, right_literal):
    node = call_any(editor, path_options)
    left_pin = first_pin(node, ("A", "Left"), True)
    connect(left, left_pin)
    if right_literal is not None:
        set_value(node, first_pin(node, ("B", "Right"), True).get_pin_name(), right_literal)
    return node


def gate(editor, exec_pin, condition):
    branch = editor.add_branch_node()
    connect(exec_pin, branch.find_execute_pin())
    connect(condition, branch.find_condition_pin())
    return branch


def math_call(editor, path, pins):
    node = call(editor, path)
    for name, value in pins.items():
        if hasattr(value, "get_pin_name"):
            connect(value, pin_named(node, name))
        else:
            set_value(node, name, value)
    return node


def mapping_list(context):
    data = context.get_editor_property("default_key_mappings")
    return data, list(data.get_editor_property("mappings"))


def ensure_action(name, value_type):
    path = ACTION_DIR + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        action = unreal.EditorAssetLibrary.load_asset(path)
    else:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        factory = unreal.DataAssetFactory()
        factory.set_editor_property("data_asset_class", unreal.InputAction)
        action = tools.create_asset(name, ACTION_DIR, unreal.InputAction, factory)
        log("created " + path)
    action.set_editor_property("value_type", value_type)
    unreal.EditorAssetLibrary.save_loaded_asset(action)
    return action


def ensure_key(context, action, key_name, pressed):
    data, mappings = mapping_list(context)
    found = None
    for mapping in mappings:
        existing = mapping.get_editor_property("action")
        key = mapping.get_editor_property("key")
        if existing == action and str(key.get_editor_property("key_name")) == key_name:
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
    else:
        log("key already mapped " + key_name)
    if pressed:
        trigger = unreal.new_object(unreal.InputTriggerPressed, context)
        found.set_editor_property("triggers", [trigger])
    else:
        found.set_editor_property("triggers", [])
    data.set_editor_property("mappings", mappings)
    context.set_editor_property("default_key_mappings", data)


def objects_of(kind):
    return list(unreal.ObjectIterator(kind))


def widget_tree_at(widget, path):
    lookup = "{0}.{1}:WidgetTree".format(path, widget.get_name())
    found = unreal.find_object(None, lookup)
    if found is None:
        found = unreal.load_object(None, lookup)
    log("tree lookup {0} -> {1}".format(lookup, found))
    if found is None:
        raise RuntimeError("widget tree object not found " + path)
    return found


def widget_named(tree, name):
    for obj in objects_of(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() == name:
            return obj
    return None


def create_widget_asset(name):
    unreal.EditorAssetLibrary.make_directory("/Game/UI")
    factory = unreal.WidgetBlueprintFactory()
    box_class = unreal.load_class(None, "/Script/UMG.VerticalBox")
    for prop in ("root_widget_class", "RootWidgetClass"):
        try:
            factory.set_editor_property(prop, box_class)
            break
        except Exception as error:
            log("factory root {0} skipped: {1}".format(prop, error))
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    return tools.create_asset(name, "/Game/UI", unreal.WidgetBlueprint, factory)


def tree_root(tree):
    for kind_name in ("VerticalBox", "CanvasPanel", "Overlay"):
        kind = getattr(unreal, kind_name, None)
        if kind is None:
            continue
        for obj in objects_of(kind):
            if obj.get_outer() == tree and obj.get_parent() is None:
                log("widget root " + obj.get_name())
                return obj
    raise RuntimeError("widget tree has no root")


def slot_call(slot, method, *args):
    fn = getattr(slot, method, None)
    if fn is None:
        log("slot has no " + method)
        return
    try:
        fn(*args)
    except Exception as error:
        log("{0} failed: {1}".format(method, error))


def child_size(fill):
    size = unreal.SlateChildSize()
    rule = unreal.SlateSizeRule.FILL if fill else unreal.SlateSizeRule.AUTOMATIC
    size.set_editor_property("size_rule", rule)
    size.set_editor_property("value", 1.0)
    return size


def make_border(tree, name, color, width, height):
    border = widget_named(tree, name)
    if border is None:
        border = unreal.new_object(unreal.Border, tree, name)
    brush = unreal.SlateBrush()
    size = None
    for maker in ("Vector2f", "DeprecateSlateVector2D", "Vector2D"):
        kind = getattr(unreal, maker, None)
        if kind is not None:
            try:
                size = kind(float(width), float(height))
                break
            except Exception:
                size = None
    if size is not None:
        try:
            brush.set_editor_property("image_size", size)
        except Exception as error:
            log("image size skipped: " + str(error))
    try:
        brush.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
    except Exception as error:
        log("brush draw skipped: " + str(error))
    border.set_editor_property("background", brush)
    border.set_editor_property("padding", unreal.Margin(0.0, 0.0, float(width), float(height)))
    border.set_editor_property("brush_color", color)
    border.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    return border


def add_box_child(box, widget, fill):
    slot = box.add_child(widget)
    slot_call(slot, "set_size", child_size(fill))
    slot_call(slot, "set_horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    slot_call(
        slot,
        "set_vertical_alignment",
        unreal.VerticalAlignment.V_ALIGN_FILL if fill else unreal.VerticalAlignment.V_ALIGN_CENTER,
    )
    return slot


def frame_complete(tree):
    rows = widget_named(tree, "FrameRows")
    cross = widget_named(tree, "CrossH")
    if rows is None or cross is None:
        return False
    return rows.get_parent() is not None and cross.get_parent() is not None


def ensure_frame_widget():
    if unreal.EditorAssetLibrary.does_asset_exist(FRAME_PATH):
        widget = unreal.EditorAssetLibrary.load_asset(FRAME_PATH)
    else:
        widget = create_widget_asset("WBP_Viewfinder")
    if widget is None:
        raise RuntimeError("frame widget missing")
    tree = widget_tree_at(widget, FRAME_PATH)
    if frame_complete(tree):
        log("frame widget already built")
        return widget
    root = tree_root(tree)
    if hasattr(root, "clear_children"):
        root.clear_children()
    root.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    black = unreal.LinearColor(0.0, 0.0, 0.0, 1.0)
    white = unreal.LinearColor(1.0, 1.0, 1.0, 1.0)
    add_box_child(root, make_border(tree, "TopBar", black, 8.0, 36.0), False)
    middle = widget_named(tree, "FrameRows")
    if middle is None:
        middle = unreal.new_object(unreal.HorizontalBox, tree, "FrameRows")
    middle.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    add_box_child(root, middle, True)
    add_box_child(middle, make_border(tree, "LeftBar", black, 36.0, 8.0), False)
    center = widget_named(tree, "CrossLayer")
    if center is None:
        center = unreal.new_object(unreal.Overlay, tree, "CrossLayer")
    center.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    add_box_child(middle, center, True)
    add_box_child(middle, make_border(tree, "RightBar", black, 36.0, 8.0), False)
    add_box_child(root, make_border(tree, "BottomBar", black, 8.0, 36.0), False)
    for name, width, height in (("CrossH", 28.0, 2.0), ("CrossV", 2.0, 28.0)):
        slot = center.add_child(make_border(tree, name, white, width, height))
        slot_call(slot, "set_horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        slot_call(slot, "set_vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    compiled = LIB.compile_blueprint(widget)
    log("frame widget compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    return widget


def set_block_text(block, words):
    for value in (getattr(unreal, "Text", None), words):
        if value is None:
            continue
        try:
            block.set_editor_property("text", value(words) if value is not words else words)
            return
        except Exception as error:
            log("caption text skipped: " + str(error))
    raise RuntimeError("caption text was not set")


def ensure_caption_widget():
    if unreal.EditorAssetLibrary.does_asset_exist(CAPTION_PATH):
        widget = unreal.EditorAssetLibrary.load_asset(CAPTION_PATH)
    else:
        widget = create_widget_asset("WBP_PhotoCaption")
    if widget is None:
        raise RuntimeError("caption widget missing")
    tree = widget_tree_at(widget, CAPTION_PATH)
    root = tree_root(tree)
    root.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    block = widget_named(tree, "CaptionLine")
    if block is not None and block.get_parent() is not None:
        set_block_text(block, "КАДР СНЯТ")
        log("caption widget already built")
        return widget
    if block is None:
        block = unreal.new_object(unreal.TextBlock, tree, "CaptionLine")
    set_block_text(block, "КАДР СНЯТ")
    block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    font = block.get_editor_property("font")
    font.set_editor_property("size", 28)
    block.set_editor_property("font", font)
    color = block.get_editor_property("color_and_opacity")
    color.set_editor_property("specified_color", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    block.set_editor_property("color_and_opacity", color)
    slot = root.add_child(block)
    slot_call(slot, "set_padding", unreal.Margin(28.0, 48.0, 0.0, 0.0))
    slot_call(slot, "set_horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_LEFT)
    slot_call(slot, "set_vertical_alignment", unreal.VerticalAlignment.V_ALIGN_TOP)
    slot_call(slot, "set_size", child_size(False))
    compiled = LIB.compile_blueprint(widget)
    log("caption widget compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    return widget


def ensure_render_target():
    if unreal.EditorAssetLibrary.does_asset_exist(RT_PATH):
        target = unreal.EditorAssetLibrary.load_asset(RT_PATH)
    else:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        factory = unreal.TextureRenderTargetFactoryNew()
        target = tools.create_asset("RT_Viewfinder", "/Game/UI", unreal.TextureRenderTarget2D, factory)
        log("created render target")
    target.set_editor_property("size_x", 512)
    target.set_editor_property("size_y", 512)
    target.set_editor_property("render_target_format", unreal.TextureRenderTargetFormat.RTF_RGBA8)
    resized = getattr(target, "resize_target", None)
    if resized is not None:
        resized(512, 512)
    unreal.EditorAssetLibrary.save_loaded_asset(target)
    return target


def handle_object(subsystem, handle):
    data = subsystem.k2_find_subobject_data_from_handle(handle)
    return unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)


def ensure_capture_component(character):
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    try:
        handles = list(subsystem.k2_gather_subobject_data_for_blueprint(character))
    except TypeError:
        handles = []
        subsystem.k2_gather_subobject_data_for_blueprint(character, handles)
    camera_handle = None
    for handle in handles:
        obj = handle_object(subsystem, handle)
        if obj is None:
            continue
        label = obj.get_name()
        log("subobject " + label)
        if obj.get_class().get_name() == "SceneCaptureComponent2D":
            log("capture component already present: " + obj.get_name())
            return obj
        if "Camera" in label and camera_handle is None:
            camera_handle = handle
    if camera_handle is None:
        raise RuntimeError("camera subobject not found")
    params = unreal.AddNewSubobjectParams()
    params.set_editor_property("parent_handle", camera_handle)
    params.set_editor_property("new_class", unreal.SceneCaptureComponent2D.static_class())
    params.set_editor_property("blueprint_context", character)
    added = subsystem.add_new_subobject(params)
    log("added capture " + str(added))
    created = handle_object(subsystem, added)
    if created is None:
        raise RuntimeError("capture component was not created")
    return created


def remember_capture_name(template):
    global CAPTURE_VAR
    CAPTURE_VAR = template.get_name().replace("_GEN_VARIABLE", "")
    log("capture variable " + CAPTURE_VAR)


def set_prop(obj, names, value):
    errors = []
    for name in names:
        try:
            obj.set_editor_property(name, value)
            log("set " + name)
            return
        except Exception as error:
            errors.append(name + ": " + str(error))
    log("property miss " + " | ".join(errors))
    raise RuntimeError("could not set " + names[0])


def configure_capture(template, target):
    interesting = [
        name
        for name in dir(template)
        if "capture" in name.lower() or "texture" in name.lower() or "tick" in name.lower()
    ]
    log("capture attrs " + ", ".join(interesting))
    set_prop(template, ("b_capture_every_frame", "bCaptureEveryFrame", "capture_every_frame"), False)
    set_prop(template, ("b_capture_on_movement", "bCaptureOnMovement", "capture_on_movement"), False)
    set_prop(
        template,
        ("capture_source", "CaptureSource"),
        unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR,
    )
    set_prop(template, ("texture_target", "TextureTarget"), target)
    set_prop(template, ("post_process_blend_weight", "PostProcessBlendWeight"), 0.0)
    tick = None
    for name in ("primary_component_tick", "PrimaryComponentTick"):
        try:
            tick = template.get_editor_property(name)
            break
        except Exception as error:
            log("tick read skipped: " + str(error))
    if tick is not None:
        set_ok = False
        for name in ("b_start_with_tick_enabled", "bStartWithTickEnabled", "start_with_tick_enabled"):
            try:
                tick.set_editor_property(name, False)
                set_ok = True
                log("tick flag " + name)
                break
            except Exception as error:
                log("tick flag skipped: " + str(error))
        if set_ok:
            set_prop(template, ("primary_component_tick", "PrimaryComponentTick"), tick)
    setter = getattr(template, "set_component_tick_enabled", None)
    if setter is not None:
        setter(False)
        log("component tick disabled")
    log("capture configured")


def configure_radio(target_class):
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    radio = None
    for actor in actors:
        if actor.get_actor_label() == "Radio":
            radio = actor
            break
    if radio is None:
        raise RuntimeError("Radio actor missing")
    mesh = radio.get_component_by_class(unreal.StaticMeshComponent)
    mesh.set_collision_profile_name("BlockAll")
    mesh.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    mesh.set_simulate_physics(False)
    component = radio.get_component_by_class(target_class)
    if component is None:
        component = radio.add_component_by_class(target_class, False, unreal.Transform(), False)
        log("added PhotoTarget to Radio")
    else:
        log("Radio already has PhotoTarget")
    component.set_editor_property("TargetId", "radio")
    origin = radio.get_actor_location()
    log("radio stays at {0:.1f} {1:.1f} {2:.1f}".format(origin.x, origin.y, origin.z))


def build_clear(character):
    editor = fresh_function(character, "ClearViewfinder")
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(set_flag(editor, "bViewfinder", False))
    walk = editor.add_get_member_variable_node("WalkFov")
    wide = compare(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.Greater_DoubleDouble",
            "/Script/Engine.KismetMathLibrary.Greater_FloatFloat",
        ),
        result_pin(walk),
        "1.0",
    )
    branch = gate(editor, chain.pin, result_pin(wide))
    setter = camera_fov_set(editor, result_pin(editor.add_get_member_variable_node("WalkFov")))
    connect(branch.find_then_pin(), setter.find_execute_pin())
    hide = widget_visibility(editor, "FrameWidget", False)
    then_pin = setter.find_then_pin()
    connect(then_pin if then_pin.is_valid() else branch.find_then_pin(), hide.find_execute_pin())
    log("ClearViewfinder")


def build_hide_caption(character):
    editor = fresh_function(character, "HidePhotoCaption")
    chain = Chain(editor.find_graph_entry_pin())
    chain.to(widget_visibility(editor, "CaptionWidget", False))
    log("HidePhotoCaption")


def build_toggle(character):
    editor = fresh_function(character, "ToggleViewfinder")
    desk = editor.add_get_member_variable_node("bDesk")
    seated = gate(editor, editor.find_graph_entry_pin(), result_pin(desk))
    flag = editor.add_get_member_variable_node("bViewfinder")
    state = gate(editor, seated.find_else_pin(), result_pin(flag))
    clear = call(editor, self_fn("ClearViewfinder"))
    connect(state.find_then_pin(), clear.find_execute_pin())
    show_hands = mesh_visibility(editor, True)
    connect(clear.find_then_pin(), show_hands.find_execute_pin())
    turn_on = set_flag(editor, "bViewfinder", True)
    connect(state.find_else_pin(), turn_on.find_execute_pin())
    hide_hands = mesh_visibility(editor, False)
    connect(turn_on.find_then_pin(), hide_hands.find_execute_pin())
    show_frame = widget_visibility(editor, "FrameWidget", True)
    connect(hide_hands.find_then_pin(), show_frame.find_execute_pin())
    log("ToggleViewfinder")


def build_zoom(character):
    editor = fresh_function(character, "ApplyZoom")
    wheel = input_param(editor, "Wheel", basic("real"))
    entry = editor.find_graph_entry_pin()
    flag = editor.add_get_member_variable_node("bViewfinder")
    active = gate(editor, entry, result_pin(flag))
    sign = call_any(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.SignOfFloat",
            "/Script/Engine.KismetMathLibrary.FSign",
            "/Script/Engine.KismetMathLibrary.Sign_Float",
        ),
    )
    connect(wheel, first_pin(sign, ("A", "Value"), True))
    nonzero = compare(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.NotEqual_DoubleDouble",
            "/Script/Engine.KismetMathLibrary.NotEqual_FloatFloat",
        ),
        result_pin(sign),
        "0.0",
    )
    stepped = gate(editor, active.find_then_pin(), result_pin(nonzero))
    signed = math_call(
        editor,
        "/Script/Engine.KismetMathLibrary.Multiply_DoubleDouble",
        {"A": result_pin(sign), "B": "-15.0"},
    )
    current = camera_fov_get(editor)
    added = math_call(
        editor,
        "/Script/Engine.KismetMathLibrary.Add_DoubleDouble",
        {"A": result_pin(current), "B": result_pin(signed)},
    )
    walk = editor.add_get_member_variable_node("WalkFov")
    clamped = call(editor, "/Script/Engine.KismetMathLibrary.FClamp")
    connect(result_pin(added), first_pin(clamped, ("Value", "A"), True))
    set_value(clamped, first_pin(clamped, ("Min", "B"), True).get_pin_name(), "45.0")
    connect(result_pin(walk), first_pin(clamped, ("Max", "C"), True))
    setter = camera_fov_set(editor, result_pin(clamped))
    connect(stepped.find_then_pin(), setter.find_execute_pin())
    log("ApplyZoom")


def build_consider(character):
    editor = fresh_function(character, "ConsiderTarget")
    actor_type = object_type(unreal.Actor.static_class())
    target = input_param(editor, "Target", actor_type)
    entry = editor.find_graph_entry_pin()
    component = call(editor, "/Script/Engine.Actor.GetComponentByClass")
    connect(target, pin_named(component, "self"))
    set_value(component, "ComponentClass", TARGET_CLASS)
    valid = call(editor, "/Script/Engine.KismetSystemLibrary.IsValid")
    connect(result_pin(component), first_pin(valid, ("Object", "self"), True))
    has_it = gate(editor, entry, result_pin(valid))
    camera = editor.add_get_member_variable_node("FirstPersonCamera")
    cam_loc = target_call(editor, "/Script/Engine.SceneComponent.K2_GetComponentLocation", camera)
    forward = target_call(editor, "/Script/Engine.SceneComponent.GetForwardVector", camera)
    actor_loc = call(editor, "/Script/Engine.Actor.K2_GetActorLocation")
    connect(target, pin_named(actor_loc, "self"))
    delta = math_call(
        editor,
        "/Script/Engine.KismetMathLibrary.Subtract_VectorVector",
        {"A": result_pin(actor_loc), "B": result_pin(cam_loc)},
    )
    dot = math_call(
        editor,
        "/Script/Engine.KismetMathLibrary.Dot_VectorVector",
        {"A": result_pin(delta), "B": result_pin(forward)},
    )
    ahead = compare(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.Greater_DoubleDouble",
            "/Script/Engine.KismetMathLibrary.Greater_FloatFloat",
        ),
        result_pin(dot),
        "0.0",
    )
    in_front = gate(editor, has_it.find_then_pin(), result_pin(ahead))
    controller = player_controller(editor)
    project = target_call(editor, "/Script/Engine.PlayerController.ProjectWorldLocationToScreen", controller)
    connect(result_pin(actor_loc), first_pin(project, ("WorldLocation", "World Position"), True))
    if try_pin(project, "bPlayerViewportRelative", True) is not None:
        set_value(project, "bPlayerViewportRelative", "true")
    on_screen = gate(editor, in_front.find_then_pin(), result_pin(project))
    size = target_call(editor, "/Script/Engine.PlayerController.GetViewportSize", controller)
    size_x = first_pin(size, ("SizeX", "X"), False)
    size_y = first_pin(size, ("SizeY", "Y"), False)
    x_float = call_any(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.Conv_IntToDouble",
            "/Script/Engine.KismetMathLibrary.Conv_IntToFloat",
        ),
    )
    y_float = call_any(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.Conv_IntToDouble",
            "/Script/Engine.KismetMathLibrary.Conv_IntToFloat",
        ),
    )
    connect(size_x, first_pin(x_float, ("InInt", "A"), True))
    connect(size_y, first_pin(y_float, ("InInt", "A"), True))
    short_side = call_any(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.FMin",
            "/Script/Engine.KismetMathLibrary.Min",
            "/Script/Engine.KismetMathLibrary.MinOfFloat",
        ),
    )
    connect(result_pin(x_float), first_pin(short_side, ("A", "Value"), True))
    connect(result_pin(y_float), first_pin(short_side, ("B", "Value2"), True))
    sized = compare(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.Greater_DoubleDouble",
            "/Script/Engine.KismetMathLibrary.Greater_FloatFloat",
        ),
        result_pin(short_side),
        "0.0",
    )
    has_size = gate(editor, on_screen.find_then_pin(), result_pin(sized))
    half_x = math_call(editor, "/Script/Engine.KismetMathLibrary.Multiply_DoubleDouble", {"A": result_pin(x_float), "B": "0.5"})
    half_y = math_call(editor, "/Script/Engine.KismetMathLibrary.Multiply_DoubleDouble", {"A": result_pin(y_float), "B": "0.5"})
    center = call(editor, "/Script/Engine.KismetMathLibrary.MakeVector2D")
    connect(result_pin(half_x), pin_named(center, "X"))
    connect(result_pin(half_y), pin_named(center, "Y"))
    screen = first_pin(project, ("ScreenLocation", "ScreenPosition", "Screen Position"), False)
    distance = call(editor, "/Script/Engine.KismetMathLibrary.Distance2D")
    connect(screen, first_pin(distance, ("V1", "A"), True))
    connect(result_pin(center), first_pin(distance, ("V2", "B"), True))
    limit = math_call(
        editor,
        "/Script/Engine.KismetMathLibrary.Multiply_DoubleDouble",
        {"A": result_pin(short_side), "B": "0.12"},
    )
    near = compare(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.Less_DoubleDouble",
            "/Script/Engine.KismetMathLibrary.Less_FloatFloat",
        ),
        result_pin(distance),
        None,
    )
    connect(result_pin(limit), first_pin(near, ("B", "Right"), True))
    close = gate(editor, has_size.find_then_pin(), result_pin(near))
    aim_dist = editor.add_get_member_variable_node("AimDist")
    closer = compare(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.Less_DoubleDouble",
            "/Script/Engine.KismetMathLibrary.Less_FloatFloat",
        ),
        result_pin(distance),
        None,
    )
    connect(result_pin(aim_dist), first_pin(closer, ("B", "Right"), True))
    best = gate(editor, close.find_then_pin(), result_pin(closer))
    store_actor = set_linked(editor, "AimActor", target)
    store_dist = set_linked(editor, "AimDist", result_pin(distance))
    connect(best.find_then_pin(), store_actor.find_execute_pin())
    connect(store_actor.find_then_pin(), store_dist.find_execute_pin())
    log("ConsiderTarget")


def build_try_capture(character):
    editor = fresh_function(character, "TryCapture")
    flag = editor.add_get_member_variable_node("bViewfinder")
    active = gate(editor, editor.find_graph_entry_pin(), result_pin(flag))
    clear_actor = editor.add_set_member_variable_node("AimActor")
    clear_dist = editor.add_set_member_variable_node("AimDist")
    set_value(clear_dist, "AimDist", "999999.0")
    connect(active.find_then_pin(), clear_actor.find_execute_pin())
    connect(clear_actor.find_then_pin(), clear_dist.find_execute_pin())
    actors = call(editor, "/Script/Engine.GameplayStatics.GetAllActorsOfClass")
    bind_world(editor, actors)
    set_value(actors, "ActorClass", "/Script/Engine.StaticMeshActor")
    loop = spawn_any(editor, ("ForEachLoop", "ForEach", "Длякаждого", "Для каждого"))
    connect(result_pin(actors), first_pin(loop, ("Array",), True))
    connect(clear_dist.find_then_pin(), actors.find_execute_pin())
    connect(actors.find_then_pin(), first_pin(loop, ("Exec", "execute"), True))
    consider = call(editor, self_fn("ConsiderTarget"))
    connect(first_pin(loop, ("Array Element", "ArrayElement"), False), pin_named(consider, "Target"))
    connect(first_pin(loop, ("LoopBody", "Loop Body"), False), consider.find_execute_pin())
    aim = editor.add_get_member_variable_node("AimActor")
    valid = call(editor, "/Script/Engine.KismetSystemLibrary.IsValid")
    connect(result_pin(aim), first_pin(valid, ("Object",), True))
    has_aim = gate(editor, first_pin(loop, ("Completed",), False), result_pin(valid))
    camera = editor.add_get_member_variable_node("FirstPersonCamera")
    start = target_call(editor, "/Script/Engine.SceneComponent.K2_GetComponentLocation", camera)
    end = target_call(editor, "/Script/Engine.Actor.K2_GetActorLocation", aim)
    trace = call(editor, "/Script/Engine.KismetSystemLibrary.LineTraceSingle")
    bind_world(editor, trace)
    connect(result_pin(start), first_pin(trace, ("Start", "TraceStart"), True))
    connect(result_pin(end), first_pin(trace, ("End", "TraceEnd"), True))
    if not pin_named(trace, "TraceChannel").set_pin_value("TraceTypeQuery1"):
        set_value(trace, "TraceChannel", "Visibility")
    set_value(trace, "bTraceComplex", "false")
    set_value(trace, "DrawDebugType", "None")
    set_value(trace, "bIgnoreSelf", "true")
    connect(has_aim.find_then_pin(), trace.find_execute_pin())
    hit_branch = gate(editor, trace.find_then_pin(), first_pin(trace, ("ReturnValue", "bHit"), False))
    broken = call(editor, "/Script/Engine.GameplayStatics.BreakHitResult")
    connect(first_pin(trace, ("OutHit", "HitResult"), False), first_pin(broken, ("Hit", "InHit"), True))
    same = call(editor, "/Script/Engine.KismetMathLibrary.EqualEqual_ObjectObject")
    connect(first_pin(broken, ("HitActor", "Hit Actor"), False), pin_named(same, "A"))
    connect(result_pin(aim), pin_named(same, "B"))
    matched = gate(editor, hit_branch.find_then_pin(), result_pin(same))
    chain = Chain(matched.find_then_pin())
    transform = call_any(
        editor,
        (
            "/Script/Engine.SceneComponent.K2_GetComponentToWorld",
            "/Script/Engine.SceneComponent.GetWorldTransform",
        ),
    )
    connect(result_pin(camera), pin_named(transform, "self"))
    capture = capture_node(editor)
    place = target_call(editor, "/Script/Engine.SceneComponent.K2_SetWorldTransform", capture)
    connect(result_pin(transform), first_pin(place, ("NewTransform", "Transform"), True))
    if try_pin(place, "bTeleport", True) is not None:
        set_value(place, "bTeleport", "true")
    chain.to(place)
    fov = camera_fov_get(editor)
    cap_fov = editor.add_set_member_variable_node("FOVAngle", "/Script/Engine.SceneCaptureComponent2D")
    connect(result_pin(capture), pin_named(cap_fov, "self"))
    connect(result_pin(fov), pin_named(cap_fov, "FOVAngle"))
    chain.to(cap_fov)
    hide = target_call(editor, "/Script/Engine.SceneCaptureComponent.HideActorComponents", capture)
    connect(self_pin(editor), first_pin(hide, ("InActor", "Actor"), True))
    if try_pin(hide, "bIncludeFromChildActors", True) is not None:
        set_value(hide, "bIncludeFromChildActors", "true")
    chain.to(hide)
    chain.to(target_call(editor, "/Script/Engine.SceneCaptureComponent2D.CaptureScene", capture))
    photo = editor.add_get_member_variable_node("PhotoRT")
    chain.to(set_linked(editor, "LastPhoto", result_pin(photo)))
    piece = call(editor, "/Script/Engine.Actor.GetComponentByClass")
    connect(result_pin(aim), pin_named(piece, "self"))
    set_value(piece, "ComponentClass", TARGET_CLASS)
    ident = call(editor, TARGET_CLASS + ":GetTargetId")
    connect(result_pin(piece), pin_named(ident, "self"))
    ident_pin = try_pin(ident, "Id", False) or result_pin(ident)
    if ident.find_execute_pin().is_valid():
        chain.to(ident)
    chain.to(set_linked(editor, "LastPhotoId", ident_pin))
    chain.to(widget_visibility(editor, "CaptionWidget", True))
    clear_timer = call(editor, "/Script/Engine.KismetSystemLibrary.K2_ClearTimer")
    bind_world(editor, clear_timer)
    object_pin = clear_timer.find_input_pin("Object")
    if object_pin.is_valid() and not object_pin.list_connected_pins():
        connect(self_pin(editor), object_pin)
    set_value(clear_timer, "FunctionName", "HidePhotoCaption")
    chain.to(clear_timer)
    timer = call(editor, "/Script/Engine.KismetSystemLibrary.K2_SetTimer")
    bind_world(editor, timer)
    object_pin = timer.find_input_pin("Object")
    if object_pin.is_valid() and not object_pin.list_connected_pins():
        connect(self_pin(editor), object_pin)
    set_value(timer, "FunctionName", "HidePhotoCaption")
    set_value(timer, "Time", "2.0")
    set_value(timer, "bLooping", "false")
    chain.to(timer)
    log("TryCapture")


def create_widget_node(editor):
    widgets = []
    for name in editor.list_available_nodes([]):
        text = str(name)
        low = text.lower().replace(" ", "")
        if ("create" in low or "создать" in low) and ("widget" in low or "виджет" in low):
            widgets.append(text)
    log("widget create menu: " + ", ".join(widgets[:8]))
    if widgets:
        return editor.create_node_from_name(widgets[0], unreal.Vector2D(0.0, 0.0), [])
    node = call(editor, "/Script/UMG.WidgetBlueprintLibrary.Create")
    bind_world(editor, node)
    return node


def spawn_widget(editor, chain, controller, var_name, asset_path):
    created = create_widget_node(editor)
    bind_world(editor, created)
    connect(result_pin(controller), first_pin(created, ("OwningPlayer", "Player"), True))
    class_pin = first_pin(created, ("WidgetType", "Class"), True)
    class_path = "{0}.{1}_C".format(asset_path, asset_path.split("/")[-1])
    if not class_pin.set_pin_value(class_path):
        set_value(created, class_pin.get_pin_name(), class_path)
    stored = editor.add_set_member_variable_node(var_name)
    connect(result_pin(created), pin_named(stored, var_name))
    chain.to(created)
    chain.to(stored)
    added = call(editor, "/Script/UMG.UserWidget.AddToViewport")
    connect(result_pin(stored), pin_named(added, "self"))
    chain.to(added)
    chain.to(widget_visibility(editor, var_name, False))


def build_setup(character):
    editor = fresh_function(character, "SetupViewfinder")
    chain = Chain(editor.find_graph_entry_pin())
    fov = camera_fov_get(editor)
    chain.to(set_linked(editor, "WalkFov", result_pin(fov)))
    capture = capture_node(editor)
    photo = editor.add_get_member_variable_node("PhotoRT")
    assigned = editor.add_set_member_variable_node("TextureTarget", "/Script/Engine.SceneCaptureComponent2D")
    connect(result_pin(capture), pin_named(assigned, "self"))
    connect(result_pin(photo), pin_named(assigned, "TextureTarget"))
    chain.to(assigned)
    controller = player_controller(editor)
    spawn_widget(editor, chain, controller, "FrameWidget", FRAME_PATH)
    spawn_widget(editor, chain, controller, "CaptionWidget", CAPTION_PATH)
    log("SetupViewfinder")


def list_k2_nodes(event_editor, node_class):
    try:
        return list(event_editor.list_nodes_of_class(node_class))
    except TypeError:
        nodes = []
        event_editor.list_nodes_of_class(nodes, node_class)
        return list(nodes)


def hook_begin_play(character):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    begin = event_editor.find_event_node("ReceiveBeginPlay")
    if begin is None:
        raise RuntimeError("BeginPlay missing")
    then_pin = begin.find_then_pin()
    guard = 0
    while then_pin.list_connected_pins() and guard < 40:
        node = then_pin.list_connected_pins()[0].get_owning_node()
        if "SetupViewfinder" in str(node.get_node_title()):
            log("BeginPlay already hooks SetupViewfinder")
            return
        then_pin = node.find_then_pin()
        guard += 1
        if not then_pin.is_valid():
            raise RuntimeError("BeginPlay chain has no free then pin")
    setup = call(event_editor, self_fn("SetupViewfinder"))
    connect(then_pin, setup.find_execute_pin())
    log("BeginPlay hooks SetupViewfinder")


def splice_enter(character):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EnterDesk")
    entry = editor.find_graph_entry_pin()
    connected = entry.list_connected_pins()
    if connected and "ClearViewfinder" in str(connected[0].get_owning_node().get_node_title()):
        log("EnterDesk already clears the viewfinder")
        return
    clear = call(editor, self_fn("ClearViewfinder"))
    if connected:
        entry.break_pin_links()
    connect(entry, clear.find_execute_pin())
    for target in connected:
        connect(clear.find_then_pin(), target)
    log("EnterDesk clears the viewfinder first")


def bound_input_node(character, action):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    nodes = list_k2_nodes(event_editor, unreal.K2Node_EnhancedInputAction)
    for node in nodes:
        for prop in ("InputAction", "input_action"):
            try:
                if node.get_editor_property(prop) == action:
                    return event_editor, node
            except Exception:
                pass
        if action.get_name() in str(node.get_node_title()):
            return event_editor, node
    return None


def input_hook(character, action):
    found = bound_input_node(character, action)
    if found is None:
        found = input_event(character, action)
    event_editor, node = found
    triggered = pin_named(node, "Triggered")
    for linked in triggered.list_connected_pins():
        owner = linked.get_owning_node()
        event_editor.remove_nodes([owner])
    return event_editor, triggered


def input_event(character, action):
    event_editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, "EventGraph")
    action_name = action.get_name()
    node = None
    for needle in ("Input|EnhancedActionEvents|" + action_name, action_name):
        try:
            node = spawn_node(event_editor, needle)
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


def build_input(character, viewfinder, capture, zoom):
    event_editor, triggered = input_hook(character, viewfinder)
    toggle = call(event_editor, self_fn("ToggleViewfinder"))
    connect(triggered, toggle.find_execute_pin())
    log("viewfinder input")
    event_editor, triggered = input_hook(character, capture)
    shot = call(event_editor, self_fn("TryCapture"))
    connect(triggered, shot.find_execute_pin())
    log("capture input")
    event_editor, triggered = input_hook(character, zoom)
    node = triggered.get_owning_node()
    apply = call(event_editor, self_fn("ApplyZoom"))
    value = pin_named(node, "ActionValue")
    if not value.try_create_connection(pin_named(apply, "Wheel")):
        axis = call(event_editor, "/Script/EnhancedInput.EnhancedInputLibrary.Conv_InputActionValueToAxis1D")
        connect(value, first_pin(axis, ("InValue", "InActionValue", "ActionValue"), True))
        connect(result_pin(axis), pin_named(apply, "Wheel"))
    connect(triggered, apply.find_execute_pin())
    log("zoom input")


def remember_photo(character, target):
    generated = character.generated_class()
    if generated is None:
        raise RuntimeError("character class missing after compile")
    defaults = unreal.get_default_object(generated)
    defaults.set_editor_property("PhotoRT", target)
    log("PhotoRT default assigned")


def compile_character(character):
    compiled = LIB.compile_blueprint(character)
    log("character compile " + str(compiled))
    if compiled:
        return
    for name in graph_names(character):
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, name)
        try:
            bad = list(editor.list_nodes_with_errors())
        except TypeError:
            bad = []
            editor.list_nodes_with_errors(bad)
        for node in bad:
            log("error in {0}: {1}".format(name, node.get_node_title()))


def build_character(frame_class, caption_class, render_target):
    character = unreal.EditorAssetLibrary.load_asset(CHARACTER_PATH)
    drop_stale_graphs(character)
    bool_type = basic("bool")
    real_type = basic("real")
    string_type = basic("string")
    ensure_member(character, "bViewfinder", bool_type)
    ensure_member(character, "WalkFov", real_type)
    ensure_member(character, "AimDist", real_type)
    ensure_member(character, "LastPhotoId", string_type)
    ensure_member(character, "LastPhoto", object_type(unreal.Texture.static_class()))
    ensure_member(character, "PhotoRT", object_type(unreal.TextureRenderTarget2D.static_class()))
    ensure_member(character, "AimActor", object_type(unreal.Actor.static_class()))
    ensure_member(character, "FrameWidget", object_type(frame_class), True)
    ensure_member(character, "CaptionWidget", object_type(caption_class), True)
    template = ensure_capture_component(character)
    configure_capture(template, render_target)
    LIB.compile_blueprint(character)
    remember_capture_name(template)
    build_clear(character)
    LIB.compile_blueprint(character)
    build_hide_caption(character)
    LIB.compile_blueprint(character)
    build_toggle(character)
    build_zoom(character)
    build_consider(character)
    LIB.compile_blueprint(character)
    build_try_capture(character)
    build_setup(character)
    compile_character(character)
    hook_begin_play(character)
    splice_enter(character)
    viewfinder = ensure_action("IA_Viewfinder", unreal.InputActionValueType.BOOLEAN)
    shot = ensure_action("IA_Capture", unreal.InputActionValueType.BOOLEAN)
    zoom = ensure_action("IA_Zoom", unreal.InputActionValueType.AXIS1D)
    context = unreal.EditorAssetLibrary.load_asset(IMC_PATH)
    ensure_key(context, viewfinder, "RightMouseButton", True)
    ensure_key(context, shot, "LeftMouseButton", True)
    ensure_key(context, zoom, "MouseWheelAxis", False)
    unreal.EditorAssetLibrary.save_loaded_asset(context)
    build_input(character, viewfinder, shot, zoom)
    compile_character(character)
    remember_photo(character, render_target)
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    return character


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("viewfinder 04\n")
    target_class = unreal.EditorAssetLibrary.load_blueprint_class(TARGET_PATH)
    if target_class is None:
        raise RuntimeError("BP_PhotoTarget class missing")
    configure_radio(target_class)
    render_target = ensure_render_target()
    frame = ensure_frame_widget()
    caption = ensure_caption_widget()
    LIB.compile_blueprint(frame)
    LIB.compile_blueprint(caption)
    frame_class = frame.generated_class()
    caption_class = caption.generated_class()
    log("widget classes {0} {1}".format(frame_class, caption_class))
    if frame_class is None or caption_class is None:
        raise RuntimeError("widget class was not generated")
    build_character(frame_class, caption_class, render_target)
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    log("done")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
        raise
