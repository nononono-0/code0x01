import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_sil_meshes.log"
LINES = []


def log(text):
    LINES.append(str(text))


def main():
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    for actor in actors:
        try:
            label = actor.get_actor_label()
        except Exception:
            label = ""
        if "Silhouette" not in label and "silhou" not in label.lower():
            continue
        parent = actor.get_attach_parent_actor()
        parent_name = parent.get_actor_label() if parent is not None else ""
        loc = actor.get_actor_location()
        log(
            "{0} class={1} parent={2} loc=({3:.0f},{4:.0f},{5:.0f})".format(
                label, actor.get_class().get_name(), parent_name, loc.x, loc.y, loc.z
            )
        )
        for comp in actor.get_components_by_class(unreal.ActorComponent):
            extra = comp.get_class().get_name()
            mesh = ""
            if isinstance(comp, unreal.StaticMeshComponent):
                static = comp.get_editor_property("static_mesh")
                mesh = static.get_name() if static is not None else "none"
                try:
                    extra += " collision=" + str(comp.get_collision_enabled())
                except Exception as error:
                    extra += " collision? " + str(error).splitlines()[0]
                extra += " mesh=" + mesh
                extra += " hidden=" + str(comp.get_editor_property("b_hidden_in_game") if False else "")
                try:
                    extra += " game_hidden=" + str(comp.get_editor_property("bHiddenInGame"))
                except Exception:
                    pass
            if "Photo" in comp.get_class().get_name() or isinstance(comp, unreal.StaticMeshComponent):
                log("  " + comp.get_name() + " " + extra)
        children = actor.get_attached_actors()
        if children:
            log("  children " + ",".join(child.get_actor_label() for child in children))
    with open(LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


main()
