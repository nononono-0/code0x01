import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe15d.log"
lines = []
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")

def pin_text(pin):
    try:
        return str(pin.get_pin_value())
    except Exception:
        return ""

for name in ("CollapseAfters", "UpdateStage", "ApplyError", "SetupTermExtras"):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
    lines.append("==== " + name)
    for node in editor.list_all_nodes():
        bits = []
        for pin in node.list_input_pins():
            text = pin_text(pin)
            if text and text not in ("0", "0.0", "false", "true"):
                bits.append("{0}={1}".format(pin.get_pin_name(), text[:120]))
        lines.append(str(node.get_node_title()) + (" :: " + " | ".join(bits) if bits else ""))

registry = unreal.AssetRegistryHelpers.get_asset_registry()
assets = registry.get_assets_by_path("/Game/UI", recursive=True)
for asset in assets:
    name = str(asset.asset_name)
    if "Term" in name or "After" in name or "Boot" in name or "About" in name:
        lines.append("asset " + str(asset.package_name))

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("ok", len(lines))
