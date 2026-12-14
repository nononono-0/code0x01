import unreal
for path in ("/Game/UI/WBP_DeskTabs", "/Game/UI/WBP_Desktop", "/Game/UI/WBP_PhotoPanel"):
    bp = unreal.EditorAssetLibrary.load_asset(path)
    names = [str(n) for n in bp.list_member_variable_names() if not str(n).startswith("/Script")]
    print(path, names)
