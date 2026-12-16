import unreal

LOG = r"c:\cursor\code0x01\game\Saved\trace15.log"
world = unreal.EditorLevelLibrary.get_editor_world()
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actor = None
for item in sub.get_all_level_actors():
    if item.get_actor_label() == "Cds":
        actor = item
        break
loc = actor.get_actor_location()
origin, extent = actor.get_actor_bounds(False)
start = unreal.Vector(origin.x + 80.0, origin.y, origin.z)
hit = unreal.SystemLibrary.line_trace_single(
    world, start, origin, unreal.TraceTypeQuery.ECC_VISIBILITY,
    False, [], unreal.DrawDebugTrace.NONE, True,
)
name = "miss"
if hit is not None:
    data = hit.to_dict()
    who = data.get("actor") or data.get("hit_actor")
    name = who.get_actor_label() if who is not None else "empty"
open(LOG, "w", encoding="utf-8").write(
    "cds loc {0:.1f} {1:.1f} {2:.1f} center {3:.1f} {4:.1f} {5:.1f} hit {6}\n".format(
        loc.x, loc.y, loc.z, origin.x, origin.y, origin.z, name
    )
)
print("ok")
