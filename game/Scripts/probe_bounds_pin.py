import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG = r"c:\cursor\code0x01\game\Saved\bounds_pin15.log"
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
lines = []
for graph in ("ConsiderTarget", "TryCapture", "LogDeck"):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    lines.append("== " + graph)
    for node in desk.all_nodes(editor):
        title = str(node.get_node_title())
        low = title.lower()
        if "bounds" in low or "границ" in low or "print" in low or "печат" in low:
            pins = []
            for pin in list(node.list_input_pins()) + list(node.list_output_pins()):
                linked = list(pin.list_connected_pins())
                pins.append("{0}:{1} links {2}".format(
                    "in" if pin in list(node.list_input_pins()) else "out",
                    pin.get_pin_name(), len(linked),
                ))
            lines.append(title + " | " + " ; ".join(pins))
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
