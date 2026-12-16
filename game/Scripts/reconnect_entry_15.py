import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG = r"c:\cursor\code0x01\game\Saved\entry15.log"
LINES = []
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "ConsiderTarget")
entry = editor.find_graph_entry_pin()
LINES.append("entry links " + str(len(list(entry.list_connected_pins()))))
if not list(entry.list_connected_pins()):
    for node in desk.all_nodes(editor):
        if str(node.get_node_title()) != "Ответвление":
            continue
        pin = node.find_execute_pin()
        if pin.is_valid() and not list(pin.list_connected_pins()):
            desk.connect(entry, pin)
            LINES.append("entry connected to first branch")
            break
LINES.append("entry links now " + str(len(list(entry.list_connected_pins()))))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
LINES.append("saved")
open(LOG, "w", encoding="utf-8").write("\n".join(LINES))
