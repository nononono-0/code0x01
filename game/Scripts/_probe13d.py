import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe13d.log"
lines = []
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SetupNight")
for node in editor.list_all_nodes():
    title = str(node.get_node_title())
    if "Timer" in title:
        lines.append(node.get_name() + " " + title)
        for pin in node.list_input_pins():
            lines.append("  {0} = {1!r}".format(pin.get_pin_name(), pin.get_default_as_string() if hasattr(pin, "get_default_as_string") else pin.get_pin_value() if hasattr(pin, "get_pin_value") else "?"))

editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "TickNight")
lines.append("==== TickNight first 15")
pin = editor.find_graph_entry_pin()
guard = 0
while pin and pin.is_valid() and guard < 15:
    nxts = pin.list_connected_pins()
    if not nxts:
        break
    node = nxts[0].get_owning_node()
    lines.append(str(node.get_node_title()))
    pin = node.find_then_pin()
    guard += 1

w = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_NightWin")
lines.append("events " + str(list(unreal.BlueprintEditorLibrary.list_overridable_events(w))[:40] if hasattr(unreal.BlueprintEditorLibrary, "list_overridable_events") else "no list"))
lines.append("lib " + ", ".join(x for x in dir(unreal.BlueprintEditorLibrary) if "event" in x.lower() or "override" in x.lower()))

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("ok")
