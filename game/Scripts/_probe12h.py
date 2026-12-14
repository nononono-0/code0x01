import unreal
for path in ("/Game/UI/WBP_PhotoPanel", "/Game/UI/WBP_Terminal"):
    bp = unreal.EditorAssetLibrary.load_asset(path)
    print(path, [str(n) for n in unreal.BlueprintEditorLibrary.list_graph_names(bp)])
