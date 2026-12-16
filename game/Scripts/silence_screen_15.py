import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG = r"c:\cursor\code0x01\game\Saved\silence15.log"
LINES = []
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")


def silence(graph_name):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph_name)
    count = 0
    for node in desk.all_nodes(editor):
        if "Print" not in str(node.get_node_title()):
            continue
        screen = desk.pin_named(node, "bPrintToScreen")
        if list(screen.list_connected_pins()):
            LINES.append(graph_name + " already wired")
            continue
        flag = desk.call(editor, "/Script/Engine.KismetSystemLibrary.MakeLiteralBool")
        desk.set_value(flag, "Value", "false")
        desk.connect(desk.result_pin(flag), screen)
        count += 1
    LINES.append(graph_name + " wired " + str(count))


silence("LogDeck")
silence("LogCounters")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
LINES.append("saved")
open(LOG, "w", encoding="utf-8").write("\n".join(LINES))
