import unreal

LOG = r"c:\cursor\code0x01\game\Saved\hide_retired_sil.log"
LINES = []


def log(text):
    LINES.append(str(text))


def main():
    for actor in unreal.EditorLevelLibrary.get_all_level_actors():
        label = actor.get_actor_label()
        if label not in ("Silhouette_Head", "Silhouette_Torso"):
            continue
        actor.set_actor_hidden_in_game(True)
        actor.set_actor_enable_collision(False)
        log("hid " + label)
    saved = unreal.EditorLevelLibrary.save_current_level()
    log("saved " + str(saved))
    bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SilApply")
    for node in editor.list_all_nodes():
        title = str(node.get_node_title())
        if title not in ("Ответвление", "Set Actor Hidden In Game", "For Each Loop"):
            continue
        for pin in node.list_output_pins():
            targets = [
                str(other.get_owning_node().get_node_title()) + "." + str(other.get_pin_name())
                for other in pin.list_connected_pins()
            ]
            if targets:
                log(title + " " + str(pin.get_pin_name()) + " -> " + ", ".join(targets))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
