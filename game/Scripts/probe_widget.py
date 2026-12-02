import unreal

OUT = r"c:\cursor\code0x01\game\Saved\probe_widget.log"
lines = []
LIB = unreal.BlueprintEditorLibrary
w = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_DeskStub")
tree = unreal.load_object(None, "/Game/UI/WBP_DeskStub.WBP_DeskStub:WidgetTree")
for name in ("TerminalText", "HintText"):
    try:
        lines.append("remove {0}: {1}".format(name, LIB.remove_member_variable(w, name)))
    except Exception as e:
        lines.append("remove err " + str(e))
world = unreal.EditorLevelLibrary.get_editor_world()
for cmd in ("Set TextBlock bIsVariable true",):
    try:
        res = unreal.SystemLibrary.execute_console_command(world, cmd)
        lines.append("cmd {0} -> {1}".format(cmd, res))
    except Exception as e:
        lines.append("cmd err " + str(e))
for obj in unreal.ObjectIterator(unreal.TextBlock):
    if obj.get_outer() == tree:
        try:
            lines.append("{0} isvar via editor prop: {1}".format(obj.get_name(), obj.get_editor_property("is_variable")))
        except Exception as e:
            lines.append("{0} read err {1}".format(obj.get_name(), e))
lines.append("compile " + str(LIB.compile_blueprint(w)))
names = [str(n) for n in LIB.list_member_variable_names(w)]
lines.append("vars " + ", ".join(n for n in names if "/Script" not in n))
with open(OUT, "w", encoding="utf-8") as h:
    h.write("\n".join(lines))
