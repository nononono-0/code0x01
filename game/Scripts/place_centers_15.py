import importlib
import os
import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_stages_15 as job

importlib.reload(job)
job.LINES.clear()

SPOTS = {
    "Poster": ("Poster", -90.0, (125.0, 585.7, 149.0)),
    "Calendar": ("Calendar", 0.0, (2.5, 440.0, 160.0)),
    "Panel": ("Panel", 0.0, (2.7, 370.0, 138.0)),
    "Cds": ("Cds", 0.0, (50.0, 150.0, 39.1)),
}
material = unreal.EditorAssetLibrary.load_asset(job.MATERIAL_PATH)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
found = {}
for actor in sub.get_all_level_actors():
    found[actor.get_actor_label()] = actor
for label, (mesh_name, yaw, loc) in SPOTS.items():
    mesh = job.import_one(os.path.join(job.FBX_DIR, mesh_name + ".fbx"), mesh_name)
    job.prepare_mesh(mesh, material)
    actor = found[label]
    actor.set_actor_location(unreal.Vector(loc[0], loc[1], loc[2]), False, True)
    actor.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)
    comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_material(0, material)
    job.trace_only(comp)
    origin = mesh.get_bounds().origin
    world, extent = actor.get_actor_bounds(False)
    job.log(
        "{0} pivot {1:.1f} {2:.1f} {3:.1f} world {4:.1f} {5:.1f} {6:.1f}".format(
            label, origin.x, origin.y, origin.z, world.x, world.y, world.z
        )
    )
unreal.EditorLevelLibrary.save_current_level()
job.log("centers saved")
job.flush()
