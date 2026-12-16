import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG = r"c:\cursor\code0x01\game\Saved\graph15.log"
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
lines = []
for graph in ("ConsiderTarget", "TryCapture"):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    lines.append("== " + graph)
    for node in desk.all_nodes(editor):
        title = str(node.get_node_title())
        info = []
        for pin in node.list_input_pins():
            linked = list(pin.list_connected_pins())
            try:
                val = str(pin.get_pin_value())
            except Exception:
                val = ""
            info.append("{0}={1}[{2}]".format(pin.get_pin_name(), val[:20], len(linked)))
        lines.append(title + " : " + " ".join(info))
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
