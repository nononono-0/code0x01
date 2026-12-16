import unreal

wanted = ("Desk", "DeskClock", "ClockBody", "Lamp", "Monitor", "Chair", "Tape", "Vhs", "TvStand")
for actor in unreal.EditorLevelLibrary.get_all_level_actors():
    label = actor.get_actor_label()
    if label in wanted or "Clock" in label or "Desk" in label:
        loc = actor.get_actor_location()
        rot = actor.get_actor_rotation()
        unreal.log("{0} ({1:.0f},{2:.0f},{3:.0f}) yaw {4:.0f} class {5}".format(
            label, loc.x, loc.y, loc.z, rot.yaw, actor.get_class().get_name()
        ))
