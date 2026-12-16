# Thicker viewfinder mask: nearly square opening, light inner stroke, red corner dot.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\viewfinder_frame.log"
FRAME_PATH = "/Game/UI/WBP_Viewfinder"
LIB = unreal.BlueprintEditorLibrary

# 16:9 window: opening is 48% of width and 86% of height, so the hole is square.
LEFT = 0.26
RIGHT = 0.74
TOP = 0.07
BOTTOM = 0.93
STROKE = 16.0
DOT = 28.0


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def linear(rgba):
    return unreal.LinearColor(rgba[0], rgba[1], rgba[2], rgba[3])


def set_prop(obj, names, value):
    if isinstance(names, str):
        names = (names,)
    for name in names:
        try:
            obj.set_editor_property(name, value)
            return True
        except Exception:
            continue
    return False


def widgets(tree):
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[str(obj.get_name())] = obj
    return found


def grab(tree, found, name, kind):
    widget = found.get(name)
    if widget is None:
        widget = unreal.new_object(kind, tree, name)
        found[name] = widget
    return widget


def orphan(widget):
    if widget is None:
        return
    parent = widget.get_parent()
    if parent is not None:
        widget.remove_from_parent()


def anchors_pack(amin, amax):
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", unreal.Vector2D(amin[0], amin[1]))
    anchors.set_editor_property("maximum", unreal.Vector2D(amax[0], amax[1]))
    return anchors


def place(widget, amin, amax, alignment, offsets, z_order):
    slot = widget.slot
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchors_pack(amin, amax))
    data.set_editor_property("alignment", unreal.Vector2D(alignment[0], alignment[1]))
    data.set_editor_property("offsets", unreal.Margin(offsets[0], offsets[1], offsets[2], offsets[3]))
    slot.set_editor_property("layout_data", data)
    set_prop(slot, ("bAutoSize", "auto_size"), False)
    set_prop(slot, ("z_order", "ZOrder"), z_order)


def fill_canvas(canvas, widget, amin, amax, z_order):
    slot = canvas.add_child(widget)
    place(widget, amin, amax, (0.0, 0.0), (0.0, 0.0, 0.0, 0.0), z_order)
    return slot


def paint_border(border, color):
    border.set_editor_property("brush_color", linear(color))
    border.set_editor_property("padding", unreal.Margin(0.0, 0.0, 0.0, 0.0))
    border.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    brush = border.get_editor_property("background")
    try:
        brush.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
        border.set_editor_property("background", brush)
    except Exception as error:
        log("brush draw skipped: " + str(error))


def circle_border(border, color, diameter):
    paint_border(border, color)
    brush = border.get_editor_property("background")
    brush.set_editor_property("draw_as", unreal.SlateBrushDrawType.ROUNDED_BOX)
    size = unreal.DeprecateSlateVector2D()
    size.set_editor_property("x", float(diameter))
    size.set_editor_property("y", float(diameter))
    brush.set_editor_property("image_size", size)
    outline = brush.get_editor_property("outline_settings")
    outline.set_editor_property("rounding_type", unreal.SlateBrushRoundingType.HALF_HEIGHT_RADIUS)
    outline.set_editor_property("width", 0.0)
    brush.set_editor_property("outline_settings", outline)
    border.set_editor_property("background", brush)
    border.set_editor_property("brush_color", linear(color))


def size_box(tree, found, name, width, height):
    box = grab(tree, found, name, unreal.SizeBox)
    set_prop(box, ("bOverride_WidthOverride", "b_override_width_override"), width > 0.0)
    set_prop(box, ("bOverride_HeightOverride", "b_override_height_override"), height > 0.0)
    if width > 0.0:
        set_prop(box, ("WidthOverride", "width_override"), float(width))
    if height > 0.0:
        set_prop(box, ("HeightOverride", "height_override"), float(height))
    box.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    return box


def overlay_edge(overlay, box, horizontal, vertical, pad):
    slot = overlay.add_child(box)
    set_prop(slot, "horizontal_alignment", horizontal)
    set_prop(slot, "vertical_alignment", vertical)
    set_prop(slot, "padding", unreal.Margin(pad[0], pad[1], pad[2], pad[3]))
    return slot


def vfill(box, child):
    slot = box.add_child(child)
    size = unreal.SlateChildSize()
    size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
    size.set_editor_property("value", 1.0)
    set_prop(slot, "size", size)
    set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
    return slot


def tree_root(tree):
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and obj.get_parent() is None:
            return obj
    raise RuntimeError("widget tree has no root")


def rebuild():
    asset = unreal.EditorAssetLibrary.load_asset(FRAME_PATH)
    if asset is None:
        raise RuntimeError("WBP_Viewfinder missing")
    tree = unreal.load_object(None, FRAME_PATH + ".WBP_Viewfinder:WidgetTree")
    found = widgets(tree)
    root = tree_root(tree)
    log("root " + root.get_class().get_name())

    names = (
        "FrameCanvas",
        "TopBar",
        "BottomBar",
        "LeftBar",
        "RightBar",
        "Hole",
        "StrokeTop",
        "StrokeBottom",
        "StrokeLeft",
        "StrokeRight",
        "StrokeTopFill",
        "StrokeBottomFill",
        "StrokeLeftFill",
        "StrokeRightFill",
        "CrossH",
        "CrossV",
        "CrossHBox",
        "CrossVBox",
        "RecDot",
        "RecDotFill",
    )
    for name in names:
        orphan(found.get(name))
    if hasattr(root, "clear_children"):
        root.clear_children()

    black = (0.0, 0.0, 0.0, 1.0)
    ink = (0.94, 0.95, 0.92, 1.0)
    red = (0.92, 0.04, 0.05, 1.0)

    canvas = grab(tree, found, "FrameCanvas", unreal.CanvasPanel)
    canvas.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    vfill(root, canvas)

    bars = (
        ("TopBar", (0.0, 0.0), (1.0, TOP)),
        ("BottomBar", (0.0, BOTTOM), (1.0, 1.0)),
        ("LeftBar", (0.0, TOP), (LEFT, BOTTOM)),
        ("RightBar", (RIGHT, TOP), (1.0, BOTTOM)),
    )
    for name, amin, amax in bars:
        border = grab(tree, found, name, unreal.Border)
        paint_border(border, black)
        fill_canvas(canvas, border, amin, amax, 1)

    hole = grab(tree, found, "Hole", unreal.Overlay)
    hole.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    fill_canvas(canvas, hole, (LEFT, TOP), (RIGHT, BOTTOM), 2)

    strokes = (
        ("StrokeTop", "StrokeTopFill", 0.0, STROKE, unreal.HorizontalAlignment.H_ALIGN_FILL, unreal.VerticalAlignment.V_ALIGN_TOP),
        ("StrokeBottom", "StrokeBottomFill", 0.0, STROKE, unreal.HorizontalAlignment.H_ALIGN_FILL, unreal.VerticalAlignment.V_ALIGN_BOTTOM),
        ("StrokeLeft", "StrokeLeftFill", STROKE, 0.0, unreal.HorizontalAlignment.H_ALIGN_LEFT, unreal.VerticalAlignment.V_ALIGN_FILL),
        ("StrokeRight", "StrokeRightFill", STROKE, 0.0, unreal.HorizontalAlignment.H_ALIGN_RIGHT, unreal.VerticalAlignment.V_ALIGN_FILL),
    )
    for box_name, fill_name, width, height, horizontal, vertical in strokes:
        box = size_box(tree, found, box_name, width, height)
        fill = grab(tree, found, fill_name, unreal.Border)
        paint_border(fill, ink)
        orphan(fill)
        box.add_child(fill)
        overlay_edge(hole, box, horizontal, vertical, (0.0, 0.0, 0.0, 0.0))

    cross_h = grab(tree, found, "CrossH", unreal.Border)
    cross_v = grab(tree, found, "CrossV", unreal.Border)
    paint_border(cross_h, ink)
    paint_border(cross_v, ink)
    overlay_edge(
        hole,
        size_wrap(tree, found, "CrossHBox", cross_h, 44.0, 3.0),
        unreal.HorizontalAlignment.H_ALIGN_CENTER,
        unreal.VerticalAlignment.V_ALIGN_CENTER,
        (0.0, 0.0, 0.0, 0.0),
    )
    overlay_edge(
        hole,
        size_wrap(tree, found, "CrossVBox", cross_v, 3.0, 44.0),
        unreal.HorizontalAlignment.H_ALIGN_CENTER,
        unreal.VerticalAlignment.V_ALIGN_CENTER,
        (0.0, 0.0, 0.0, 0.0),
    )

    dot = size_box(tree, found, "RecDot", DOT, DOT)
    dot_fill = grab(tree, found, "RecDotFill", unreal.Border)
    circle_border(dot_fill, red, DOT)
    orphan(dot_fill)
    dot.add_child(dot_fill)
    overlay_edge(
        hole,
        dot,
        unreal.HorizontalAlignment.H_ALIGN_RIGHT,
        unreal.VerticalAlignment.V_ALIGN_TOP,
        (0.0, 22.0, 22.0, 0.0),
    )

    root.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    compiled = LIB.compile_blueprint(asset)
    log("compile " + str(compiled))
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("saved viewfinder frame")


def size_wrap(tree, found, name, child, width, height):
    box = size_box(tree, found, name, width, height)
    orphan(child)
    box.add_child(child)
    return box


if __name__ == "__main__":
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as handle:
            handle.write("viewfinder frame\n")
        rebuild()
    except Exception:
        log(traceback.format_exc())
        raise
