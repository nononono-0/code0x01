import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_sil_review2.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LINES = []


def log(text):
    LINES.append(str(text))


def dump_in(node):
    log(str(node.get_node_title()) + " " + str(node.get_name()))
    for pin in node.list_input_pins():
        linked = []
        for other in pin.list_connected_pins():
            linked.append(str(other.get_owning_node().get_node_title()) + "." + str(other.get_pin_name()))
        value = str(pin.get_pin_value())
        if linked or value not in ("", "0", "0.0", "false"):
            log("  " + str(pin.get_pin_name()) + " =" + value + " <- " + ",".join(linked))


def main():
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    night = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "TickNight")
    log("## elapsed")
    for node in night.list_all_nodes():
        if "Elapsed" in str(node.get_node_title()) or "NightStart" in str(node.get_node_title()):
            dump_in(node)
    log("## apply class")
    apply = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SilApply")
    for node in apply.list_all_nodes():
        title = str(node.get_node_title())
        if "Component" in title or "Hidden" in title or "Collision" in title or "Target" in title:
            dump_in(node)
    log("## level targets")
    try:
        actors = unreal.EditorLevelLibrary.get_all_level_actors()
    except Exception as error:
        actors = []
        log("actors failed " + str(error))
    for actor in actors:
        name = actor.get_name()
        label = ""
        try:
            label = actor.get_actor_label()
        except Exception:
            pass
        blob = name + " " + label
        if "ilhou" not in blob.lower() and "Sil" not in blob and "фигур" not in blob.lower():
            comps = actor.get_components_by_class(unreal.ActorComponent)
            hit = False
            for comp in comps:
                if comp.get_class().get_name().startswith("BP_PhotoTarget") or "PhotoTarget" in comp.get_class().get_name():
                    hit = True
                    break
            if not hit:
                continue
        log("ACTOR " + blob + " class " + actor.get_class().get_name())
        log("  hidden " + str(actor.is_hidden_ed()) + " collision " + str(actor.get_editor_property("b_actor_enable_collision") if False else ""))
        try:
            log("  enable_collision " + str(actor.get_editor_property("bActorEnableCollision")))
        except Exception as error:
            log("  collision prop " + str(error).splitlines()[0])
        for comp in actor.get_components_by_class(unreal.ActorComponent):
            cname = comp.get_class().get_name()
            if "Photo" in cname or "StaticMesh" in cname:
                log("  comp " + cname + " " + comp.get_name())
                for prop in ("target_id", "TargetId"):
                    try:
                        log("    " + prop + " " + str(comp.get_editor_property(prop)))
                    except Exception:
                        pass
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
