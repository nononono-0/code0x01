import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_PhotoPanel")
names = [str(n) for n in bp.list_member_variable_names()]
for name in names:
    if not name.startswith("/Script"):
        print(name)
print("---")
print([str(n) for n in unreal.BlueprintEditorLibrary.list_graph_names(bp)])
