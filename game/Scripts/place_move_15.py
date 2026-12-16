import sys
import traceback

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_stages_15 as job

LOG = r"c:\cursor\code0x01\game\Saved\move15.log"
NAMES = (
    "Alarm", "Nightstand", "Phone", "Books", "Cds", "Tape", "Tv", "TvStand",
    "Shelf", "Frame", "Calendar", "Poster", "Panel", "Door", "Meter", "Fridge",
    "WallClock", "Monitor", "Mirror",
)


def dump():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    lines = list(job.LINES)
    for actor in sub.get_all_level_actors():
        label = actor.get_actor_label()
        if label not in NAMES:
            continue
        origin, extent = actor.get_actor_bounds(False)
        loc = actor.get_actor_location()
        lines.append(
            "{0} loc {1:.1f} {2:.1f} {3:.1f} yaw {4:.0f} | {5:.1f}..{6:.1f}  {7:.1f}..{8:.1f}  {9:.1f}..{10:.1f}".format(
                label, loc.x, loc.y, loc.z, actor.get_actor_rotation().yaw,
                origin.x - extent.x, origin.x + extent.x,
                origin.y - extent.y, origin.y + extent.y,
                origin.z - extent.z, origin.z + extent.z,
            )
        )
    open(LOG, "w", encoding="utf-8").write("\n".join(lines))


try:
    job.import_cards()
    job.place_targets()
    job.flush()
    dump()
except Exception:
    job.LINES.append(traceback.format_exc())
    job.flush()
    dump()
    raise
