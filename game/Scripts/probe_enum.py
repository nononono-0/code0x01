import traceback
import unreal

LOG = r"c:\cursor\code0x01\game\Saved\enum15.log"
lines = []
try:
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = None
    for item in actors.get_all_level_actors():
        if item.get_actor_label() == "WallClock":
            actor = item
            break
    data = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = list(data.k2_gather_subobject_data_for_instance(actor))
    target = unreal.EditorAssetLibrary.load_blueprint_class("/Game/FirstPerson/Blueprints/BP_PhotoTarget")
    params = unreal.AddNewSubobjectParams()
    params.set_editor_property("parent_handle", handles[0])
    params.set_editor_property("new_class", target)
    params.set_editor_property("blueprint_context", None)
    added = data.add_new_subobject(params)
    lines.append("added " + str(added)[:400])
    comp = actor.get_component_by_class(target)
    lines.append("comp " + str(comp))
    if comp is not None:
        comp.set_editor_property("TargetId", "clock")
        lines.append("id " + str(comp.get_editor_property("TargetId")))
except Exception:
    lines.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
