import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_sil_bounds.log"
LINES = []


def log(text):
    LINES.append(str(text))


def main():
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    for actor in actors:
        label = actor.get_actor_label()
        if "Silhouette" not in label:
            continue
        origin, extent = actor.get_actor_bounds(False)
        log(
            "{0} origin=({1:.0f},{2:.0f},{3:.0f}) extent=({4:.0f},{5:.0f},{6:.0f})".format(
                label, origin.x, origin.y, origin.z, extent.x, extent.y, extent.z
            )
        )
        for comp in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh = comp.get_editor_property("static_mesh")
            if mesh is None:
                continue
            box = mesh.get_bounds()
            log(
                "  mesh {0} box extent ({1:.0f},{2:.0f},{3:.0f}) collision {4}".format(
                    mesh.get_name(),
                    box.box_extent.x,
                    box.box_extent.y,
                    box.box_extent.z,
                    comp.get_collision_enabled(),
                )
            )
            try:
                profile = comp.get_collision_profile_name()
                log("  profile " + str(profile))
            except Exception as error:
                log("  profile " + str(error).splitlines()[0])
    bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
    night = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "TickNight")
    for node in night.list_all_nodes():
        title = str(node.get_node_title())
        if "float" in title.lower() or "Elapsed" in title or "Time" in title or "Night" in title:
            bits = []
            for pin in node.list_input_pins():
                linked = [str(other.get_owning_node().get_node_title()) for other in pin.list_connected_pins()]
                value = str(pin.get_pin_value())
                if linked or value not in ("", "0", "0.0", "false"):
                    bits.append(str(pin.get_pin_name()) + "=" + value + "<-" + ",".join(linked))
            if bits or "Elapsed" in title:
                log("NIGHT " + title + " | " + "; ".join(bits))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
