import unreal
paths = [
    "/Script/UMG.UserWidget:GetWidgetFromName",
    "/Script/UMG.UserWidget:GetWidgetFromName",
    "/Script/UMG.WidgetTree:FindWidget",
    "/Script/UMG.UserWidget:GetRootWidget",
    "/Script/UMG.WidgetBlueprintLibrary:GetAllWidgetsOfClass",
]
for path in paths:
    found = unreal.find_object(None, path)
    if found is None:
        found = unreal.load_object(None, path)
    print(path, "->", found)
