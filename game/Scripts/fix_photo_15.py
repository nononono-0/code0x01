import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG = r"c:\cursor\code0x01\game\Saved\photo_fix15.log"
LINES = []
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"


def log(text):
    LINES.append(str(text))


def flush():
    open(LOG, "w", encoding="utf-8").write("\n".join(LINES))


def titles(editor):
    return [str(node.get_node_title()) for node in desk.all_nodes(editor)]


def node_titled(editor, needles):
    found = []
    for node in desk.all_nodes(editor):
        title = str(node.get_node_title()).lower()
        if any(needle in title for needle in needles):
            found.append(node)
    return found


def move_links(source_pin, dest_pin):
    targets = list(source_pin.list_connected_pins())
    source_pin.break_pin_links()
    for pin in targets:
        desk.connect(dest_pin, pin)
    return len(targets)


def insert_before(exec_input, node):
    sources = list(exec_input.list_connected_pins())
    exec_input.break_pin_links()
    if sources:
        desk.connect(sources[0], node.find_execute_pin())
    desk.connect(node.find_then_pin(), exec_input)


def insert_after_entry(entry, node):
    nxt = list(entry.list_connected_pins())
    entry.break_pin_links()
    desk.connect(entry, node.find_execute_pin())
    if nxt:
        desk.connect(node.find_then_pin(), nxt[0])


bp = unreal.EditorAssetLibrary.load_asset(CHAR)
deck = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "LogDeck")
silenced = 0
for node in node_titled(deck, ("print", "печат")):
    if desk.try_pin(node, "bPrintToScreen", True) is None:
        log("print pins " + ", ".join(str(pin.get_pin_name()) for pin in node.list_input_pins()))
        continue
    desk.set_value(node, "bPrintToScreen", "false")
    silenced += 1
log("screen prints off " + str(silenced))


def bounds_node(editor, location_node):
    bounds = desk.call(editor, "/Script/Engine.Actor.GetActorBounds")
    self_in = desk.pin_named(location_node, "self")
    source = list(self_in.list_connected_pins())
    if not source:
        raise RuntimeError("location has no actor")
    desk.connect(source[0], desk.pin_named(bounds, "self"))
    flag = desk.try_pin(bounds, "bOnlyCollidingComponents", True)
    if flag is not None:
        flag.set_pin_value("false")
    origin = desk.first_pin(bounds, ("Origin", "ReturnValue"), False)
    moved = move_links(desk.result_pin(location_node), origin)
    execute = bounds.find_execute_pin()
    log("bounds links " + str(moved) + " exec " + str(execute.is_valid()))
    return bounds if execute.is_valid() else None


consider = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "ConsiderTarget")
locations = []
for node in desk.all_nodes(consider):
    title = str(node.get_node_title()).lower()
    if "actor location" in title or "положение актора" in title:
        locations.append(node)
log("consider locations " + str(len(locations)) + " / " + " | ".join(titles(consider)[:12]))
if len(locations) != 1:
    raise RuntimeError("ConsiderTarget location count " + str(len(locations)))
if list(desk.result_pin(locations[0]).list_connected_pins()):
    placed = bounds_node(consider, locations[0])
    if placed is not None:
        insert_after_entry(consider.find_graph_entry_pin(), placed)
else:
    log("consider already uses bounds")

capture = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "TryCapture")
traces = node_titled(capture, ("line trace", "трассир", "linetrace"))
log("traces " + str(len(traces)))
if len(traces) != 1:
    raise RuntimeError("TryCapture trace count " + str(len(traces)))
trace = traces[0]
end = desk.first_pin(trace, ("End", "TraceEnd"), True)
end_src = list(end.list_connected_pins())[0].get_owning_node()
if "bounds" in str(end_src.get_node_title()).lower() or "границ" in str(end_src.get_node_title()).lower():
    log("trace already uses bounds")
else:
    placed = bounds_node(capture, end_src)
    if placed is not None:
        insert_before(trace.find_execute_pin(), placed)

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)

sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for actor in sub.get_all_level_actors():
    if actor.get_actor_label() == "Cds":
        actor.set_actor_location(unreal.Vector(50.0, 150.0, 36.0), False, True)
        actor.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False)
        log("cds moved")
unreal.EditorLevelLibrary.save_current_level()
log("saved")
flush()
