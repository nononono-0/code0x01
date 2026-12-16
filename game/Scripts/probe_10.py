import unreal

wanted = {
    "Vhs", "Tape", "Radio", "Frame", "Phone", "Kettle", "Mug", "Mirror",
    "Silhouette", "Silhouette_Body", "Silhouette_Torso", "Silhouette_Head",
    "Tv", "TvStand", "Sofa", "Sofa_Back", "Shelf", "Nightstand", "Desk", "Chair",
    "Monitor", "MonitorScreen", "PcCase", "Lamp", "KitchenCounter", "Stove",
    "Fridge", "KitchenTable", "Door", "BathroomDoor", "StreetLamp", "StreetLamp_Head",
    "Facade", "Sill_Room", "Sill_Kitchen", "Mullion_Room", "Mullion_Kitchen",
    "Playground_Slide", "Playground_Bench", "Playground_Carousel", "Clock",
}
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lines = []
for actor in sub.get_all_level_actors():
    label = actor.get_actor_label()
    if label not in wanted and not label.startswith("FacadeWin"):
        continue
    loc = actor.get_actor_location()
    scale = actor.get_actor_scale3d()
    comps = []
    mesh_name = ""
    profile = ""
    if isinstance(actor, unreal.StaticMeshActor):
        comp = actor.static_mesh_component
        mesh = comp.get_editor_property("static_mesh")
        mesh_name = mesh.get_name() if mesh else "none"
        profile = str(comp.get_collision_profile_name())
    for comp in actor.get_components_by_class(unreal.ActorComponent):
        cname = comp.get_class().get_name()
        if "Photo" in cname or "Target" in cname:
            tid = ""
            try:
                tid = comp.get_editor_property("TargetId")
            except Exception:
                tid = "?"
            comps.append(cname + "=" + str(tid))
    lines.append(
        "{0} | {1:.0f},{2:.0f},{3:.0f} | {4:.2f},{5:.2f},{6:.2f} | {7} | {8} | {9}".format(
            label, loc.x, loc.y, loc.z, scale.x, scale.y, scale.z, mesh_name, profile, ",".join(comps)
        )
    )
lines.sort()
unreal.log("PROBE10 count " + str(len(lines)))
for line in lines:
    unreal.log("PROBE10 " + line)
print("\n".join(lines))
