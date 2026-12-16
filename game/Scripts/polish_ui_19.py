# Pause settings take the menu sheet's size, padding and sliders. Grass reaches the bottom; clouds spread across the sky.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\polish19.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LIB = unreal.BlueprintEditorLibrary
SYS = "/Script/Engine.KismetSystemLibrary."
UMG = "/Script/UMG."
GETTERS = {}


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def tree_of(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    return asset, tree


def find(tree, name):
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and str(obj.get_name()) == name:
            return obj
    return None


def place(widget, amin, amax, z_order):
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", unreal.Vector2D(amin[0], amin[1]))
    anchors.set_editor_property("maximum", unreal.Vector2D(amax[0], amax[1]))
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchors)
    data.set_editor_property("alignment", unreal.Vector2D(0.0, 0.0))
    data.set_editor_property("offsets", unreal.Margin(0, 0, 0, 0))
    slot = widget.slot
    slot.set_editor_property("layout_data", data)
    try:
        slot.set_editor_property("z_order", z_order)
    except Exception:
        pass


def copy_font(source, target):
    src = source.get_editor_property("font")
    dst = target.get_editor_property("font")
    dst.set_editor_property("font_object", src.get_editor_property("font_object"))
    dst.set_editor_property("size", src.get_editor_property("size"))
    dst.set_editor_property("typeface_font_name", "Regular")
    target.set_editor_property("font", dst)


def dress_pause():
    menu_asset, menu_tree = tree_of("/Game/UI/WBP_MainMenu")
    pause_asset, pause_tree = tree_of("/Game/UI/WBP_Pause")
    sheet = find(menu_tree, "Sheet")
    panel = find(pause_tree, "Panel")
    data = sheet.slot.get_editor_property("layout_data")
    anchors = data.get_editor_property("anchors")
    amin = anchors.get_editor_property("minimum")
    amax = anchors.get_editor_property("maximum")
    width = amax.x - amin.x
    height = amax.y - amin.y
    left = (1.0 - width) * 0.5
    top = (1.0 - height) * 0.5
    place(panel, (left, top), (left + width, top + height), 1)
    panel.set_editor_property("brush_color", sheet.get_editor_property("brush_color"))
    panel.set_editor_property("padding", sheet.get_editor_property("padding"))
    try:
        panel.set_editor_property("clipping", sheet.get_editor_property("clipping"))
    except Exception:
        pass
    log("panel {0:.2f},{1:.2f} - {2:.2f},{3:.2f}".format(left, top, left + width, top + height))
    sound = find(menu_tree, "SldSound")
    style = sound.get_editor_property("widget_style")
    pad = sound.slot.get_editor_property("padding")
    for name in ("SldSoundP", "SldMouseP"):
        slider = find(pause_tree, name)
        slider.set_editor_property("widget_style", style)
        slider.slot.set_editor_property("padding", pad)
    for src_name, dst_name in (("LblSound", "LblSoundP"), ("LblMouse", "LblMouseP"), ("TxtTitle", "TxtPause")):
        copy_font(find(menu_tree, src_name), find(pause_tree, dst_name))
        log(dst_name + " size " + str(find(pause_tree, dst_name).get_editor_property("font").get_editor_property("size")))
    box = find(pause_tree, "PauseBox")
    names = []
    for index in range(box.get_children_count()):
        names.append(box.get_child_at(index).get_name())
    log("pause box " + ", ".join(names))
    LIB.compile_blueprint(pause_asset)
    unreal.EditorAssetLibrary.save_loaded_asset(pause_asset)
    return names


def dress_sky():
    asset, tree = tree_of("/Game/UI/WBP_Desktop")
    hill = find(tree, "Hill")
    green = hill.get_editor_property("brush_color")
    place(hill, (0.0, 0.55), (1.0, 1.0), 0)
    bar = find(tree, "Taskbar")
    bar.set_editor_property("brush_color", green)
    bar.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    spots = (
        ((0.02, 0.03), (0.26, 0.12)),
        ((0.32, 0.06), (0.60, 0.16)),
        ((0.68, 0.02), (0.97, 0.11)),
        ((0.10, 0.16), (0.34, 0.25)),
        ((0.42, 0.18), (0.70, 0.28)),
        ((0.74, 0.15), (0.96, 0.24)),
    )
    sample = find(tree, "Cloud0")
    color = sample.get_editor_property("brush_color")
    parent = sample.get_parent()
    for index, (amin, amax) in enumerate(spots):
        name = "Cloud{0}".format(index)
        cloud = find(tree, name)
        if cloud is None:
            cloud = unreal.new_object(unreal.Border, tree, name)
            cloud.set_editor_property("brush_color", color)
            parent.add_child(cloud)
            log("added " + name)
        else:
            cloud.set_editor_property("brush_color", color)
            cloud.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        place(cloud, amin, amax, 2)
    LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("sky saved")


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
        raise RuntimeError("no pin " + name)
    return found


def connect(source, target):
    if not source.try_create_connection(target):
        raise RuntimeError("connect failed")


def set_value(node, name, value):
    if not pin_named(node, name).set_pin_value(str(value)):
        raise RuntimeError("value rejected " + name)


def call(editor, path):
    node = editor.add_call_function_node(path)
    if node is None:
        raise RuntimeError("missing " + path)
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


def has_text(editor, text):
    for node in all_nodes(editor):
        for pin in node.list_input_pins():
            try:
                if str(pin.get_default_as_string()) == text:
                    return True
            except Exception:
                continue
    return False


def index_getters(editor):
    GETTERS.clear()
    for name in editor.list_available_nodes([]):
        text = str(name)
        if "Получить" in text and "WBP" in text:
            GETTERS[text] = text


def getter(editor, parent_pin, var_name):
    tail = "Получить" + var_name
    matches = [name for name in GETTERS if name.endswith(tail)]
    if len(matches) != 1:
        raise RuntimeError("getter " + var_name)
    node = editor.create_node_from_name(matches[0], unreal.Vector2D(0, 0), [])
    for pin in node.list_input_pins():
        low = str(pin.get_pin_name()).lower()
        if "exec" in low or low in ("then", "execute"):
            continue
        connect(parent_pin, pin)
        return result_pin(node)
    raise RuntimeError("no target")


def dynamic_cast(editor):
    options = []
    for name in editor.list_available_nodes([]):
        text = str(name)
        low = text.lower()
        if "cast" in low or "привед" in low:
            options.append(text)
    node = editor.create_node_from_name(options[0], unreal.Vector2D(0, 0), [])
    base = unreal.load_class(None, "/Script/CoreUObject.Object")
    editor.retarget_node_class(node, base, unreal.TextBlock.static_class())
    return node


def cast_out(node):
    then_pin = node.find_then_pin()
    for pin in node.list_output_pins():
        if pin == then_pin:
            continue
        name = str(pin.get_pin_name()).lower()
        if "fail" in name or "else" in name or name in ("then", "execute"):
            continue
        return pin
    raise RuntimeError("cast out missing")


def retitle(function_name, words):
    character = unreal.EditorAssetLibrary.load_asset(CHAR)
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(character, function_name)
    if has_text(editor, words):
        log(function_name + " already says " + words)
        return
    index_getters(editor)
    entry = editor.find_graph_entry_pin()
    nxt = list(entry.list_connected_pins())
    old = nxt[0] if nxt else None
    if old is not None:
        entry.break_pin_links()
    parent = result_pin(editor.add_get_member_variable_node("PauseWidget"))
    title = getter(editor, parent, "BtnGo")
    for _ in range(2):
        up = call(editor, UMG + "Widget.GetParent")
        connect(title, pin_named(up, "self"))
        title = result_pin(up)
    child = call(editor, UMG + "PanelWidget.GetChildAt")
    connect(title, pin_named(child, "self"))
    set_value(child, "Index", "0")
    cast = dynamic_cast(editor)
    connect(result_pin(child), pin_named(cast, "Object"))
    made = call(editor, SYS + "MakeLiteralString")
    set_value(made, "Value", words)
    converted = call(editor, "/Script/Engine.KismetTextLibrary.Conv_StringToText")
    connect(result_pin(made), pin_named(converted, "InString"))
    writer = call(editor, UMG + "TextBlock.SetText")
    connect(cast_out(cast), pin_named(writer, "self"))
    connect(result_pin(converted), pin_named(writer, "InText"))
    connect(entry, cast.find_execute_pin())
    connect(cast.find_then_pin(), writer.find_execute_pin())
    if old is not None:
        connect(writer.find_then_pin(), old)
    log(function_name + " title " + words)


def main():
    open(LOG_PATH, "w", encoding="utf-8").close()
    order = dress_pause()
    if not order or order[0] != "TxtPause":
        raise RuntimeError("title is not the first row: " + ", ".join(order))
    dress_sky()
    retitle("ShowPauseSettings", "Настройки")
    retitle("HidePauseSettings", "Диспетчер задач")
    character = unreal.EditorAssetLibrary.load_asset(CHAR)
    compiled = LIB.compile_blueprint(character)
    log("compile " + str(compiled))
    if not compiled:
        raise RuntimeError("compile failed")
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("done")


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
