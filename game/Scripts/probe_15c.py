import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe15c.log"
cls = unreal.EditorAssetLibrary.load_blueprint_class(
    "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
)
cdo = unreal.get_default_object(cls)
lines = []
for name in ("ClueIds", "ClueCodes", "ClueBright", "ClueContrast", "ClueCards"):
    value = cdo.get_editor_property(name)
    lines.append("== " + name + " " + str(len(value)))
    for item in value:
        lines.append("  " + str(item))

bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "GenerateCodes")
lines.append("== GenerateCodes chain")
for node in editor.list_all_nodes():
    then = node.find_then_pin()
    nxt = ""
    if then.is_valid() and then.list_connected_pins():
        nxt = " -> " + str(then.list_connected_pins()[0].get_owning_node().get_node_title())
    lines.append(str(node.get_node_title()) + nxt)

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("ok")
