import unreal

OUT = []


def P(*a):
    OUT.append(" ".join(str(x) for x in a))


names = ["MI_Wall", "MI_Floor", "MI_Ceil", "MI_Furn", "MI_FloorKitchen", "MI_FloorHall",
         "MI_BathFloor", "MI_Sill", "MI_Door", "MI_Mirror", "MI_TrueItem", "MI_FalseItem"]
try:
    lit = unreal.EditorAssetLibrary.load_asset("/Game/Materials/M_FlatLit")
    for n in names:
        path = "/Game/Materials/" + n
        mi = unreal.EditorAssetLibrary.load_asset(path)
        before = mi.get_editor_property("parent").get_name()
        mi.set_editor_property("parent", lit)
        ok = unreal.EditorAssetLibrary.save_loaded_asset(mi)
        P(n, before, "->", mi.get_editor_property("parent").get_name(), "saved", ok)
except Exception as e:
    P("ERR", e)
open(r"c:\cursor\code0x01\game\Saved\light_apply.txt", "w", encoding="utf-8").write("\n".join(OUT))
