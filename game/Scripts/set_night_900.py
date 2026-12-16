import unreal

LOG = r"c:\cursor\code0x01\game\Saved\night900.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
bp = unreal.EditorAssetLibrary.load_asset(CHAR)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())
before = cdo.get_editor_property("NightLengthSeconds")
cdo.set_editor_property("NightLengthSeconds", 900.0)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())
after = cdo.get_editor_property("NightLengthSeconds")
unreal.EditorAssetLibrary.save_loaded_asset(bp)
lines = ["cdo {0} -> {1}".format(before, after)]
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
changed = False
for actor in sub.get_all_level_actors():
    if actor.get_class().get_name() != "BP_FirstPersonCharacter_C":
        continue
    old = actor.get_editor_property("NightLengthSeconds")
    actor.set_editor_property("NightLengthSeconds", 900.0)
    lines.append("actor {0} {1} -> {2}".format(actor.get_actor_label(), old, actor.get_editor_property("NightLengthSeconds")))
    changed = True
if changed:
    unreal.EditorLevelLibrary.save_current_level()
    lines.append("level saved")
else:
    lines.append("no placed character")
open(LOG, "w", encoding="utf-8").write("\n".join(lines))
