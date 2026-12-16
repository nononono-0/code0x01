import unreal

LOG = r"c:\cursor\code0x01\game\Saved\clocknow.log"
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.EditorLevelLibrary.get_editor_world()
lines = []
for actor in sub.get_all_level_actors():
    if actor.get_actor_label() != "WallClock":
        continue
    loc = actor.get_actor_location()
    origin, extent = actor.get_actor_bounds(False)
    rot = actor.get_actor_rotation()
    start = unreal.Vector(origin.x, origin.y - 80.0, origin.z)
    hit = unreal.SystemLibrary.line_trace_single(
        world, start, origin, unreal.TraceTypeQuery.ECC_VISIBILITY,
        False, [], unreal.DrawDebugTrace.NONE, True,
    )
    name = "miss"
    if hit is not None:
        data = hit.to_dict()
        who = data.get("actor") or data.get("hit_actor")
        name = who.get_actor_label() if who is not None else "empty"
    mesh = actor.static_mesh_component.static_mesh.get_bounds().origin
    lines.append(
        "loc {0:.2f} {1:.2f} {2:.2f} yaw {3:.0f} center {4:.2f} {5:.2f} {6:.2f} ext {7:.2f} {8:.2f} {9:.2f} mesh {10:.2f} {11:.2f} {12:.2f} hit {13}".format(
            loc.x, loc.y, loc.z, rot.yaw,
            origin.x, origin.y, origin.z, extent.x, extent.y, extent.z,
            mesh.x, mesh.y, mesh.z, name,
        )
    )
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
