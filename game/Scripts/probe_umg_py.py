import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe_umg.log"
lines = []


def writeln(msg):
    lines.append(str(msg))
    print(msg)


unreal.load_module("UMGEditor")
for path in (
    "/Script/UMGEditor.UMGEditorProjectSettings",
    "/Script/UMGEditor.WidgetEditingProjectSettings",
):
    cls = unreal.load_class(None, path)
    writeln(path + " " + str(cls))
    if cls is None:
        continue
    obj = unreal.get_default_object(cls)
    for name in sorted(dir(obj)):
        low = name.lower()
        if "root" in low or "default" in low:
            writeln("  attr " + name)
            for prop in (name, name[:1].lower() + name[1:]):
                try:
                    writeln("    read " + prop + " = " + str(obj.get_editor_property(prop)))
                except Exception as error:
                    writeln("    read fail " + prop + " " + str(error))

if unreal.EditorAssetLibrary.does_asset_exist("/Game/UI/WBP_DeskStub"):
    wtree = unreal.find_object(None, "/Game/UI/WBP_DeskStub.WBP_DeskStub:WidgetTree")
    writeln("wtree " + str(wtree))
    for name in sorted(dir(wtree)):
        low = name.lower()
        if "root" in low or "all" in low or "widget" in low:
            writeln(" tree " + name)
            for prop in (name,):
                try:
                    writeln("   val " + str(wtree.get_editor_property(prop)))
                except Exception as error:
                    writeln("   fail " + str(error))

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))