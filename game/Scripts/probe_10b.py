import unreal

skip_prefix = ("FacadeWin",)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lines = []
for actor in sub.get_all_level_actors():
    label = actor.get_actor_label()
    if label.startswith(skip_prefix):
        continue
    if not isinstance(actor, unreal.StaticMeshActor) and label not in ("Silhouette", "Window", "KitchenWindow"):
        continue
    mesh = actor.static_mesh_component.get_editor_property("static_mesh") if isinstance(actor, unreal.StaticMeshActor) else None
    mesh_name = mesh.get_name() if mesh else actor.get_class().get_name()
    if mesh_name not in ("Cube", "Cylinder") and label not in ("Silhouette", "Window", "KitchenWindow"):
        continue
    loc = actor.get_actor_location()
    scale = actor.get_actor_scale3d()
    profile = ""
    tid = ""
    if isinstance(actor, unreal.StaticMeshActor):
        profile = str(actor.static_mesh_component.get_collision_profile_name())
    for comp in actor.get_components_by_class(unreal.ActorComponent):
        if "Photo" in comp.get_class().get_name():
            tid = str(comp.get_editor_property("TargetId"))
    lines.append("{0}|{1:.1f},{2:.1f},{3:.1f}|{4}|{5}".format(label, loc.x, loc.y, loc.z, profile, tid))
text = "\n".join(sorted(lines))
handle = open(r"c:\cursor\code0x01\game\Saved\probe10b.txt", "w", encoding="utf-8")
handle.write(text)
handle.close()
unreal.log("PROBE10B wrote " + str(len(lines)))
