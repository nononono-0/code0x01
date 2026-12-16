import unreal

LOG = r"c:\cursor\code0x01\game\Saved\clock15.log"
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actor = None
for item in sub.get_all_level_actors():
    if item.get_actor_label() == "WallClock":
        actor = item
        break
if actor is None:
    raise RuntimeError("WallClock missing")
actor.set_actor_location(unreal.Vector(415.0, 326.0, 175.0), False, True)
actor.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0), False)
unreal.EditorLevelLibrary.save_current_level()
origin, extent = actor.get_actor_bounds(False)
loc = actor.get_actor_location()
open(LOG, "w", encoding="utf-8").write(
    "WallClock loc {0:.1f} {1:.1f} {2:.1f} | z {3:.1f}..{4:.1f}\n".format(
        loc.x, loc.y, loc.z, origin.z - extent.z, origin.z + extent.z
    )
)
