import unreal

LOG = r"c:\cursor\code0x01\game\Saved\clock15.log"
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lines = []
for actor in sub.get_all_level_actors():
    label = actor.get_actor_label()
    if label not in ("WallClock", "Monitor", "Desk", "Ceiling", "Lamp") and not label.startswith("Wall_"):
        continue
    origin, extent = actor.get_actor_bounds(False)
    loc = actor.get_actor_location()
    lines.append(
        "{0} loc {1:.1f} {2:.1f} {3:.1f} | z {4:.1f}..{5:.1f}".format(
            label, loc.x, loc.y, loc.z, origin.z - extent.z, origin.z + extent.z
        )
    )
lines.sort()
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
