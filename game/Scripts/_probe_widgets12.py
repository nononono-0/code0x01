import unreal

bad = []
for name in ["WBP_G%d%d" % (c, r) for c in range(4) for r in range(10)] + ["WBP_G0U", "WBP_G1U", "WBP_G2U", "WBP_G3U",
        "WBP_TermHintVhs", "WBP_TermHintFrame", "WBP_TermHintKettle", "WBP_TermHintFinal", "WBP_TermBlank",
        "WBP_TermAfter1", "WBP_TermAfter2", "WBP_TermAfter3", "WBP_TermAfter4", "WBP_PhotoPanel", "WBP_DeskTabs",
        "WBP_Terminal", "WBP_DeskStub", "WBP_DeskHint", "WBP_Desktop"]:
    path = "/Game/UI/" + name
    asset = unreal.EditorAssetLibrary.load_asset(path)
    cls = asset.generated_class() if asset is not None else None
    if asset is None or cls is None:
        bad.append(name)
print("BAD", bad)
print("total checked ok" if not bad else "some failed")
