import unreal

mat = unreal.EditorAssetLibrary.load_asset("/Game/Materials/M_VertexUnlit")
names = [name for name in dir(unreal.MaterialEditingLibrary) if "connect" in name.lower() or "expression" in name.lower()]
unreal.log("API " + " ".join(names))
expr = unreal.MaterialEditingLibrary.create_material_expression(
    mat, unreal.MaterialExpressionVertexColor, -280, 0
)
unreal.log("EXPR " + expr.get_class().get_name())
for pin in ("", "Color", "RGB"):
    ok = unreal.MaterialEditingLibrary.connect_material_property(
        expr, pin, unreal.MaterialProperty.MP_EMISSIVE_COLOR
    )
    node = unreal.MaterialEditingLibrary.get_material_property_input_node(
        mat, unreal.MaterialProperty.MP_EMISSIVE_COLOR
    )
    unreal.log("PIN {0} ok={1} node={2}".format(pin, ok, node))
    if node is not None:
        break
unreal.MaterialEditingLibrary.recompile_material(mat)
unreal.EditorAssetLibrary.save_loaded_asset(mat)
