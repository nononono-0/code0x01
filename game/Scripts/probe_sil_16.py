# Dump the nodes slice 16 has to hook. Run inside the open editor.
import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_sil16.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LIB = unreal.BlueprintEditorLibrary
LINES = []


def log(text):
    LINES.append(str(text))


def flush():
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


def pins(node):
    rows = []
    for pin in list(node.list_input_pins()) + list(node.list_output_pins()):
        try:
            value = pin.get_pin_value()
        except Exception:
            value = ""
        if value:
            rows.append(str(pin.get_pin_name()) + "=" + str(value))
    return ",".join(rows)


def main():
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    for name in (
        "TryCapture",
        "CommitCode",
        "TickNight",
        "StartNight",
        "ResetNight",
        "EnterDesk",
        "ExitDesk",
        "ShowReport",
        "NightDefeat",
        "TypeDigit",
        "OpenPause",
        "ReadSliders",
    ):
        log("## " + name)
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
        for node in editor.list_all_nodes():
            title = str(node.get_node_title())
            extra = pins(node)
            if any(key in title for key in (
                "LastPhoto", "StageIndex", "FalsePhoto", "Caption", "GamePhase",
                "Elapsed", "Print", "TargetId", "AimActor", "bDesk", "bViewfinder",
            )) or extra:
                log("  {0} | {1} | {2}".format(node.get_name(), title, extra))
    flush()


main()
