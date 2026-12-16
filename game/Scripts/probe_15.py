import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe15.log"
LIB = unreal.BlueprintEditorLibrary
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
lines = ["graphs: " + ", ".join(str(n) for n in LIB.list_graph_names(bp))]
keys = ("/5", "Точка 4", "Точка 5", "5 опор", "Пять кодов", "kettle", "silhouette", "LastIndex")

def pin_text(pin):
    try:
        return str(pin.get_pin_value())
    except Exception:
        return ""

for name in LIB.list_graph_names(bp):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
    hits = []
    for node in editor.list_all_nodes():
        title = str(node.get_node_title())
        for pin in list(node.list_input_pins()) + list(node.list_output_pins()):
            text = pin_text(pin)
            if not text or text in ("0", "0.0", "false", "true", ""):
                continue
            if any(key in text for key in keys) or text in ("4", "5", "8", "9"):
                hits.append("{0} | {1} | {2}={3}".format(node.get_name(), title, pin.get_pin_name(), text))
    if hits:
        lines.append("==== " + str(name))
        lines.extend(hits)

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("lines", len(lines))
