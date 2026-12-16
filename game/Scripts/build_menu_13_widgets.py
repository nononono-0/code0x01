# Slice 13 widgets. Layout only: the character polls the buttons.
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\menu13_widgets.log"
JPG = r"c:\cursor\code0x01\docs\changes\archive\13-menus\menu-monitor.jpg"
UI = "/Game/UI"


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


def objects_of(kind):
    return list(unreal.ObjectIterator(kind))


def widget_tree(widget, path):
    lookup = "{0}.{1}:WidgetTree".format(path, widget.get_name())
    found = unreal.find_object(None, lookup)
    if found is None:
        found = unreal.load_object(None, lookup)
    if found is None:
        raise RuntimeError("no tree " + lookup)
    return found


def anchors(amin, amax):
    pack = unreal.Anchors()
    pack.set_editor_property("minimum", unreal.Vector2D(*amin))
    pack.set_editor_property("maximum", unreal.Vector2D(*amax))
    return pack


FILL = anchors((0, 0), (1, 1))
ALIGN = unreal.Vector2D(0, 0)


def place(slot, anchor, z_order=0):
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchor)
    data.set_editor_property("alignment", ALIGN)
    data.set_editor_property("offsets", unreal.Margin(0, 0, 0, 0))
    slot.set_editor_property("layout_data", data)
    set_prop(slot, ("z_order", "ZOrder"), z_order)


def make_text(tree, name, words, size, color):
    block = unreal.new_object(unreal.TextBlock, tree, name)
    block.set_editor_property("text", words)
    block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    set_prop(block, "bIsVariable", True)
    font = block.get_editor_property("font")
    font.set_editor_property("size", size)
    block.set_editor_property("font", font)
    tint = block.get_editor_property("color_and_opacity")
    tint.set_editor_property("specified_color", unreal.LinearColor(*color))
    block.set_editor_property("color_and_opacity", tint)
    return block


def make_button(tree, name, words, size, bg):
    button = unreal.new_object(unreal.Button, tree, name)
    set_prop(button, ("is_focusable", "IsFocusable"), False)
    set_prop(button, ("background_color",), unreal.LinearColor(*bg))
    set_prop(button, "bIsVariable", True)
    caption = make_text(tree, name + "Text", words, size, (0.95, 0.97, 0.95, 1))
    button.add_child(caption)
    return button


def make_border(tree, name, color):
    border = unreal.new_object(unreal.Border, tree, name)
    border.set_editor_property("brush_color", unreal.LinearColor(*color))
    set_prop(border, "bIsVariable", True)
    return border


def ensure_widget(name):
    path = UI + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    factory = unreal.WidgetBlueprintFactory()
    set_prop(factory, ("root_widget_class", "RootWidgetClass"), unreal.CanvasPanel.static_class())
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    widget = tools.create_asset(name, UI, unreal.WidgetBlueprint, factory)
    if widget is None:
        raise RuntimeError("missing " + name)
    return widget


def canvas_of(widget, path):
    tree = widget_tree(widget, path)
    loose = [obj for obj in objects_of(unreal.Widget) if obj.get_outer() == tree and obj.get_parent() is None]
    log("roots " + ", ".join(obj.get_class().get_name() + ":" + obj.get_name() for obj in loose))
    for obj in loose:
        if isinstance(obj, unreal.CanvasPanel):
            return tree, obj
    if not loose:
        raise RuntimeError("no root " + path)
    host = loose[0]
    canvas = unreal.new_object(unreal.CanvasPanel, tree, "Place")
    slot = host.add_child(canvas)
    try:
        size = slot.get_editor_property("size")
        size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
        slot.set_editor_property("size", size)
    except Exception as error:
        log("fill slot skipped " + str(error).splitlines()[0])
    return tree, canvas


def import_texture():
    path = UI + "/T_MenuMonitor"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.EditorAssetLibrary.load_asset(path)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", JPG)
    task.set_editor_property("destination_path", UI)
    task.set_editor_property("destination_name", "T_MenuMonitor")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = unreal.EditorAssetLibrary.load_asset(path)
    if texture is None:
        raise RuntimeError("texture import failed")
    log("imported T_MenuMonitor")
    return texture


def build_boot():
    widget = ensure_widget("WBP_Boot")
    path = UI + "/WBP_Boot"
    tree, root = canvas_of(widget, path)
    black = make_border(tree, "BootBlack", (0, 0, 0, 1))
    place(root.add_child(black), FILL, 0)
    bios = make_text(tree, "TxtBios", "A.R.T.E.M. BIOS\nMemory check OK\nBooting A.R.T.E.M. OS...", 28, (0.55, 0.85, 0.55, 1))
    place(root.add_child(bios), anchors((0.08, 0.12), (0.7, 0.42)), 1)
    logo = make_text(tree, "TxtLogo", "A.R.T.E.M. OS", 42, (0.75, 0.9, 0.75, 1))
    logo.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    place(root.add_child(logo), anchors((0.08, 0.34), (0.7, 0.48)), 1)
    bar = unreal.new_object(unreal.ProgressBar, tree, "BarBoot")
    set_prop(bar, "bIsVariable", True)
    bar.set_editor_property("percent", 0.0)
    bar.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    place(root.add_child(bar), anchors((0.08, 0.52), (0.55, 0.58)), 1)
    log("WBP_Boot")
    return widget


def build_menu(texture):
    widget = ensure_widget("WBP_MainMenu")
    path = UI + "/WBP_MainMenu"
    tree, root = canvas_of(widget, path)
    image = unreal.new_object(unreal.Image, tree, "ImgMenu")
    image.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    brush = unreal.SlateBrush()
    brush.set_editor_property("resource_object", texture)
    image.set_editor_property("brush", brush)
    place(root.add_child(image), FILL, 0)
    hits = (
        ("BtnNight", (0.20, 0.22), (0.52, 0.29)),
        ("BtnAbout", (0.20, 0.31), (0.52, 0.38)),
        ("BtnSet", (0.20, 0.40), (0.52, 0.47)),
        ("BtnQuit", (0.20, 0.50), (0.52, 0.57)),
    )
    for name, amin, amax in hits:
        button = make_button(tree, name, "", 12, (0, 0, 0, 0.01))
        place(root.add_child(button), anchors(amin, amax), 2)
    sheet = make_border(tree, "Sheet", (0.93, 0.94, 0.90, 0.94))
    sheet.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    place(root.add_child(sheet), anchors((0.53, 0.22), (0.80, 0.74)), 3)
    box = unreal.new_object(unreal.VerticalBox, tree, "SheetBox")
    sheet.set_content(box)
    box.add_child(make_text(tree, "TxtTitle", "", 22, (0.1, 0.1, 0.12, 1)))
    box.add_child(make_text(tree, "TxtBody", "", 16, (0.12, 0.12, 0.14, 1)))
    box.add_child(make_text(tree, "LblSound", "Звук", 16, (0.1, 0.1, 0.12, 1)))
    sound = unreal.new_object(unreal.Slider, tree, "SldSound")
    set_prop(sound, "bIsVariable", True)
    sound.set_editor_property("min_value", 0.0)
    sound.set_editor_property("max_value", 100.0)
    sound.set_editor_property("value", 50.0)
    box.add_child(sound)
    box.add_child(make_text(tree, "LblMouse", "Чувствительность мыши", 16, (0.1, 0.1, 0.12, 1)))
    mouse = unreal.new_object(unreal.Slider, tree, "SldMouse")
    set_prop(mouse, "bIsVariable", True)
    mouse.set_editor_property("min_value", 0.0)
    mouse.set_editor_property("max_value", 100.0)
    mouse.set_editor_property("value", 50.0)
    box.add_child(mouse)
    box.add_child(make_button(tree, "BtnYes", "Закрыть", 16, (0.2, 0.35, 0.55, 1)))
    box.add_child(make_button(tree, "BtnNo", "Отмена", 16, (0.45, 0.45, 0.48, 1)))
    log("WBP_MainMenu")
    return widget


def build_pause():
    widget = ensure_widget("WBP_Pause")
    path = UI + "/WBP_Pause"
    tree, root = canvas_of(widget, path)
    dim = make_border(tree, "Dim", (0, 0, 0, 0.55))
    place(root.add_child(dim), FILL, 0)
    panel = make_border(tree, "Panel", (0.90, 0.91, 0.88, 1))
    place(root.add_child(panel), anchors((0.34, 0.28), (0.66, 0.72)), 1)
    box = unreal.new_object(unreal.VerticalBox, tree, "PauseBox")
    panel.set_content(box)
    box.add_child(make_text(tree, "TxtPause", "Диспетчер задач", 22, (0.1, 0.1, 0.12, 1)))
    keys = unreal.new_object(unreal.VerticalBox, tree, "BoxKeys")
    set_prop(keys, "bIsVariable", True)
    box.add_child(keys)
    keys.add_child(make_button(tree, "BtnGo", "Продолжить", 18, (0.2, 0.38, 0.28, 1)))
    keys.add_child(make_button(tree, "BtnTune", "Настройки", 18, (0.25, 0.32, 0.48, 1)))
    keys.add_child(make_button(tree, "BtnBack", "В главное меню", 18, (0.35, 0.35, 0.38, 1)))
    tune = unreal.new_object(unreal.VerticalBox, tree, "BoxTune")
    set_prop(tune, "bIsVariable", True)
    tune.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    box.add_child(tune)
    tune.add_child(make_text(tree, "LblSoundP", "Звук", 16, (0.1, 0.1, 0.12, 1)))
    sound = unreal.new_object(unreal.Slider, tree, "SldSoundP")
    set_prop(sound, "bIsVariable", True)
    sound.set_editor_property("min_value", 0.0)
    sound.set_editor_property("max_value", 100.0)
    sound.set_editor_property("value", 50.0)
    tune.add_child(sound)
    tune.add_child(make_text(tree, "LblMouseP", "Чувствительность мыши", 16, (0.1, 0.1, 0.12, 1)))
    mouse = unreal.new_object(unreal.Slider, tree, "SldMouseP")
    set_prop(mouse, "bIsVariable", True)
    mouse.set_editor_property("min_value", 0.0)
    mouse.set_editor_property("max_value", 100.0)
    mouse.set_editor_property("value", 50.0)
    tune.add_child(mouse)
    tune.add_child(make_button(tree, "BtnShut", "Закрыть", 16, (0.25, 0.32, 0.48, 1)))
    log("WBP_Pause")
    return widget


def build_report():
    widget = ensure_widget("WBP_Report")
    path = UI + "/WBP_Report"
    tree, root = canvas_of(widget, path)
    black = make_border(tree, "ReportBlack", (0, 0, 0, 1))
    place(root.add_child(black), FILL, 0)
    title = make_text(tree, "TxtTitleR", "VERIFICATION COMPLETE", 32, (0.85, 0.95, 0.85, 1))
    place(root.add_child(title), anchors((0.12, 0.16), (0.88, 0.28)), 1)
    line_a = make_text(tree, "TxtLineA", "", 20, (0.8, 0.85, 0.8, 1))
    place(root.add_child(line_a), anchors((0.12, 0.30), (0.88, 0.38)), 1)
    line_b = make_text(tree, "TxtLineB", "", 20, (0.8, 0.85, 0.8, 1))
    place(root.add_child(line_b), anchors((0.12, 0.38), (0.88, 0.46)), 1)
    stats = make_text(tree, "TxtStats", "", 20, (0.9, 0.9, 0.9, 1))
    place(root.add_child(stats), anchors((0.12, 0.50), (0.7, 0.68)), 1)
    again = make_button(tree, "BtnAgain", "Заново", 18, (0.2, 0.38, 0.28, 1))
    place(root.add_child(again), anchors((0.12, 0.74), (0.36, 0.84)), 2)
    home = make_button(tree, "BtnHome", "В главное меню", 18, (0.25, 0.32, 0.48, 1))
    place(root.add_child(home), anchors((0.40, 0.74), (0.72, 0.84)), 2)
    log("WBP_Report")
    return widget


def rename_start():
    desk = unreal.EditorAssetLibrary.load_asset(UI + "/WBP_Desktop")
    tree = widget_tree(desk, UI + "/WBP_Desktop")
    for obj in objects_of(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() == "StartButtonText":
            obj.set_editor_property("text", "Пауза")
            log("Start button reads Пауза")
            return desk
    raise RuntimeError("StartButtonText missing")


def compile_and_save(asset):
    unreal.BlueprintEditorLibrary.compile_blueprint(asset)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("saved " + asset.get_name())


def main():
    open(LOG_PATH, "w", encoding="utf-8").close()
    texture = import_texture()
    assets = [build_boot(), build_menu(texture), build_pause(), build_report(), rename_start()]
    for asset in assets:
        compile_and_save(asset)
    log("widgets ready")


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
