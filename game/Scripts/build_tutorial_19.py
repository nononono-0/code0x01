# Slice 19. Tutorial window before the night, plus TUTORIAL.txt in the archive.
# Idempotent: widget is built once, functions are rebuilt, splices are guarded.
import sys
import traceback

import unreal

LOG_PATH = r"c:\cursor\code0x01\game\Saved\tutorial19.log"
SCRIPTS = r"c:\cursor\code0x01\game\Scripts"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CLASS = CHAR + ".BP_FirstPersonCharacter_C"
UI = "/Game/UI"
WIDGET = UI + "/WBP_Tutorial"
LIB = unreal.BlueprintEditorLibrary

PAPER = (0.97, 0.97, 0.95, 1.0)
INK = (0.04, 0.04, 0.04, 1.0)
RED = (0.78, 0.16, 0.14, 1.0)
WHITE = (0.96, 0.96, 0.94, 1.0)

# One text for the window and for TUTORIAL.txt. No long dash: Tiny5-Clean has none.
LINES = (
    "Ходи на WASD, смотри мышью. E у монитора - сесть, Esc - встать.",
    "ПКМ - видоискатель, колёсико - приблизить, ЛКМ - снимок предмета из подсказки.",
    "«Фоторедактор»: двигай «Яркость» и «Контраст», пока не проступят четыре цифры.",
    "«Терминал»: введи их и нажми Enter. Чужой код сбрасывает ночь. Время не возвращается.",
    "«Архив» пополняется после верного кода.",
    "«Нет сигнала» - кто-то вмешался в сеть, надо отпугнуть.",
)
TEXT = "\n".join(LINES)
ARCHIVE_NAME = "TUTORIAL.txt"


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def load_ns(filename, cut):
    source = open(SCRIPTS + "\\" + filename, encoding="utf-8").read()
    source = source[: source.rindex(cut)]
    space = {"__name__": filename}
    exec(compile(source, filename, "exec"), space)
    return space


WID = load_ns("build_menu_13_widgets.py", "\ntry:\n    main()")
LOGIC = load_ns("build_menu_13_logic.py", "\ntry:\n    repair()")


def linear(color):
    return unreal.LinearColor(color[0], color[1], color[2], color[3])


def set_words(block, words):
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)


def style_text(block, face, size, color, center=False):
    info = block.get_editor_property("font")
    info.set_editor_property("font_object", face)
    info.set_editor_property("size", int(size))
    try:
        info.set_editor_property("typeface_font_name", "Regular")
    except Exception:
        pass
    block.set_editor_property("font", info)
    slate = block.get_editor_property("color_and_opacity")
    slate.set_editor_property("specified_color", linear(color))
    block.set_editor_property("color_and_opacity", slate)
    block.set_editor_property(
        "justification", unreal.TextJustify.CENTER if center else unreal.TextJustify.LEFT
    )
    try:
        block.set_editor_property("auto_wrap_text", True)
    except Exception:
        pass


def paint_tint(button, color):
    style = button.get_editor_property("widget_style")
    for name in ("normal", "hovered", "pressed", "disabled"):
        brush = style.get_editor_property(name)
        tint = brush.get_editor_property("tint_color")
        tint.set_editor_property("specified_color", linear(color))
        brush.set_editor_property("tint_color", tint)
        style.set_editor_property(name, brush)
    style.set_editor_property("normal_padding", unreal.Margin(10, 4, 10, 4))
    style.set_editor_property("pressed_padding", unreal.Margin(10, 4, 10, 4))
    button.set_editor_property("widget_style", style)


def build_widget():
    face = unreal.load_object(None, "/Game/UI/Fonts/Tiny5Font.Tiny5Font")
    if face is None:
        raise RuntimeError("Tiny5Font missing")
    if unreal.EditorAssetLibrary.does_asset_exist(WIDGET):
        unreal.EditorAssetLibrary.delete_asset(WIDGET)
    widget = WID["ensure_widget"]("WBP_Tutorial")
    tree, root = WID["canvas_of"](widget, WIDGET)
    fill = WID["FILL"]
    anchors = WID["anchors"]
    place = WID["place"]

    dim = WID["make_border"](tree, "TutDim", (0.0, 0.0, 0.0, 0.55))
    place(root.add_child(dim), fill, 0)

    window = WID["make_border"](tree, "TutWin", PAPER)
    window.set_editor_property("padding", unreal.Margin(28, 16, 28, 22))
    place(root.add_child(window), anchors((0.12, 0.08), (0.88, 0.92)), 1)

    column = unreal.new_object(unreal.VerticalBox, tree, "TutBox")
    window.set_content(column)

    bar = unreal.new_object(unreal.HorizontalBox, tree, "TutBar")
    column.add_child(bar)
    title = WID["make_text"](tree, "TutTitle", "Обучение", 38, INK)
    style_text(title, face, 38, INK)
    title_slot = bar.add_child(title)
    size = title_slot.get_editor_property("size")
    size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
    size.set_editor_property("value", 1.0)
    title_slot.set_editor_property("size", size)
    title_slot.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)

    close = WID["make_button"](tree, "BtnTutClose", "X", 28, RED)
    paint_tint(close, RED)
    caption = close.get_content()
    style_text(caption, face, 28, WHITE, center=True)
    close_slot = bar.add_child(close)
    close_slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_RIGHT)
    close_slot.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)

    body = WID["make_text"](tree, "TxtTutBody", TEXT, 30, INK)
    style_text(body, face, 30, INK)
    body_slot = column.add_child(body)
    body_slot.set_editor_property("padding", unreal.Margin(0, 18, 0, 0))
    log("tutorial widget built")
    WID["compile_and_save"](widget)
    return widget


# ---------------------------------------------------------------- character

def character():
    return unreal.EditorAssetLibrary.load_asset(CHAR)


def members():
    blueprint = character()
    kind = LIB.get_object_reference_type(unreal.EditorAssetLibrary.load_blueprint_class(WIDGET))
    LOGIC["ensure_member"](blueprint, "TutorialWidget", kind)
    LOGIC["ensure_member"](blueprint, "bTutorial", LOGIC["basic"]("bool"))
    LOGIC["ensure_member"](blueprint, "HoldTutClose", LOGIC["basic"]("bool"))


def build_open():
    blueprint = character()
    ed = LOGIC["clear_function"](blueprint, "OpenTutorial")
    L = LOGIC
    fan = L["Fan"]([ed.find_graph_entry_pin()])
    fan = L["ensure_widget"](ed, fan, "TutorialWidget", WIDGET + ".WBP_Tutorial_C", 90)
    fan.to(L["set_var"](ed, "PauseBegan", L["now_pin"](ed)))
    fan.to(L["timer_clear"](ed, "TickNight"))
    fan.to(L["timer_clear"](ed, "NightDefeat"))
    fan.to(L["set_var"](ed, "GamePhase", L["lit_int"](ed, 2)))
    move, look = L["ignore_pair"](ed, True)
    fan.to(move)
    fan.to(look)
    fan.to(L["set_var"](ed, "bPauseLocked", L["lit_bool"](ed, True)))
    cursor, mode = L["cursor_and_mode"](ed, True, False)
    fan.to(cursor)
    fan.to(mode)
    fan.to(L["show_var"](ed, "TutorialWidget", True))
    fan.to(L["set_var"](ed, "HoldTutClose", L["lit_bool"](ed, True)))
    fan.to(L["set_var"](ed, "bTutorial", L["lit_bool"](ed, True)))
    log("OpenTutorial built")


def build_close():
    blueprint = character()
    ed = LOGIC["clear_function"](blueprint, "CloseTutorial")
    L = LOGIC
    fan = L["Fan"]([ed.find_graph_entry_pin()])
    fan.to(L["set_var"](ed, "bTutorial", L["lit_bool"](ed, False)))
    fan.to(L["hide_widget"](ed, "TutorialWidget"))
    fan.to(L["call"](ed, CLASS + ":ResumeNight"))
    log("CloseTutorial built")


def build_poll():
    blueprint = character()
    ed = LOGIC["clear_function"](blueprint, "PollTutorial")
    L = LOGIC
    L["index_getters"](ed)
    branch = ed.add_branch_node()
    L["connect"](L["get_var"](ed, "bTutorial"), branch.find_condition_pin())
    L["connect"](ed.find_graph_entry_pin(), branch.find_execute_pin())
    parent = L["get_var"](ed, "TutorialWidget")
    yes, miss = L["click_step"](ed, L["Fan"]([branch.find_then_pin()]), parent, "BtnTutClose", "HoldTutClose")
    yes.to(L["call"](ed, CLASS + ":CloseTutorial"))
    controller = L["player_controller"](ed)
    key = L["call"](ed, "/Script/Engine.PlayerController.WasInputKeyJustPressed")
    L["connect"](L["result_pin"](controller), L["pin_named"](key, "self"))
    L["set_value"](key, "Key", "Enter")
    on_key = ed.add_branch_node()
    L["connect"](L["result_pin"](key), on_key.find_condition_pin())
    miss.to(on_key)
    L["connect"](on_key.find_then_pin(), L["call"](ed, CLASS + ":CloseTutorial").find_execute_pin())
    log("PollTutorial built")


def graph_calls(ed, name):
    for node in LOGIC["all_nodes"](ed):
        if str(node.get_node_title()) == name:
            return True
    return False


def splice_start_night():
    blueprint = character()
    ed = LOGIC["editor_of"](blueprint, "StartNight")
    if graph_calls(ed, "OpenTutorial"):
        log("StartNight already opens the tutorial")
        return
    tail = None
    for node in LOGIC["all_nodes"](ed):
        if str(node.get_node_title()) != "TickNight":
            continue
        then = node.find_then_pin()
        if then.is_valid() and not list(then.list_connected_pins()):
            tail = then
    if tail is None:
        raise RuntimeError("StartNight tail (TickNight) not found")
    LOGIC["connect"](tail, LOGIC["call"](ed, CLASS + ":OpenTutorial").find_execute_pin())
    log("StartNight opens the tutorial")


def splice_poll_shell():
    blueprint = character()
    ed = LOGIC["editor_of"](blueprint, "PollShell")
    if graph_calls(ed, "PollTutorial"):
        log("PollShell already polls the tutorial")
        return
    entry = ed.find_graph_entry_pin()
    linked = list(entry.list_connected_pins())
    nxt = linked[0] if linked else None
    if nxt is not None:
        entry.break_pin_links()
    called = LOGIC["call"](ed, CLASS + ":PollTutorial")
    LOGIC["connect"](entry, called.find_execute_pin())
    if nxt is not None:
        LOGIC["connect"](called.find_then_pin(), nxt)
    log("PollShell polls the tutorial first")


def compile_character(label):
    ok = LIB.compile_blueprint(character())
    log("character compile {0} {1}".format(label, ok))
    if not ok:
        raise RuntimeError("character compile failed " + label)
    unreal.EditorAssetLibrary.save_loaded_asset(character())


# ------------------------------------------------------------------ archive

def archive():
    path = UI + "/WBP_Desktop"
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() == "File0":
            set_words(obj.get_content(), ARCHIVE_NAME)
            obj.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
            log("File0 label " + ARCHIVE_NAME)
    ok = LIB.compile_blueprint(asset)
    log("desktop compile " + str(ok))
    unreal.EditorAssetLibrary.save_loaded_asset(asset)

    blueprint = character()
    refresh = LOGIC["editor_of"](blueprint, "RefreshArchive")
    done = False
    for node in LOGIC["all_nodes"](refresh):
        if node.get_name() == "K2Node_CallFunction_0" and str(node.get_node_title()) == "SetVisibility":
            LOGIC["set_value"](node, "InVisibility", "Visible")
            done = True
    if not done:
        raise RuntimeError("RefreshArchive File0 node not found")
    log("RefreshArchive keeps File0 visible")

    show = LOGIC["editor_of"](blueprint, "ShowLog")
    changed = 0
    for node in LOGIC["all_nodes"](show):
        if "MakeLiteralString" not in str(node.get_node_title()) and "Make Literal String" not in str(node.get_node_title()):
            continue
        for pin in node.list_input_pins():
            try:
                current = str(pin.get_pin_value())
            except Exception:
                continue
            if current.startswith("Расхождение") or current.startswith(LINES[0][:12]):
                pin.set_pin_value(TEXT)
                changed += 1
    log("ShowLog index 0 now tutorial text, nodes changed " + str(changed))
    if changed != 1:
        raise RuntimeError("expected one BOOT literal, got " + str(changed))


def main():
    open(LOG_PATH, "w", encoding="utf-8").close()
    if not unreal.EditorAssetLibrary.does_asset_exist(WIDGET):
        build_widget()
    members()
    compile_character("members")
    build_open()
    build_close()
    compile_character("open and close")
    build_poll()
    compile_character("poll")
    splice_start_night()
    splice_poll_shell()
    compile_character("splices")
    archive()
    compile_character("archive")
    log("tutorial ready")


try:
    main()
except Exception:
    log(traceback.format_exc())
    raise
