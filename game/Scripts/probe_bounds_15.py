import unreal

LOG = r"c:\cursor\code0x01\game\Saved\bounds15.log"
NAMES = (
    "Alarm", "Nightstand", "Phone", "Books", "Cds", "Tape", "Vhs", "Tv", "TvStand",
    "Shelf", "Frame", "Calendar", "Poster", "Panel", "Door", "Meter", "Fridge",
    "WallClock", "Desk", "Monitor", "Mirror",
)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lines = []
for actor in sub.get_all_level_actors():
    label = actor.get_actor_label()
    if label not in NAMES:
        continue
    origin, extent = actor.get_actor_bounds(False)
    loc = actor.get_actor_location()
    rot = actor.get_actor_rotation()
    lines.append(
        "{0} loc {1:.1f} {2:.1f} {3:.1f} yaw {4:.0f} | bounds {5:.1f} {6:.1f} {7:.1f} ext {8:.1f} {9:.1f} {10:.1f}".format(
            label, loc.x, loc.y, loc.z, rot.yaw,
            origin.x, origin.y, origin.z, extent.x, extent.y, extent.z,
        )
    )
lines.sort()
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
