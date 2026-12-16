# Visual pass after slice 13: hover labels, sheet inside the glass, red close marks, larger sliders and launch button, pixel font.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\polish16.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CLASS = CHAR + ".BP_FirstPersonCharacter_C"
UI = "/Game/UI"
TTF = r"c:\cursor\code0x01\game\Fonts\Tiny5-Regular.ttf"
WHITE = r"c:\cursor\code0x01\game\Fonts\white.png"
LIB = unreal.BlueprintEditorLibrary
MATH = "/Script/Engine.KismetMathLibrary."
SYS = "/Script/Engine.KismetSystemLibrary."
UMG = "/Script/UMG."
GREEN = (0.576, 0.765, 0.586, 1.0)
RED = (0.75, 0.09, 0.09, 1.0)
INK = (0.05, 0.05, 0.05, 1.0)
PAPER = (0.98, 0.98, 0.98, 1.0)

ROWS = (
    ("BtnNight", "\u25a0 \u041d\u0430\u0447\u0430\u0442\u044c \u043d\u043e\u0447\u044c.exe", (0.236, 0.208), (0.525, 0.286)),
    ("BtnAbout", "\u25a0 \u041e\u0431 \u0438\u0433\u0440\u0435.txt", (0.236, 0.304), (0.470, 0.382)),
    ("BtnSet", "\u25a0 \u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438", (0.236, 0.400), (0.455, 0.478)),
    ("BtnQuit", "\u25a0 \u0412\u044b\u0445\u043e\u0434", (0.236, 0.496), (0.400, 0.574)),
)


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def set_prop(obj, names, value):
    if isinstance(names, str):
        names = (names,)
    for name in names:
        for candidate in (name, name[:1].lower() + name[1:], name[:1].upper() + name[1:]):
            try:
                obj.set_editor_property(candidate, value)
                return candidate
            except Exception:
                pass
    return None


def widget_tree(widget, path):
    lookup = "{0}.{1}:WidgetTree".format(path, widget.get_name())
    found = unreal.find_object(None, lookup)
    if found is None:
        found = unreal.load_object(None, lookup)
    if found is None:
        raise RuntimeError("no tree " + lookup)
    return found


def widgets_in(tree):
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[str(obj.get_name())] = obj
    return found


def anchors(amin, amax):
    pack = unreal.Anchors()
    pack.set_editor_property("minimum", unreal.Vector2D(*amin))
    pack.set_editor_property("maximum", unreal.Vector2D(*amax))
    return pack


def place(widget, amin, amax, z_order):
    slot = widget.slot
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchors(amin, amax))
    data.set_editor_property("alignment", unreal.Vector2D(0, 0))
    data.set_editor_property("offsets", unreal.Margin(0, 0, 0, 0))
    slot.set_editor_property("layout_data", data)
    set_prop(slot, ("z_order", "ZOrder"), z_order)


def linear(color):
    return unreal.LinearColor(*color)


def slate_color(color):
    made = unreal.SlateColor()
    made.set_editor_property("specified_color", linear(color))
    return made


def import_asset(filename, folder, name):
    path = folder + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.EditorAssetLibrary.load_asset(path)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", filename)
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    loaded = unreal.EditorAssetLibrary.load_asset(path)
    if loaded is None:
        raise RuntimeError("import failed " + path)
    log("imported " + path)
    return loaded


def load_font():
    face = import_asset(TTF, UI + "/Fonts", "Tiny5")
    hinted = set_prop(face, "hinting", unreal.FontHinting.DEFAULT)
    set_prop(face, "loading_policy", unreal.FontLoadingPolicy.INLINE)
    log("font {0} hint {1}".format(face.get_class().get_name(), hinted))
    unreal.EditorAssetLibrary.save_loaded_asset(face)
    # A bare FontFace draws Last Resort boxes. Slate needs a composite Font.
    path = UI + "/Fonts/Tiny5Font"
    font = unreal.load_object(None, path + ".Tiny5Font") if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if font is None:
        font = unreal.AssetToolsHelpers.get_asset_tools().create_asset("Tiny5Font", UI + "/Fonts", unreal.Font, unreal.FontFactory())
    comp = font.get_editor_property("composite_font")
    comp.import_text(
        '(DefaultTypeface=(Fonts=((Name="Regular",Font=(FontFaceAsset='
        '"/Script/Engine.FontFace\'/Game/UI/Fonts/Tiny5.Tiny5\'")))),'
        'FallbackTypeface=(Typeface=(Fonts=((Name="Regular",Font=(FontFaceAsset='
        '"/Script/Engine.FontFace\'/Game/UI/Fonts/Tiny5.Tiny5\'")))),ScalingFactor=1.000000),'
        'SubTypefaces=,bEnableAscentDescentOverride=False)'
    )
    font.set_editor_property("composite_font", comp)
    unreal.EditorAssetLibrary.save_loaded_asset(font)
    return font


def load_white():
    texture = import_asset(WHITE, UI + "/Fonts", "T_WhiteUI")
    set_prop(texture, "srgb", True)
    set_prop(texture, "compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    unreal.EditorAssetLibrary.save_loaded_asset(texture)
    return texture


def slate_size(x, y):
    size = unreal.DeprecateSlateVector2D()
    size.set_editor_property("x", float(x))
    size.set_editor_property("y", float(y))
    return size


def flat_brush(texture, color, size):
    brush = unreal.SlateBrush()
    brush.set_editor_property("resource_object", texture)
    brush.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
    brush.set_editor_property("image_size", slate_size(*size))
    brush.set_editor_property("tint_color", slate_color(color))
    return brush


def paint_button(button, texture, color, padding, size):
    style = button.get_editor_property("widget_style")
    brush = flat_brush(texture, color, size)
    for name in ("normal", "hovered", "pressed", "disabled"):
        style.set_editor_property(name, brush)
    margin = unreal.Margin(*padding)
    style.set_editor_property("normal_padding", margin)
    style.set_editor_property("pressed_padding", margin)
    button.set_editor_property("widget_style", style)
    set_prop(button, "background_color", linear(color))
    set_prop(button, ("is_focusable", "IsFocusable"), False)


def font_info(block, face, size):
    font = block.get_editor_property("font")
    font.set_editor_property("font_object", face)
    if size is not None:
        font.set_editor_property("size", int(size))
    set_prop(font, "typeface_font_name", "Regular")
    block.set_editor_property("font", font)


def tint_text(block, color):
    tint = block.get_editor_property("color_and_opacity")
    tint.set_editor_property("specified_color", linear(color))
    block.set_editor_property("color_and_opacity", tint)
    set_prop(block, "shadow_offset", unreal.Vector2D(0, 0))


def ensure_label(button, tree, name, words, face):
    text = None
    content = button.get_content()
    if isinstance(content, unreal.TextBlock):
        text = content
    if text is None:
        text = unreal.new_object(unreal.TextBlock, tree, name + "Text")
        button.set_content(text)
    text.set_editor_property("text", words)
    font_info(text, face, 28)
    tint_text(text, INK)
    set_prop(text, "justification", unreal.TextJustify.LEFT)
    slot = text.slot
    set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_LEFT)
    set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    set_prop(slot, "padding", unreal.Margin(6, 0, 4, 0))
    return text


def ensure_mark(tree, parent, name, words, face):
    found = None
    for obj in unreal.ObjectIterator(unreal.Button):
        if obj.get_outer() == tree and obj.get_name() == name:
            found = obj
            break
    if found is None:
        found = unreal.new_object(unreal.Button, tree, name)
        set_prop(found, "bIsVariable", True)
        parent.add_child(found)
    content = found.get_content()
    if not isinstance(content, unreal.TextBlock):
        content = unreal.new_object(unreal.TextBlock, tree, name + "Text")
        found.set_content(content)
    content.set_editor_property("text", words)
    font_info(content, face, 22)
    tint_text(content, PAPER)
    set_prop(content, "justification", unreal.TextJustify.CENTER)
    return found


def grow_slider(slider):
    style = slider.get_editor_property("widget_style")
    for name in ("normal_thumb_image", "hovered_thumb_image", "disabled_thumb_image"):
        brush = style.get_editor_property(name)
        brush.set_editor_property("image_size", slate_size(42, 42))
        style.set_editor_property(name, brush)
    for name in ("normal_bar_image", "hovered_bar_image", "disabled_bar_image"):
        brush = style.get_editor_property(name)
        brush.set_editor_property("image_size", slate_size(280, 22))
        style.set_editor_property(name, brush)
    set_prop(style, "bar_thickness", 22.0)
    slider.set_editor_property("widget_style", style)
    slot = slider.slot
    set_prop(slot, "padding", unreal.Margin(4, 16, 8, 16))


def apply_face(obj, face):
    if isinstance(obj, unreal.TextBlock):
        font = obj.get_editor_property("font")
        font.set_editor_property("font_object", face)
        set_prop(font, "typeface_font_name", "Regular")
        obj.set_editor_property("font", font)
        set_prop(obj, "shadow_offset", unreal.Vector2D(0, 0))
        return True
    if isinstance(obj, unreal.RichTextBlock):
        style = obj.get_editor_property("default_text_style_override")
        font = style.get_editor_property("font")
        font.set_editor_property("font_object", face)
        set_prop(font, "typeface_font_name", "Regular")
        style.set_editor_property("font", font)
        obj.set_editor_property("default_text_style_override", style)
        set_prop(obj, "shadow_offset", unreal.Vector2D(0, 0))
        return True
    font = None
    try:
        font = obj.get_editor_property("font")
    except Exception:
        font = None
    if font is not None and hasattr(font, "set_editor_property"):
        try:
            font.set_editor_property("font_object", face)
            obj.set_editor_property("font", font)
            return True
        except Exception:
            return False
    return False


def sweep_fonts(face):
    count = 0
    assets = set()
    for kind in (unreal.TextBlock, unreal.RichTextBlock, unreal.EditableText, unreal.EditableTextBox):
        for obj in unreal.ObjectIterator(kind):
            path = str(obj.get_path_name())
            if not path.startswith("/Game/"):
                continue
            if apply_face(obj, face):
                count += 1
                outer = obj.get_outer()
                while outer is not None and not isinstance(outer, unreal.WidgetBlueprint):
                    outer = outer.get_outer()
                if isinstance(outer, unreal.WidgetBlueprint):
                    assets.add(outer)
    log("pixel text blocks {0} in {1} widgets".format(count, len(assets)))
    return assets


def dress_menu(face, texture):
    widget = unreal.EditorAssetLibrary.load_asset(UI + "/WBP_MainMenu")
    tree = widget_tree(widget, UI + "/WBP_MainMenu")
    found = widgets_in(tree)
    for name, words, amin, amax in ROWS:
        button = found[name]
        ensure_label(button, tree, name, words, face)
        paint_button(button, texture, GREEN, (8, 2, 8, 2), (8, 8))
        set_prop(button, "render_transform_pivot", unreal.Vector2D(0.0, 0.5))
        place(button, amin, amax, 2)
    sheet = found["Sheet"]
    place(sheet, (0.50, 0.18), (0.75, 0.70), 3)
    set_prop(sheet, "padding", unreal.Margin(16, 14, 44, 14))
    set_prop(sheet, "clipping", unreal.WidgetClipping.CLIP_TO_BOUNDS)
    mark = ensure_mark(tree, found["ImgMenu"].get_parent(), "BtnClose", "X", face)
    paint_button(mark, texture, RED, (0, 0, 0, 0), (8, 8))
    place(mark, (0.708, 0.188), (0.742, 0.248), 4)
    grow_slider(found["SldSound"])
    grow_slider(found["SldMouse"])
    yes = found["BtnYes"]
    paint_button(yes, texture, (0.20, 0.38, 0.55, 1), (12, 20, 12, 20), (8, 8))
    label = yes.get_content()
    if isinstance(label, unreal.TextBlock):
        font_info(label, face, 28)
        tint_text(label, PAPER)
        set_prop(label, "justification", unreal.TextJustify.CENTER)
    no = found["BtnNo"]
    paint_button(no, texture, (0.40, 0.40, 0.42, 1), (12, 10, 12, 10), (8, 8))
    log("menu dressed")
    return widget


def dress_pause(face, texture):
    widget = unreal.EditorAssetLibrary.load_asset(UI + "/WBP_Pause")
    tree = widget_tree(widget, UI + "/WBP_Pause")
    found = widgets_in(tree)
    panel = found["Panel"]
    box = found["PauseBox"]
    if panel.get_content() != box and found.get("PauseLay") is None:
        raise RuntimeError("pause panel content is " + panel.get_content().get_name())
    if "PauseLay" not in found:
        lay = unreal.new_object(unreal.Overlay, tree, "PauseLay")
        panel.set_content(lay)
        slot = lay.add_child(box)
        set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        host = unreal.new_object(unreal.SizeBox, tree, "CloseSizeP")
        set_prop(host, "bOverride_WidthOverride", True)
        set_prop(host, "bOverride_HeightOverride", True)
        set_prop(host, "width_override", 42.0)
        set_prop(host, "height_override", 34.0)
        slot = lay.add_child(host)
        set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_RIGHT)
        set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_TOP)
        set_prop(slot, "padding", unreal.Margin(0, 8, 8, 0))
        mark = ensure_mark(tree, host, "BtnCloseP", "X", face)
        host.set_content(mark)
    else:
        mark = found["BtnCloseP"]
    paint_button(mark, texture, RED, (0, 0, 0, 0), (8, 8))
    label = mark.get_content()
    if isinstance(label, unreal.TextBlock):
        font_info(label, face, 20)
        tint_text(label, PAPER)
    grow_slider(found["SldSoundP"])
    grow_slider(found["SldMouseP"])
    shut = found["BtnShut"]
    shut.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    log("pause dressed")
    return widget


def save_widget(widget):
    unreal.BlueprintEditorLibrary.compile_blueprint(widget)
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    log("saved " + widget.get_name())


# --- character graph -------------------------------------------------------

def same_name(pin, name):
    text = str(pin.get_pin_name())
    return text == name or text == 'Name("{0}")'.format(name)


def try_pin(node, name, want_input=True):
    pins = node.list_input_pins() if want_input else node.list_output_pins()
    for pin in pins:
        if same_name(pin, name) and pin.is_valid():
            return pin
    return None


def pin_named(node, name):
    found = try_pin(node, name, True) or try_pin(node, name, False)
    if found is None:
        names = [str(pin.get_pin_name()) for pin in node.list_input_pins()]
        raise RuntimeError("no pin {0} on {1} ({2})".format(name, node.get_node_title(), ", ".join(names)))
    return found


def first_pin(node, names, want_input=True):
    for name in names:
        found = try_pin(node, name, want_input)
        if found is not None:
            return found
    names_now = [str(pin.get_pin_name()) for pin in (node.list_input_pins() if want_input else node.list_output_pins())]
    raise RuntimeError("no pin in {0} on {1} ({2})".format(names, node.get_node_title(), ", ".join(names_now)))


def connect(source, target):
    if not source.try_create_connection(target):
        raise RuntimeError("connect failed {0} -> {1}".format(source.get_pin_name(), target.get_pin_name()))


def set_value(node, name, value):
    pin = pin_named(node, name)
    if not pin.set_pin_value(str(value)):
        raise RuntimeError("value {0}={1} rejected".format(name, value))


def call(editor, path):
    node = editor.add_call_function_node(path)
    if node is None:
        raise RuntimeError("missing function " + path)
    return node


def result_pin(node):
    found = node.find_result_pin()
    if found.is_valid():
        return found
    return pin_named(node, "ReturnValue")


def all_nodes(editor):
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        nodes = []
        editor.list_all_nodes(nodes)
        return list(nodes)


def graph_mentions(editor, needle):
    for node in all_nodes(editor):
        if needle in str(node.get_node_title()):
            return True
    return False


def member_names(blueprint):
    return [str(name) for name in LIB.list_member_variable_names(blueprint)]


def basic(name):
    kind = LIB.get_basic_type_by_name(name)
    if kind is None:
        raise RuntimeError("no type " + name)
    return kind


def ensure_member(blueprint, name):
    if name in member_names(blueprint):
        return
    if not LIB.add_member_variable(blueprint, name, basic("bool")):
        raise RuntimeError("failed member " + name)
    log("member " + name)


def editor_of(blueprint, name):
    return unreal.BlueprintGraphEditor.get_graph_editor_by_name(blueprint, name)


def clear_function(blueprint, name):
    names = [str(item) for item in LIB.list_graph_names(blueprint)]
    if name not in names:
        editor = unreal.BlueprintGraphEditor.create_and_edit_function_graph(blueprint, name)
        log("created " + name)
        return editor
    editor = editor_of(blueprint, name)
    entry = editor.find_graph_entry_pin().get_owning_node().get_name()
    editor.remove_nodes([node for node in all_nodes(editor) if node.get_name() != entry])
    log("cleared " + name)
    return editor


def get_var(editor, name):
    return result_pin(editor.add_get_member_variable_node(name))


def set_var(editor, name, value_pin):
    node = editor.add_set_member_variable_node(name)
    connect(value_pin, pin_named(node, name))
    return node


def literal(editor, path, value):
    node = call(editor, path)
    set_value(node, "Value", value)
    return result_pin(node)


def lit_bool(editor, flag):
    return literal(editor, SYS + "MakeLiteralBool", "true" if flag else "false")


def lit_int(editor, number):
    return literal(editor, SYS + "MakeLiteralInt", str(number))


def dynamic_cast(editor, class_object):
    options = []
    for name in editor.list_available_nodes([]):
        text = str(name)
        low = text.lower()
        if "cast" in low or "привед" in low:
            options.append(text)
    if not options:
        raise RuntimeError("no cast node")
    node = editor.create_node_from_name(options[0], unreal.Vector2D(0, 0), [])
    base = unreal.load_class(None, "/Script/CoreUObject.Object")
    editor.retarget_node_class(node, base, class_object)
    return node


def cast_out(node):
    then_pin = node.find_then_pin()
    for pin in node.list_output_pins():
        if pin == then_pin:
            continue
        name = str(pin.get_pin_name()).lower()
        if name in ("then", "execute") or "fail" in name or "else" in name:
            continue
        return pin
    raise RuntimeError("cast output missing")


class Fan(object):
    def __init__(self, pins):
        self.pins = [pin for pin in pins if pin is not None and pin.is_valid()]

    def to(self, node):
        target = node.find_execute_pin()
        for pin in self.pins:
            connect(pin, target)
        nxt = node.find_then_pin()
        self.pins = [nxt] if nxt.is_valid() else []
        return node


GETTERS = {}


def index_getters(editor):
    GETTERS.clear()
    for name in editor.list_available_nodes([]):
        text = str(name)
        if "Получить" in text and "WBP" in text:
            GETTERS[text] = text
    log("getters " + str(len(GETTERS)))


def find_getter(var_name):
    tail = "Получить" + var_name
    matches = [name for name in GETTERS if name.endswith(tail) or name.endswith(tail + " ")]
    if len(matches) != 1:
        sample = [name for name in GETTERS if var_name in name]
        raise RuntimeError("getter {0} -> {1} sample {2}".format(var_name, len(matches), " | ".join(sample[:8])))
    return matches[0]


def widget_getter(editor, parent_pin, name):
    node = editor.create_node_from_name(find_getter(name), unreal.Vector2D(0, 0), [])
    linked = False
    for pin in node.list_input_pins():
        low = str(pin.get_pin_name()).lower()
        if "exec" in low or low in ("then", "execute"):
            continue
        connect(parent_pin, pin)
        linked = True
        break
    if not linked:
        raise RuntimeError("getter has no target " + name)
    return result_pin(node)


def button_cast(editor, parent_pin, name):
    cast = dynamic_cast(editor, unreal.Button.static_class())
    connect(widget_getter(editor, parent_pin, name), first_pin(cast, ("Object",), True))
    return cast


def scale_row(editor, fan, parent_pin, name):
    cast = button_cast(editor, parent_pin, name)
    fan.to(cast)
    hovered = call(editor, UMG + "Widget.IsHovered")
    connect(cast_out(cast), pin_named(hovered, "self"))
    branch = editor.add_branch_node()
    connect(result_pin(hovered), branch.find_condition_pin())
    fan.to(branch)
    made_up = call(editor, MATH + "MakeVector2D")
    set_value(made_up, "X", "1.06")
    set_value(made_up, "Y", "1.06")
    made_down = call(editor, MATH + "MakeVector2D")
    set_value(made_down, "X", "1.0")
    set_value(made_down, "Y", "1.0")
    up = call(editor, UMG + "Widget.SetRenderScale")
    down = call(editor, UMG + "Widget.SetRenderScale")
    connect(cast_out(cast), pin_named(up, "self"))
    connect(cast_out(cast), pin_named(down, "self"))
    connect(result_pin(made_up), first_pin(up, ("Scale", "InScale"), True))
    connect(result_pin(made_down), first_pin(down, ("Scale", "InScale"), True))
    connect(branch.find_then_pin(), up.find_execute_pin())
    connect(branch.find_else_pin(), down.find_execute_pin())
    return Fan([up.find_then_pin(), down.find_then_pin()])


def show_button(editor, fan, parent_pin, name, shown):
    node = call(editor, UMG + "Widget.SetVisibility")
    connect(widget_getter(editor, parent_pin, name), pin_named(node, "self"))
    set_value(node, "InVisibility", "Visible" if shown else "Collapsed")
    fan.to(node)
    return fan


def click_rising(editor, fan, parent_pin, name, hold_name):
    cast = button_cast(editor, parent_pin, name)
    fan.to(cast)
    pressed = call(editor, UMG + "Button.IsPressed")
    connect(cast_out(cast), pin_named(pressed, "self"))
    old = get_var(editor, hold_name)
    negated = call(editor, MATH + "Not_PreBool")
    connect(old, pin_named(negated, "A"))
    both = call(editor, MATH + "BooleanAND")
    connect(result_pin(pressed), pin_named(both, "A"))
    connect(result_pin(negated), pin_named(both, "B"))
    branch = editor.add_branch_node()
    connect(result_pin(both), branch.find_condition_pin())
    fan.to(branch)
    yes = Fan([branch.find_then_pin()])
    yes.to(set_var(editor, hold_name, lit_bool(editor, True)))
    no = Fan([branch.find_else_pin()])
    no.to(set_var(editor, hold_name, result_pin(pressed)))
    return yes, no


def compare_int(editor, left, right, op):
    node = call(editor, MATH + op)
    connect(left, pin_named(node, "A"))
    connect(right, pin_named(node, "B"))
    return result_pin(node)


def build_polish(character):
    ensure_member(character, "HoldClose")
    ensure_member(character, "HoldCloseP")
    editor = clear_function(character, "PolishShell")
    index_getters(editor)
    entry = Fan([editor.find_graph_entry_pin()])
    menu_ok = call(editor, SYS + "IsValid")
    connect(get_var(editor, "MenuWidget"), first_pin(menu_ok, ("Object",), True))
    menu_branch = editor.add_branch_node()
    connect(result_pin(menu_ok), menu_branch.find_condition_pin())
    entry.to(menu_branch)
    fan = Fan([menu_branch.find_then_pin()])
    parent = get_var(editor, "MenuWidget")
    for name, _words, _amin, _amax in ROWS:
        fan = scale_row(editor, fan, parent, name)
    mode = get_var(editor, "SheetMode")
    opened = compare_int(editor, mode, lit_int(editor, 0), "NotEqual_IntInt")
    open_branch = editor.add_branch_node()
    connect(opened, open_branch.find_condition_pin())
    fan.to(open_branch)
    shown = show_button(editor, Fan([open_branch.find_then_pin()]), parent, "BtnClose", True)
    hidden = show_button(editor, Fan([open_branch.find_else_pin()]), parent, "BtnClose", False)
    fan = Fan(shown.pins + hidden.pins)
    # The bar button is only "Запуск". About and settings close with the corner mark.
    about = compare_int(editor, mode, lit_int(editor, 2), "EqualEqual_IntInt")
    tune = compare_int(editor, mode, lit_int(editor, 3), "EqualEqual_IntInt")
    hide_bar = call(editor, MATH + "BooleanOR")
    connect(about, pin_named(hide_bar, "A"))
    connect(tune, pin_named(hide_bar, "B"))
    bar_branch = editor.add_branch_node()
    connect(result_pin(hide_bar), bar_branch.find_condition_pin())
    fan.to(bar_branch)
    hidden_bar = show_button(editor, Fan([bar_branch.find_then_pin()]), parent, "BtnYes", False)
    shown_bar = show_button(editor, Fan([bar_branch.find_else_pin()]), parent, "BtnYes", True)
    fan = Fan(hidden_bar.pins + shown_bar.pins)
    yes, fan = click_rising(editor, fan, parent, "BtnClose", "HoldClose")
    yes.to(call(editor, CLASS + ":CloseSheet"))
    rest = Fan(fan.pins + [menu_branch.find_else_pin()])
    pause_ok = call(editor, SYS + "IsValid")
    connect(get_var(editor, "PauseWidget"), first_pin(pause_ok, ("Object",), True))
    pause_branch = editor.add_branch_node()
    connect(result_pin(pause_ok), pause_branch.find_condition_pin())
    rest.to(pause_branch)
    pause_parent = get_var(editor, "PauseWidget")
    clicked, _idle = click_rising(editor, Fan([pause_branch.find_then_pin()]), pause_parent, "BtnCloseP", "HoldCloseP")
    tuned = editor.add_branch_node()
    connect(get_var(editor, "bPauseTune"), tuned.find_condition_pin())
    clicked.to(tuned)
    connect(tuned.find_then_pin(), call(editor, CLASS + ":HidePauseSettings").find_execute_pin())
    connect(tuned.find_else_pin(), call(editor, CLASS + ":ResumeNight").find_execute_pin())
    log("PolishShell")


def hook_poll(character):
    editor = editor_of(character, "PollShell")
    if graph_mentions(editor, "PolishShell"):
        log("PollShell already calls PolishShell")
        return
    entry = editor.find_graph_entry_pin()
    nxt = entry.list_connected_pins()
    old = nxt[0] if nxt else None
    if old is not None:
        entry.break_pin_links()
    node = call(editor, CLASS + ":PolishShell")
    connect(entry, node.find_execute_pin())
    if old is not None:
        connect(node.find_then_pin(), old)
    log("PollShell hooked")


def main():
    open(LOG_PATH, "w", encoding="utf-8").close()
    if unreal.EditorLevelLibrary and False:
        pass
    face = load_font()
    texture = load_white()
    menu = dress_menu(face, texture)
    pause = dress_pause(face, texture)
    assets = sweep_fonts(face)
    assets.add(menu)
    assets.add(pause)
    boot = unreal.EditorAssetLibrary.load_asset(UI + "/WBP_Boot")
    report = unreal.EditorAssetLibrary.load_asset(UI + "/WBP_Report")
    if boot is not None:
        assets.add(boot)
    if report is not None:
        assets.add(report)
    for asset in assets:
        save_widget(asset)
    character = unreal.EditorAssetLibrary.load_asset(CHAR)
    compiled = LIB.compile_blueprint(character)
    log("character refresh " + str(compiled))
    build_polish(character)
    compiled = LIB.compile_blueprint(character)
    log("polish compile " + str(compiled))
    if str(compiled) not in ("True", "true", "1"):
        raise RuntimeError("polish compile failed " + str(compiled))
    hook_poll(character)
    compiled = LIB.compile_blueprint(character)
    unreal.EditorAssetLibrary.save_loaded_asset(character)
    log("character saved " + str(compiled))


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
