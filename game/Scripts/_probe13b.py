import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe13b.log"
LIB = unreal.BlueprintEditorLibrary
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
lines = []

def dump(graph_name):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph_name)
    lines.append("==== " + graph_name)
    for node in editor.list_all_nodes():
        lines.append(node.get_name() + " | " + str(node.get_node_title()))
        then = node.find_then_pin()
        if then.is_valid() and then.list_connected_pins():
            nxt = then.list_connected_pins()[0].get_owning_node()
            lines.append("    then -> " + nxt.get_name() + " " + str(nxt.get_node_title()))
        exe = node.find_execute_pin()
        if exe.is_valid():
            for pin in exe.list_connected_pins():
                own = pin.get_owning_node()
                lines.append("    from " + own.get_name() + ":" + str(pin.get_pin_name()))

for name in ("PollDesk", "NightWin", "NightDefeat", "Aim", "EventGraph"):
    dump(name)

# SetupNight timer calls only
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SetupNight")
lines.append("==== SetupNight timers")
for node in editor.list_all_nodes():
    title = str(node.get_node_title())
    if any(k in title for k in ("Timer", "Set Timer", "BuildDeck", "Generate", "bNight", "NightStart", "DrawDigits")):
        lines.append(node.get_name() + " | " + title)

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("lines", len(lines))
