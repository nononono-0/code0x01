import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG = r"c:\cursor\code0x01\game\Saved\prints15.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
bp = unreal.EditorAssetLibrary.load_asset(CHAR)
lines = []
needles = ("CODE0X01", "Print", "печат", "Debug", "OnScreen")
for name in desk.graph_names(bp):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
    if editor is None:
        continue
    for node in desk.all_nodes(editor):
        title = str(node.get_node_title())
        hit = any(needle.lower() in title.lower() for needle in needles)
        pin_hits = []
        for pin in list(node.list_input_pins()) + list(node.list_output_pins()):
            try:
                value = str(pin.get_pin_value())
            except Exception:
                value = ""
            if "CODE" in value or "code" in value.lower() and len(value) < 80:
                pin_hits.append(str(pin.get_pin_name()) + "=" + value)
                hit = True
        if not hit:
            continue
        if not pin_hits and "print" not in title.lower() and "печат" not in title.lower() and "debug" not in title.lower():
            continue
        screen = ""
        flag = desk.try_pin(node, "bPrintToScreen", True)
        if flag is not None:
            screen = " screen=" + str(flag.get_pin_value())
        lines.append(name + " | " + title + screen + (" | " + "; ".join(pin_hits) if pin_hits else ""))
open(LOG, "w", encoding="utf-8").write("\n".join(lines) if lines else "none")
print("hits " + str(len(lines)))
