import unreal

LOG = r"c:\cursor\code0x01\game\Saved\photo15.log"
NAMES = ("Poster", "Calendar", "Panel", "Cds", "Alarm", "Books", "Meter", "Frame")
lines = []
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for actor in sub.get_all_level_actors():
    label = actor.get_actor_label()
    if label not in NAMES:
        continue
    loc = actor.get_actor_location()
    comp = actor.static_mesh_component
    mesh = comp.static_mesh
    body = mesh.get_editor_property("body_setup")
    agg = body.get_editor_property("agg_geom")
    boxes = len(list(agg.get_editor_property("box_elems")))
    convex = len(list(agg.get_editor_property("convex_elems")))
    spheres = len(list(agg.get_editor_property("sphere_elems")))
    flag = str(body.get_editor_property("collision_trace_flag"))
    photo = "none"
    for child in actor.get_components_by_class(unreal.ActorComponent):
        name = child.get_class().get_name()
        if "Photo" in name or "Target" in name:
            photo = name + "=" + str(child.get_editor_property("TargetId"))
    bounds = mesh.get_bounds()
    lines.append(
        "{0} loc {1:.1f} {2:.1f} {3:.1f} col {4} flag {5} box {6} convex {7} sphere {8} ext {9:.1f} {10:.1f} {11:.1f} {12}".format(
            label, loc.x, loc.y, loc.z, comp.get_collision_enabled(), flag,
            boxes, convex, spheres, bounds.box_extent.x, bounds.box_extent.y, bounds.box_extent.z, photo,
        )
    )
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
