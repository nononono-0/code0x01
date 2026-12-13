# One-shot editor script for slice 07, widget shells only. Gameplay stays Blueprint.
# Creates WBP_PhotoPanel and WBP_DeskTabs. Graphs, material and character logic are done through MCP.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\exposure07.log"
LIB = unreal.BlueprintEditorLibrary
PANEL_PATH = "/Game/UI/WBP_PhotoPanel"
TABS_PATH = "/Game/UI/WBP_DeskTabs"


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def objects_of(kind):
    return list(unreal.ObjectIterator(kind))


def widget_tree_at(widget, path):
    lookup = "{0}.{1}:WidgetTree".format(path, widget.get_name())
    found = unreal.find_object(None, lookup)
    if found is None:
        found = unreal.load_object(None, lookup)
    if found is None:
        raise RuntimeError("widget tree missing " + lookup)
    return found


def widget_named(tree, name):
    for obj in objects_of(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() == name:
            return obj
    return None


def child_size_fill():
    size = unreal.SlateChildSize()
    size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
    size.set_editor_property("value", 1.0)
    return size


def canvas_root(tree):
    # The factory root on this engine is a VerticalBox, so build a filled canvas under it.
    top = None
    for obj in objects_of(unreal.Widget):
        if obj.get_outer() == tree and obj.get_parent() is None:
            top = obj
            break
    if top is None:
        raise RuntimeError("widget tree has no root")
    log("root widget is " + top.get_class().get_name())
    if isinstance(top, unreal.CanvasPanel):
        return top
    top.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    canvas = widget_named(tree, "Place")
    if canvas is None:
        canvas = unreal.new_object(unreal.CanvasPanel, tree, "Place")
        top.clear_children()
        host = top.add_child(canvas)
        for prop in ("Size", "size"):
            try:
                host.set_editor_property(prop, child_size_fill())
                break
            except Exception:
                pass
        for prop, value in (
            ("HorizontalAlignment", unreal.HorizontalAlignment.H_ALIGN_FILL),
            ("VerticalAlignment", unreal.VerticalAlignment.V_ALIGN_FILL),
        ):
            for candidate in (prop, prop[:1].lower() + prop[1:]):
                try:
                    host.set_editor_property(candidate, value)
                    break
                except Exception:
                    pass
    return canvas


def set_prop(obj, names, value):
    for name in names:
        try:
            obj.set_editor_property(name, value)
            return name
        except Exception:
            pass
    log("property skipped {0} on {1}".format(names, obj.get_name()))
    return None


def create_canvas_widget(path):
    name = path.split("/")[-1]
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.EditorAssetLibrary.load_asset(path), False
    unreal.EditorAssetLibrary.make_directory("/Game/UI")
    factory = unreal.WidgetBlueprintFactory()
    set_prop(factory, ("root_widget_class", "RootWidgetClass"), unreal.CanvasPanel.static_class())
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    widget = tools.create_asset(name, "/Game/UI", unreal.WidgetBlueprint, factory)
    log("created " + name)
    return widget, True


def anchors_pack(amin, amax):
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", amin)
    anchors.set_editor_property("maximum", amax)
    return anchors


def place(slot, anchor, alignment, left, top, width, height, fill=False):
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchor)
    data.set_editor_property("alignment", alignment)
    data.set_editor_property("offsets", unreal.Margin(left, top, width, height))
    slot.set_editor_property("layout_data", data)
    if not fill:
        set_prop(slot, ("bAutoSize", "auto_size"), False)


def make_text(tree, name, words, size, color=(0.9, 0.93, 0.88, 1.0)):
    block = widget_named(tree, name)
    if block is None:
        block = unreal.new_object(unreal.TextBlock, tree, name)
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)
    block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    tint = block.get_editor_property("color_and_opacity")
    tint.set_editor_property("specified_color", unreal.LinearColor(*color))
    block.set_editor_property("color_and_opacity", tint)
    font = block.get_editor_property("font")
    font.set_editor_property("size", size)
    block.set_editor_property("font", font)
    return block


CENTER = anchors_pack(unreal.Vector2D(0.5, 0.5), unreal.Vector2D(0.5, 0.5))
FILL = anchors_pack(unreal.Vector2D(0.0, 0.0), unreal.Vector2D(1.0, 1.0))
TOP_CENTER = anchors_pack(unreal.Vector2D(0.5, 0.0), unreal.Vector2D(0.5, 0.0))
TOP_LEFT_ALIGN = unreal.Vector2D(0.0, 0.0)
MID_RIGHT_ALIGN = unreal.Vector2D(1.0, 0.5)
MID_LEFT_ALIGN = unreal.Vector2D(0.0, 0.5)
MID_CENTER_ALIGN = unreal.Vector2D(0.5, 0.5)


def build_panel():
    widget, fresh = create_canvas_widget(PANEL_PATH)
    tree = widget_tree_at(widget, PANEL_PATH)
    root = canvas_root(tree)
    if widget_named(tree, "PhotoImage") is not None:
        log("photo panel already built")
        LIB.compile_blueprint(widget)
        unreal.EditorAssetLibrary.save_loaded_asset(widget)
        return
    root.clear_children()
    root.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)

    back = unreal.new_object(unreal.Border, tree, "Backdrop")
    back.set_editor_property("brush_color", unreal.LinearColor(0.02, 0.03, 0.025, 0.94))
    back.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    place(root.add_child(back), FILL, TOP_LEFT_ALIGN, 0.0, 0.0, 0.0, 0.0, fill=True)

    image = unreal.new_object(unreal.Image, tree, "PhotoImage")
    brush = image.get_editor_property("brush")
    sized = False
    for maker in ("DeprecateSlateVector2D", "Vector2D"):
        kind = getattr(unreal, maker, None)
        if kind is None:
            continue
        try:
            brush.set_editor_property("image_size", kind(400.0, 400.0))
            sized = True
            break
        except Exception as error:
            log("image_size via {0} failed: {1}".format(maker, str(error).splitlines()[0]))
    image.set_editor_property("brush", brush)
    log("image size set: " + str(sized))
    image.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    place(root.add_child(image), CENTER, MID_CENTER_ALIGN, 0.0, -50.0, 400.0, 400.0)

    # TextBlock and Border are not exposed as variables on this engine, a Button is. The empty-frame
    # note is a Button that never takes clicks, so the Blueprint can show and hide it by name.
    nothing = unreal.new_object(unreal.Button, tree, "NoPhotoBox")
    set_prop(nothing, ("is_focusable", "IsFocusable"), False)
    set_prop(nothing, ("background_color",), unreal.LinearColor(0.0, 0.0, 0.0, 0.0))
    nothing.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    nothing.add_child(make_text(tree, "NoPhotoText", "кадра нет", 28))
    nothing_slot = root.add_child(nothing)
    place(nothing_slot, CENTER, MID_CENTER_ALIGN, 0.0, -50.0, 0.0, 0.0)
    set_prop(nothing_slot, ("bAutoSize", "auto_size"), True)

    rows = (("BrightnessLabel", "Яркость", "BrightnessSlider", 190.0), ("ContrastLabel", "Контраст", "ContrastSlider", 245.0))
    for label_name, words, slider_name, top in rows:
        label = make_text(tree, label_name, words, 24)
        label_slot = root.add_child(label)
        place(label_slot, CENTER, MID_RIGHT_ALIGN, -200.0, top, 0.0, 0.0)
        set_prop(label_slot, ("bAutoSize", "auto_size"), True)

        slider = unreal.new_object(unreal.Slider, tree, slider_name)
        slider.set_editor_property("min_value", 0.0)
        slider.set_editor_property("max_value", 1.0)
        slider.set_editor_property("value", 0.0)
        slider.set_editor_property("step_size", 0.01)
        set_prop(slider, ("is_focusable", "IsFocusable"), False)
        set_prop(slider, ("slider_bar_color",), unreal.LinearColor(0.35, 0.4, 0.35, 1.0))
        set_prop(slider, ("slider_handle_color",), unreal.LinearColor(0.85, 0.95, 0.8, 1.0))
        slider.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
        place(root.add_child(slider), CENTER, MID_LEFT_ALIGN, -190.0, top, 380.0, 30.0)
    log("photo panel built")
    compiled = LIB.compile_blueprint(widget)
    log("photo panel compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)


def make_tab(tree, root, name, words, left):
    button = unreal.new_object(unreal.Button, tree, name)
    set_prop(button, ("is_focusable", "IsFocusable"), False)
    set_prop(button, ("background_color",), unreal.LinearColor(0.12, 0.2, 0.14, 1.0))
    button.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    caption = make_text(tree, name + "Text", words, 22)
    button.add_child(caption)
    place(root.add_child(button), TOP_CENTER, TOP_LEFT_ALIGN, left, 16.0, 130.0, 42.0)


def build_tabs():
    widget, fresh = create_canvas_widget(TABS_PATH)
    tree = widget_tree_at(widget, TABS_PATH)
    root = canvas_root(tree)
    if widget_named(tree, "TabCode") is not None:
        log("tabs already built")
        LIB.compile_blueprint(widget)
        unreal.EditorAssetLibrary.save_loaded_asset(widget)
        return
    root.clear_children()
    root.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    make_tab(tree, root, "TabCode", "КОД", -140.0)
    make_tab(tree, root, "TabPhoto", "СНИМОК", 10.0)
    log("tabs built")
    compiled = LIB.compile_blueprint(widget)
    log("tabs compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)


def main():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("exposure 07\n")
    build_panel()
    build_tabs()
    log("done")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
        raise
