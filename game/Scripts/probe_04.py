import unreal

OUT = r"c:\cursor\code0x01\game\Saved\probe04.log"
lines = []
subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for actor in subsystem.get_all_level_actors():
    label = actor.get_actor_label()
    low = label.lower()
    if any(key in low for key in ("radio", "playerstart", "desk", "monitor", "chair", "terminal")):
        lines.append("{0} {1} loc={2} rot={3}".format(
            label, actor.get_class().get_name(), actor.get_actor_location(), actor.get_actor_rotation()))
with open(OUT, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")
