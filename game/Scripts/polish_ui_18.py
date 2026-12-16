import unreal

LIB = unreal.BlueprintEditorLibrary

def tree_of(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    return asset, tree

def find(tree, name):
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and str(obj.get_name()) == name:
            return obj
    raise RuntimeError("missing " + name)

def font_asset():
    return unreal.load_object(None, "/Game/UI/Fonts/Tiny5Font.Tiny5Font")

def grow(block, size):
    font = block.get_editor_property("font")
    font.set_editor_property("font_object", font_asset())
    font.set_editor_property("size", int(size))
    font.set_editor_property("typeface_font_name", "Regular")
    block.set_editor_property("font", font)

def place(widget, amin, amax, alignment, offsets, z_order):
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", unreal.Vector2D(amin[0], amin[1]))
    anchors.set_editor_property("maximum", unreal.Vector2D(amax[0], amax[1]))
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchors)
    data.set_editor_property("alignment", unreal.Vector2D(alignment[0], alignment[1]))
    data.set_editor_property("offsets", unreal.Margin(offsets[0], offsets[1], offsets[2], offsets[3]))
    slot = widget.slot
    slot.set_editor_property("layout_data", data)
    slot.set_editor_property("z_order", z_order)

desktop, tree = tree_of("/Game/UI/WBP_Desktop")
hill = find(tree, "Hill")
data = hill.slot.get_editor_property("layout_data")
off = data.get_editor_property("offsets")
anc = data.get_editor_property("anchors")
print("hill", anc.get_editor_property("minimum"), anc.get_editor_property("maximum"), off.left, off.top, off.right, off.bottom)
# Ground fills from just below the icons down to the bottom edge, under the taskbar.
place(hill, (0.0, 0.58), (1.0, 1.0), (0.0, 0.0), (0, 0, 0, 0), 0)
hint = find(tree, "StandHint")
# Bottom-center. Button top sits 136px above the edge; leave a gap above it.
place(hint, (0.5, 1.0), (0.5, 1.0), (0.5, 1.0), (0, -188, 520, 42), 25)
LIB.compile_blueprint(desktop)
unreal.EditorAssetLibrary.save_loaded_asset(desktop)
print("desktop saved")

pause, ptree = tree_of("/Game/UI/WBP_Pause")
for name, size in (("LblSoundP", 40), ("LblMouseP", 40)):
    block = find(ptree, name)
    grow(block, size)
    print(name, block.get_editor_property("font").get_editor_property("size"))
LIB.compile_blueprint(pause)
unreal.EditorAssetLibrary.save_loaded_asset(pause)
print("pause saved")
