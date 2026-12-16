import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe15b.log"
LIB = unreal.BlueprintEditorLibrary
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
lines = []

def pin_text(pin):
    try:
        return str(pin.get_pin_value())
    except Exception:
        return ""

for name in ("GenerateCodes", "CommitCode", "TryCapture", "UpdateStage", "BuildDeck", "NightDefeat", "TickNight", "RefreshArchive"):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
    lines.append("==== " + name)
    for node in editor.list_all_nodes():
        bits = []
        for pin in node.list_input_pins():
            text = pin_text(pin)
            if text and text not in ("0", "0.0", "false"):
                bits.append("{0}={1}".format(pin.get_pin_name(), text[:80]))
        if bits:
            lines.append(str(node.get_node_title()) + " :: " + " | ".join(bits))

lines.append("==== members")
for name in LIB.list_member_variable_names(bp):
    lines.append(str(name))

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("ok", len(lines))
