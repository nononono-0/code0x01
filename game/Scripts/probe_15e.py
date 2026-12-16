import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe15e.log"
lines = []
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")

def pin_text(pin):
    try:
        return str(pin.get_pin_value())
    except Exception:
        return ""

for name in unreal.BlueprintEditorLibrary.list_graph_names(bp):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
    for node in editor.list_all_nodes():
        title = str(node.get_node_title())
        for pin in node.list_input_pins():
            text = pin_text(pin)
            if "ЭТАП" in text or "/5" in text or "Точка" in text or "опорн" in text or "Пять" in text:
                lines.append("{0} | {1} | {2}={3}".format(name, title, pin.get_pin_name(), text.replace("\n", " | ")))

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("ok", len(lines))
