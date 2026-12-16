import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG = r"c:\cursor\code0x01\game\Saved\capture15.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
bp = unreal.EditorAssetLibrary.load_asset(CHAR)
lines = []
for graph in ("TryCapture", "CommitCode", "ResetNight", "BuildDeck", "GenerateCodes"):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    lines.append("== " + graph)
    for node in desk.all_nodes(editor):
        title = str(node.get_node_title())
        extra = []
        for pin in node.list_input_pins():
            try:
                value = str(pin.get_pin_value())
            except Exception:
                value = ""
            if value and value not in ("0", "0.0", "false", "None", "Hello"):
                if len(value) < 60:
                    extra.append(str(pin.get_pin_name()) + "=" + value)
        lines.append(title + ((" | " + "; ".join(extra[:6])) if extra else ""))
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("lines " + str(len(lines)))
