import os
import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_stages_15 as job

LOG = r"c:\cursor\code0x01\game\Saved\clocknow.log"
material = unreal.EditorAssetLibrary.load_asset(job.MATERIAL_PATH)
mesh = job.import_one(os.path.join(job.FBX_DIR, "WallClock.fbx"), "WallClock")
job.prepare_mesh(mesh, material)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actor = None
for item in sub.get_all_level_actors():
    if item.get_actor_label() == "WallClock":
        actor = item
        break
if actor is None:
    raise RuntimeError("WallClock missing")
actor.set_actor_location(unreal.Vector(415.0, 324.9, 191.0), False, True)
actor.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0), False)
comp = actor.static_mesh_component
comp.set_static_mesh(mesh)
comp.set_material(0, material)
job.trace_only(comp)
world = unreal.EditorLevelLibrary.get_editor_world()
loc = actor.get_actor_location()
start = unreal.Vector(loc.x, loc.y - 80.0, loc.z)
hit = unreal.SystemLibrary.line_trace_single(
    world, start, loc, unreal.TraceTypeQuery.ECC_VISIBILITY,
    False, [], unreal.DrawDebugTrace.NONE, True,
)
name = "miss"
if hit is not None:
    data = hit.to_dict()
    who = data.get("actor") or data.get("hit_actor")
    name = who.get_actor_label() if who is not None else "empty"
pivot = mesh.get_bounds().origin
unreal.EditorLevelLibrary.save_current_level()
open(LOG, "w", encoding="utf-8").write(
    "loc {0:.2f} {1:.2f} {2:.2f} pivot {3:.2f} {4:.2f} {5:.2f} hit {6}\n".format(
        loc.x, loc.y, loc.z, pivot.x, pivot.y, pivot.z, name
    )
)
