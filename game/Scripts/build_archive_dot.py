# Red "new entry" dot on the archive icon.
# ArchiveSeen is a bit mask of files the player opened. ArchiveDot shows the dot while some
# unlocked file (1..10, unlocked when ArchiveDepth >= index) has no bit in the mask.
import importlib
import sys
import traceback

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk
importlib.reload(desk)

LOG_PATH = r"c:\cursor\code0x01\game\Saved\archive_dot.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CHAR_CLASS = CHAR + ".BP_FirstPersonCharacter_C"
DESKTOP = "/Game/UI/WBP_Desktop"
MATH = "/Script/Engine.KismetMathLibrary."
LIB = unreal.BlueprintEditorLibrary
LINES = []


def log(text):
    LINES.append(str(text))


def build_widget():
    asset = unreal.EditorAssetLibrary.load_asset(DESKTOP)
    tree = unreal.load_object(None, DESKTOP + ".WBP_Desktop:WidgetTree")
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[obj.get_name()] = obj
    icon = found["IconArchive"]
    data = icon.slot.get_editor_property("layout_data")
    anchors = data.get_editor_property("anchors")
    offsets = data.get_editor_property("offsets")
    alignment = data.get_editor_property("alignment")
    log("icon offsets {0} {1} {2} {3} align {4} {5}".format(offsets.left, offsets.top, offsets.right, offsets.bottom, alignment.x, alignment.y))
    old = found.get("ArchDot")
    if old is not None and isinstance(old, unreal.Border):
        old.remove_from_parent()
        log("removed old border dot")
    # A Button is exposed as a variable by default; a Border or TextBlock is not.
    dot = found.get("ArchDotBtn")
    if dot is None:
        dot = unreal.new_object(unreal.Button, tree, "ArchDotBtn")
        found["Place"].add_child(dot)
    red = unreal.LinearColor(0.88, 0.08, 0.08, 1.0)
    style = dot.get_editor_property("widget_style")
    for name in ("normal", "hovered", "pressed", "disabled"):
        brush = style.get_editor_property(name)
        tint = brush.get_editor_property("tint_color")
        tint.set_editor_property("specified_color", red)
        brush.set_editor_property("tint_color", tint)
        style.set_editor_property(name, brush)
    style.set_editor_property("normal_padding", unreal.Margin(0, 0, 0, 0))
    style.set_editor_property("pressed_padding", unreal.Margin(0, 0, 0, 0))
    dot.set_editor_property("widget_style", style)
    dot.set_editor_property("background_color", red)
    desk.set_prop(dot, ("is_focusable", "IsFocusable"), False)
    dot.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    dot_data = unreal.AnchorData()
    dot_data.set_editor_property("anchors", anchors)
    dot_data.set_editor_property("alignment", unreal.Vector2D(0.5, 0.5))
    centre_x = offsets.left + 37.0
    centre_y = offsets.top - 29.0
    dot_data.set_editor_property("offsets", unreal.Margin(centre_x, centre_y, 16.0, 16.0))
    dot.slot.set_editor_property("layout_data", dot_data)
    try:
        dot.slot.set_editor_property("z_order", 7)
    except Exception:
        pass
    log("dot at {0:.0f} {1:.0f}".format(centre_x, centre_y))
    compiled = LIB.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("desktop compile " + str(compiled))


def editor_of(bp, name):
    return unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)


def widget_pin(editor, desk_pin, member):
    title = "Получить" + member
    node = editor.create_node_from_name("Переменные|WBP_Desktop|" + title, unreal.Vector2D(0, 0), [desk_pin])
    if node is None:
        for item in editor.list_available_nodes([desk_pin]):
            if str(item).endswith(title):
                node = editor.create_node_from_name(str(item), unreal.Vector2D(0, 0), [desk_pin])
                break
    if node is None:
        for item in editor.list_available_nodes([desk_pin]):
            if "Arch" in str(item):
                log("avail " + str(item))
        raise RuntimeError("no getter " + member)
    own = desk.try_pin(node, "self", True)
    if own is not None and not list(own.list_connected_pins()):
        desk.connect(desk_pin, own)
    return desk.result_pin(node)


def set_shown(editor, widget_pin_, shown):
    node = desk.call(editor, "/Script/UMG.Widget.SetVisibility")
    desk.connect(widget_pin_, desk.pin_named(node, "self"))
    desk.set_value(node, "InVisibility", "HitTestInvisible" if shown else "Collapsed")
    return node


def build_dot_function(bp):
    editor = desk.clear_function(bp, "ArchiveDot")
    depth = desk.get_var(editor, "ArchiveDepth")
    seen = desk.get_var(editor, "ArchiveSeen")
    acc = None
    for index in range(1, 11):
        unlocked = desk.call(editor, MATH + "GreaterEqual_IntInt")
        desk.connect(depth, desk.pin_named(unlocked, "A"))
        desk.connect(desk.literal_int(editor, index), desk.pin_named(unlocked, "B"))
        bit = desk.call(editor, MATH + "And_IntInt")
        desk.connect(seen, desk.pin_named(bit, "A"))
        desk.connect(desk.literal_int(editor, 1 << index), desk.pin_named(bit, "B"))
        unread = desk.call(editor, MATH + "EqualEqual_IntInt")
        desk.connect(desk.result_pin(bit), desk.pin_named(unread, "A"))
        desk.connect(desk.literal_int(editor, 0), desk.pin_named(unread, "B"))
        term = desk.call(editor, MATH + "BooleanAND")
        desk.connect(desk.result_pin(unlocked), desk.pin_named(term, "A"))
        desk.connect(desk.result_pin(unread), desk.pin_named(term, "B"))
        if acc is None:
            acc = desk.result_pin(term)
        else:
            both = desk.call(editor, MATH + "BooleanOR")
            desk.connect(acc, desk.pin_named(both, "A"))
            desk.connect(desk.result_pin(term), desk.pin_named(both, "B"))
            acc = desk.result_pin(both)
    branch = editor.add_branch_node()
    desk.connect(editor.find_graph_entry_pin(), branch.find_execute_pin())
    desk.connect(acc, branch.find_condition_pin())
    desk_pin = desk.get_var(editor, "DesktopWidget")
    on = set_shown(editor, widget_pin(editor, desk_pin, "ArchDotBtn"), True)
    off = set_shown(editor, widget_pin(editor, desk_pin, "ArchDotBtn"), False)
    desk.connect(branch.find_then_pin(), on.find_execute_pin())
    desk.connect(branch.find_else_pin(), off.find_execute_pin())
    log("ArchiveDot built")


def insert_after(then_pin, fresh):
    linked = list(then_pin.list_connected_pins())
    nxt = linked[0] if linked else None
    if nxt is not None:
        then_pin.break_pin_links()
    desk.connect(then_pin, fresh.find_execute_pin())
    if nxt is not None:
        desk.connect(fresh.find_then_pin(), nxt)


def splice_poll(bp):
    editor = editor_of(bp, "PollArchive")
    if desk.graph_mentions(editor, "ArchiveSeen"):
        log("poll already")
        return
    for node in desk.all_nodes(editor):
        if str(node.get_node_title()) != "ShowLog":
            continue
        index = None
        for pin in node.list_input_pins():
            if str(pin.get_pin_name()) == "Index":
                index = int(str(pin.get_pin_value()) or "0")
        merged = desk.call(editor, MATH + "Or_IntInt")
        desk.connect(desk.get_var(editor, "ArchiveSeen"), desk.pin_named(merged, "A"))
        desk.connect(desk.literal_int(editor, 1 << index), desk.pin_named(merged, "B"))
        stored = editor.add_set_member_variable_node("ArchiveSeen")
        desk.connect(desk.result_pin(merged), desk.pin_named(stored, "ArchiveSeen"))
        insert_after(node.find_then_pin(), stored)
    entry = editor.find_graph_entry_pin()
    called = desk.call(editor, CHAR_CLASS + ":ArchiveDot")
    first = list(entry.list_connected_pins())
    nxt = first[0] if first else None
    if nxt is not None:
        entry.break_pin_links()
    desk.connect(entry, called.find_execute_pin())
    if nxt is not None:
        desk.connect(called.find_then_pin(), nxt)
    log("poll spliced")


def splice_start(bp):
    editor = editor_of(bp, "StartNight")
    if desk.graph_mentions(editor, "ArchiveSeen"):
        log("start already")
        return
    for node in desk.all_nodes(editor):
        if str(node.get_node_title()) == "Set ArchiveDepth":
            stored = editor.add_set_member_variable_node("ArchiveSeen")
            desk.connect(desk.literal_int(editor, 0), desk.pin_named(stored, "ArchiveSeen"))
            insert_after(node.find_then_pin(), stored)
            log("start spliced")
            return
    raise RuntimeError("no Set ArchiveDepth in StartNight")


def main():
    build_widget()
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    desk.ensure_member(bp, "ArchiveSeen", desk.basic("int"))
    LIB.compile_blueprint(bp)
    build_dot_function(bp)
    LIB.compile_blueprint(bp)
    splice_poll(bp)
    splice_start(bp)
    compiled = LIB.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    log("character compile " + str(compiled))


try:
    main()
except Exception:
    log(traceback.format_exc())
with open(LOG_PATH, "w", encoding="utf-8") as handle:
    handle.write("\n".join(LINES))

