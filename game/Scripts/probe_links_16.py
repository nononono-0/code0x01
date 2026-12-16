import json
import os

import unreal

LOG = r"c:\cursor\code0x01\game\Saved\links16.log"
lines = []


def log(text):
    lines.append(str(text))


def main():
    try:
        subsystem = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
        bp = subsystem.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CommitCode")
        hits = []
        for node in editor.list_all_nodes():
            if str(node.get_node_title()) == "Set StageIndex":
                hits.append(node)
        log("hits " + str(len(hits)))
        node = hits[0]
        pin = node.find_then_pin()
        log("pin methods " + ",".join(name for name in dir(pin) if "link" in name.lower() or "break" in name.lower() or "connect" in name.lower()))
        log("editor methods " + ",".join(name for name in dir(editor) if "link" in name.lower() or "break" in name.lower()))
        linked = pin.list_connected_pins()
        log("linked " + str(len(linked)))
        if linked:
            other = linked[0]
            log("other " + str(other.get_pin_name()) + " node " + str(other.get_owning_node().get_node_title()))
            pin.break_single_pin_link(other)
            log("after break " + str(len(list(pin.list_connected_pins()))))
            pin.try_create_connection(other)
            log("after restore " + str(len(list(pin.list_connected_pins()))))
    except Exception:
        import traceback
        log(traceback.format_exc())
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


main()
