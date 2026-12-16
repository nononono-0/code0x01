# Walk the exec wires slice 16 just added.
import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_sil16b.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LINES = []


def log(text):
    LINES.append(str(text))


def title(node):
    return str(node.get_node_title())


def walk(editor, start, depth=0, seen=None):
    if seen is None:
        seen = set()
    if start is None or depth > 40:
        return
    key = start.get_name()
    if key in seen:
        log("  " * depth + "(again) " + title(start))
        return
    seen.add(key)
    bits = []
    for pin in start.list_input_pins():
        try:
            value = str(pin.get_pin_value())
        except Exception:
            value = ""
        if value and value not in ("0", "false", "None"):
            bits.append(str(pin.get_pin_name()) + "=" + value)
    log("  " * depth + title(start) + (" | " + ",".join(bits) if bits else ""))
    then = start.find_then_pin()
    if then.is_valid() and then.list_connected_pins():
        walk(editor, then.list_connected_pins()[0].get_owning_node(), depth + 1, seen)
    try:
        other = start.find_else_pin()
    except Exception:
        other = None
    if other is not None and other.is_valid() and other.list_connected_pins():
        log("  " * depth + "else ->")
        walk(editor, other.list_connected_pins()[0].get_owning_node(), depth + 1, seen)


def from_entry(bp, name):
    log("## " + name)
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
    entry = editor.find_graph_entry_pin()
    if not entry.list_connected_pins():
        log("  (loose entry)")
        return
    walk(editor, entry.list_connected_pins()[0].get_owning_node())


def main():
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    for name in (
        "SilApply", "SilHide", "SilShow", "SilSync", "SilRoll", "SilClear",
        "SilNote", "SilDismiss", "SilTick", "StartNight", "EnterDesk",
        "ExitDesk", "ShowReport", "CommitCode", "TickNight", "TypeDigit",
        "OpenPause", "TryCapture",
    ):
        try:
            from_entry(bp, name)
        except Exception as error:
            log("## " + name + " FAIL " + str(error))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
