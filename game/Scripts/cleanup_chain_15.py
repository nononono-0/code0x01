import unreal

LOG = r"c:\cursor\code0x01\game\Saved\cleanup15.log"
LINES = []
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")


def log(text):
    LINES.append(str(text))


def nodes_of(editor):
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        found = []
        editor.list_all_nodes(found)
        return list(found)


def then_node(node):
    then = node.find_then_pin()
    if not then.is_valid():
        return None
    linked = list(then.list_connected_pins())
    if not linked:
        return None
    return linked[0].get_owning_node()


def incoming_exec(node):
    for pin in node.list_input_pins():
        try:
            if pin.is_exec_pin() and list(pin.list_connected_pins()):
                return True
        except Exception:
            continue
    return False


editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SetupTermExtras")
pin = editor.find_graph_entry_pin()
clears = 0
cut = None
seen = set()
while pin is not None and pin.get_owning_node().get_name() not in seen:
    node = pin.get_owning_node()
    seen.add(node.get_name())
    if str(node.get_node_title()) == "Clear":
        clears += 1
        if clears == 4:
            cut = node
            break
    pin = node.find_then_pin() if node.find_then_pin().is_valid() else None
    if pin is not None:
        linked = list(pin.list_connected_pins())
        pin = linked[0] if linked else None

if cut is None:
    log("fourth clear not found, clears " + str(clears))
else:
    for pin in cut.list_input_pins():
        try:
            if pin.is_exec_pin():
                pin.break_pin_links()
        except Exception:
            continue
    extra = []
    node = cut
    guard = set()
    while node is not None and node.get_name() not in guard:
        guard.add(node.get_name())
        extra.append(node)
        node = then_node(node)
    editor.remove_nodes(extra)
    log("removed duplicate tail " + str(len(extra)))

orphans = []
for node in nodes_of(editor):
    title = str(node.get_node_title())
    if title == "Create Widget" and not incoming_exec(node):
        orphans.append(node)
if orphans:
    editor.remove_nodes(orphans)
    log("removed orphan creates " + str(len(orphans)))

collapse = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CollapseAfters")
loose = []
for node in nodes_of(collapse):
    if "For Each" in str(node.get_node_title()) and not incoming_exec(node):
        loose.append(node)
        body = None
        for pin in node.list_output_pins():
            if "Loop" in str(pin.get_pin_name()) or "Тело" in str(pin.get_pin_name()):
                linked = list(pin.list_connected_pins())
                if linked:
                    body = linked[0].get_owning_node()
        if body is not None and body not in loose:
            loose.append(body)
if loose:
    collapse.remove_nodes(loose)
    log("removed loose loop " + str(len(loose)))

status = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "StatusLine")
entry = status.find_graph_entry_pin().get_owning_node()
linked = list(entry.find_then_pin().list_connected_pins()) if entry.find_then_pin().is_valid() else []
kept = linked[0].get_owning_node().get_name() if linked else ""
spare = []
for node in nodes_of(status):
    title = str(node.get_node_title())
    if "возврат" in title.lower() or title in ("Return Node", "Return"):
        if node.get_name() != kept and not incoming_exec(node):
            spare.append(node)
if spare:
    status.remove_nodes(spare)
    log("removed spare return " + str(len(spare)))

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
nudge = {"WallClock": (415.0, 328.6, 120.0), "Poster": (125.0, 589.0, 125.0), "Panel": (3.0, 370.0, 110.0), "Meter": (400.0, 353.5, 115.0)}
for actor in actors.get_all_level_actors():
    label = actor.get_actor_label()
    if label in nudge:
        x, y, z = nudge[label]
        actor.set_actor_location(unreal.Vector(x, y, z), False, True)
        log("nudged " + label)
unreal.EditorLevelLibrary.save_current_level()
log("saved")
open(LOG, "w", encoding="utf-8").write("\n".join(LINES))
