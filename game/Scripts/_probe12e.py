import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
names = [str(n) for n in bp.list_member_variable_names()]
keep = ("Stage", "Error", "Clock", "Photo", "Hint", "Tab", "False", "Shown", "Deck", "Win", "Time", "Night", "Code", "Slider", "Bright", "Contrast", "Exposure", "Desk", "Term", "Log")
for name in names:
    if any(k.lower() in name.lower() for k in keep):
        print(name)
print("---COUNT", len(names))
