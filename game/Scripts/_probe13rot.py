import unreal
LIB = unreal.BlueprintEditorLibrary
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
for label, struct in (
    ("load", unreal.load_object(None, "/Script/CoreUObject.Rotator")),
    ("static", unreal.Rotator.static_struct()),
):
    print(label, struct)
    kind = LIB.get_struct_type(struct)
    name = "PoseProbe" + label
    if name not in [str(item) for item in LIB.list_member_variable_names(bp)]:
        print("add", LIB.add_member_variable(bp, name, kind))
    LIB.change_member_variable_type(bp, "HomeRotation", kind)
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CloseSheet")
for name in ("PoseProbeload", "PoseProbestatic", "HomeRotation"):
    node = editor.add_get_member_variable_node(name)
    if node is None:
        print(name, "NO NODE")
        continue
    print(name, " ".join(node.list_output_pins()[0].get_pin_type_as_json_schema().split())[:220])
    editor.remove_nodes([node])
