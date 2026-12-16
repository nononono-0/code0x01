# Slice 14. Hint ladder C -> B -> A, archive logs 6-10. No hint+.
import sys
import traceback

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG_PATH = r"c:\cursor\code0x01\game\Saved\hints14.log"
CHAR_PATH = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CHAR_CLASS = CHAR_PATH + ".BP_FirstPersonCharacter_C"
LIB = unreal.BlueprintEditorLibrary

HINTS = {
    "vhs": (
        "На тумбе под телевизором кассета с большим окошком и широкой лентой.",
        "Хранит чужие вечера и перематывается вручную.",
        "Д.: запись лежит там, где мы смотрели кино.",
    ),
    "radio": (
        "На подоконнике коробка со шкалой частот и антенной.",
        "Ловит голоса, которых нет в эфире.",
        "Д.: оставил приёмник у окна, там лучше сигнал.",
    ),
    "kettle": (
        "На кухонной тумбе стоит чайник: носик, крышка и шнур.",
        "Греет воду и щёлкает, когда она готова.",
        "Д.: ставлю воду и снова за код.",
    ),
    "frame": (
        "На полке над диваном стоит рамка со снимком.",
        "Один снимок, который не убирают с полки.",
        "Д.: этот снимок стоял здесь ещё до меня.",
    ),
    "cactus": (
        "На подоконнике кухни колючее растение в маленьком горшке.",
        "Живёт без воды и не просит внимания.",
        "Д.: забыл полить, ему всё равно.",
    ),
    "calendar": (
        "В прихожей на стене календарь с числами по неделям.",
        "Показывает, какое сегодня число.",
        "Д.: число на стене я так и не перелистнул.",
    ),
    "clock": (
        "На стене над столом круглые часы со стрелками.",
        "Единственное, что идёт против вас.",
        "Д.: время я оставил на стене, не в системе.",
    ),
    "panel": (
        "В прихожей на стене серая дверца с рубильниками.",
        "Выключишь его, погаснет всё.",
        "Д.: питание симуляции идёт отсюда.",
    ),
    "cds": (
        "На тумбе у телевизора стопка блестящих дисков.",
        "Хранят музыку и программы, а на ребре ничего не написано.",
        "Д.: копию модуля я записал на болванку.",
    ),
    "silhouette": (
        "Во дворе под фонарём тёмная фигура в человеческий рост.",
        "Внешнее подключение ждёт под фонарём.",
        "",
    ),
}

LOGS = (
    ("BOOT_0x01.sys", "Расхождение контрольных сумм. Калибровка 5 опорных точек до 06:00. При несовпадении данных цикл будет перезапущен."),
    ("NOTE_19_10_04.txt", "...свет вырубили на весь подъезд. Что успел сохранить, сохранил. Сосед снизу опять жаловался на шум. Д.В."),
    ("LIST.txt", "Купить: две лампочки, чай, плёнку на 36. Не забыть оплатить интернет за ноябрь."),
    ("MSG_ARCHIVE.dat", "[Guest]: Как тесты? [Den_V]: Тихо. Он ни разу не спросил, почему не выходит из дома. [Guest]: Кто «он»? [Den_V]: Давай без вопросов. Главное, что работает."),
    ("SENSORS.inf", "Датчик входной двери: нет ответа. Датчик лестничной клетки: нет ответа. Датчик окна: норма."),
    ("SESS_LOG.sys", "В сети новый пользователь Den_V. Канал: наружный, сектор двора."),
    ("MEM_DUMP_06.txt", "Заметил: он тоже любит тишину по ночам. Совпадение, наверное. Температура в подвале растёт."),
    ("MODULE_SPEC.doc", "A.R.T.E.M. Статус: активен. Без перезагрузки: 1094 дня."),
    ("CHAT_LIVE_2007.log", "[Den_V]: Он до сих пор ничего не заметил. [Guest]: Кластер греется, решай до утра. [Den_V]: Знаю."),
    ("TARGET_10.sys", "9 из 10 подтверждены. Требуется фиксация внешнего оператора: двор, под фонарём."),
    ("VERIFIED_SELF.dat", "На снимке лицо. Карточка ОБЪЕКТ: A.R.T.E.M. / СЛЕПОК СОЗНАНИЯ #01. [Den_V]: Привет. Я не буду тебя выключать."),
)


def log(message):
    line = str(message)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def character():
    return unreal.EditorAssetLibrary.load_asset(CHAR_PATH)


def editor_of(name):
    return unreal.BlueprintGraphEditor.get_graph_editor_by_name(character(), name)


def mentions(name, needle):
    if desk.graph_mentions(editor_of(name), needle):
        return True
    editor = editor_of(name)
    for node in desk.all_nodes(editor):
        for pin in list(node.list_input_pins()) + list(node.list_output_pins()):
            try:
                default = str(pin.get_default_value())
            except Exception:
                default = ""
            if needle in default:
                return True
    return False


def tree_widgets(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    found = {}
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree:
            found[obj.get_name()] = obj
    return asset, tree, found


def set_words(block, words):
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)


def mark_variable(widget):
    desk.set_prop(widget, "bIsVariable", True)


def place(widget, amin, amax, alignment, offsets):
    slot = widget.slot
    anchors = unreal.Anchors()
    anchors.set_editor_property("minimum", unreal.Vector2D(amin[0], amin[1]))
    anchors.set_editor_property("maximum", unreal.Vector2D(amax[0], amax[1]))
    data = unreal.AnchorData()
    data.set_editor_property("anchors", anchors)
    data.set_editor_property("alignment", unreal.Vector2D(alignment[0], alignment[1]))
    data.set_editor_property("offsets", unreal.Margin(offsets[0], offsets[1], offsets[2], offsets[3]))
    slot.set_editor_property("layout_data", data)


def save_asset(asset, label):
    compiled = LIB.compile_blueprint(asset)
    log("{0} compile {1}".format(label, compiled))
    if not compiled:
        raise RuntimeError(label + " did not compile")
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log(label + " saved")


def copy_font(source, target):
    try:
        target.set_editor_property("font", source.get_editor_property("font"))
        target.set_editor_property("color_and_opacity", source.get_editor_property("color_and_opacity"))
    except Exception as error:
        log("font skipped " + str(error).splitlines()[0])


def prepare_hint_widget():
    asset, tree, found = tree_widgets("/Game/UI/WBP_TermHint")
    if "HintHost" in found:
        log("HintHost kept")
        return
    line = found["Line"]
    line.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    if "HintLive" in found:
        found["HintLive"].set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    host = unreal.new_object(unreal.Button, tree, "HintHost")
    desk.set_prop(host, ("is_focusable", "IsFocusable"), False)
    host.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    block = unreal.new_object(unreal.TextBlock, tree, "HintHostText")
    block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    block.set_editor_property("auto_wrap_text", True)
    copy_font(line, block)
    host.add_child(block)
    slot = line.get_parent().add_child(host)
    slot.set_editor_property("layout_data", line.slot.get_editor_property("layout_data"))
    log("added HintHost")
    save_asset(asset, "TermHint")


def prepare_archive():
    asset, tree, found = tree_widgets("/Game/UI/WBP_Desktop")
    body = found["FileBody"]
    body.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    if "LogHost" in found and "File6" in found:
        log("archive widgets kept")
        return
    if "LogBody" not in found:
        block = unreal.new_object(unreal.TextBlock, tree, "LogBody")
        block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        block.set_editor_property("auto_wrap_text", True)
        copy_font(body, block)
        set_words(block, str(body.get_editor_property("text")))
        slot = body.get_parent().add_child(block)
        desk.set_prop(slot, "padding", unreal.Margin(12, 8, 12, 8))
        desk.set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        desk.set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        size = unreal.SlateChildSize()
        size.set_editor_property("value", 1.0)
        size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
        desk.set_prop(slot, "size", size)
        log("added LogBody")
    if "LogHost" not in found:
        host = unreal.new_object(unreal.Button, tree, "LogHost")
        desk.set_prop(host, ("is_focusable", "IsFocusable"), False)
        host.set_editor_property("visibility", unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
        block = unreal.new_object(unreal.TextBlock, tree, "LogHostText")
        block.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        block.set_editor_property("auto_wrap_text", True)
        copy_font(body, block)
        set_words(block, str(body.get_editor_property("text")))
        host.add_child(block)
        slot = body.get_parent().add_child(host)
        desk.set_prop(slot, "padding", unreal.Margin(12, 8, 12, 8))
        desk.set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        desk.set_prop(slot, "vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        size = unreal.SlateChildSize()
        size.set_editor_property("value", 1.0)
        size.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
        desk.set_prop(slot, "size", size)
        if "LogBody" in found:
            found["LogBody"].set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        log("added LogHost")
    icon = found["IconArchive"]
    icon.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    set_words(found["IconArchiveText"], "Архив")
    place(icon, (0.5, 0.34), (0.5, 0.34), (0.5, 0.5), (0, 170, 210, 120))
    file_list = found["FileList"]
    sample = found["File5Text"]
    for index in range(6, 11):
        name = "File{0}".format(index)
        if name not in found:
            button = unreal.new_object(unreal.Button, tree, name)
            mark_variable(button)
            desk.set_prop(button, ("is_focusable", "IsFocusable"), False)
            caption = unreal.new_object(unreal.TextBlock, tree, name + "Text")
            caption.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
            button.add_child(caption)
            slot = file_list.add_child(button)
            desk.set_prop(slot, "padding", unreal.Margin(8, 2, 8, 2))
            desk.set_prop(slot, "horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
            found[name] = button
            found[name + "Text"] = caption
            log("added " + name)
        set_words(found[name + "Text"], LOGS[index][0])
        try:
            found[name + "Text"].set_editor_property("font", sample.get_editor_property("font"))
            found[name + "Text"].set_editor_property("color_and_opacity", sample.get_editor_property("color_and_opacity"))
        except Exception as error:
            log("file font skipped " + str(error).splitlines()[0])
    save_asset(asset, "Desktop")


def literal_string(editor, text):
    return desk.literal_string(editor, text)


def literal_int(editor, number):
    return desk.literal_int(editor, number)


def get_var(editor, name):
    return desk.get_var(editor, name)


def call(editor, path):
    return desk.call(editor, path)


def result_pin(node):
    return desk.result_pin(node)


def connect(source, target):
    desk.connect(source, target)


def build_hint_line():
    if "HintLine" in desk.graph_names(character()):
        count = len(desk.all_nodes(editor_of("HintLine")))
        log("HintLine nodes {0}".format(count))
        if count > 20:
            log("HintLine kept")
            return
    editor = desk.clear_function(character(), "HintLine")
    desk_add = getattr(editor, "add_graph_output_parameter")
    try:
        desk_add("Line", desk.basic("string"))
    except Exception as error:
        log("HintLine output kept " + str(error).splitlines()[0][:160])
    editor = editor_of("HintLine")
    ident = call(editor, "/Script/Engine.KismetArrayLibrary.Array_Get")
    connect(get_var(editor, "DeckIds"), desk.first_pin(ident, ("TargetArray",), True))
    connect(get_var(editor, "StageIndex"), desk.first_pin(ident, ("Index",), True))
    ident_pin = result_pin(ident)
    errors = get_var(editor, "ErrorCount")
    pending = editor.find_graph_entry_pin()
    for key, texts in HINTS.items():
        same = call(editor, "/Script/Engine.KismetStringLibrary.EqualEqual_StrStr")
        connect(ident_pin, desk.pin_named(same, "A"))
        connect(literal_string(editor, key), desk.pin_named(same, "B"))
        choice = editor.add_branch_node()
        connect(result_pin(same), choice.find_condition_pin())
        connect(pending, choice.find_execute_pin())
        hard = call(editor, "/Script/Engine.KismetMathLibrary.GreaterEqual_IntInt")
        connect(errors, desk.pin_named(hard, "A"))
        connect(literal_int(editor, 2), desk.pin_named(hard, "B"))
        tier = editor.add_branch_node()
        connect(result_pin(hard), tier.find_condition_pin())
        connect(choice.find_then_pin(), tier.find_execute_pin())
        easy = texts[0]
        middle = texts[1]
        cryptic = texts[2] if texts[2] else texts[1]
        ret_a = editor.add_return_node()
        connect(literal_string(editor, easy), desk.first_pin(ret_a, ("Line",), True))
        connect(tier.find_then_pin(), ret_a.find_execute_pin())
        mid = call(editor, "/Script/Engine.KismetMathLibrary.GreaterEqual_IntInt")
        connect(errors, desk.pin_named(mid, "A"))
        connect(literal_int(editor, 1), desk.pin_named(mid, "B"))
        tier_b = editor.add_branch_node()
        connect(result_pin(mid), tier_b.find_condition_pin())
        connect(tier.find_else_pin(), tier_b.find_execute_pin())
        ret_b = editor.add_return_node()
        connect(literal_string(editor, middle), desk.first_pin(ret_b, ("Line",), True))
        connect(tier_b.find_then_pin(), ret_b.find_execute_pin())
        ret_c = editor.add_return_node()
        connect(literal_string(editor, cryptic), desk.first_pin(ret_c, ("Line",), True))
        connect(tier_b.find_else_pin(), ret_c.find_execute_pin())
        pending = choice.find_else_pin()
    ret = editor.add_return_node()
    connect(literal_string(editor, ""), desk.first_pin(ret, ("Line",), True))
    connect(pending, ret.find_execute_pin())
    log("HintLine built")


NODE_NAMES = {}


def remember_nodes(editor, context_pin):
    for item in editor.list_available_nodes([context_pin]):
        NODE_NAMES[str(item)] = str(item)


def node_named(editor, title_part, context_pin):
    found = None
    for name in NODE_NAMES:
        if name.endswith(title_part):
            found = name
            break
    if found is None:
        remember_nodes(editor, context_pin)
        for name in NODE_NAMES:
            if name.endswith(title_part):
                found = name
                break
    if found is None:
        raise RuntimeError("no node " + title_part)
    node = editor.create_node_from_name(found, unreal.Vector2D(0, 0), [context_pin])
    if node is None:
        raise RuntimeError("create failed " + found)
    return node


def text_from_host(editor, host_pin):
    content = call(editor, "/Script/UMG.ContentWidget.GetContent")
    connect(host_pin, desk.pin_named(content, "self"))
    content_pin = result_pin(content)
    cast = editor.create_node_from_name(
        "Утилиты|Casting|CastToTextBlock", unreal.Vector2D(0, 0), [content_pin]
    )
    if cast is None:
        raise RuntimeError("CastToTextBlock missing")
    obj = desk.try_pin(cast, "Object", True)
    if obj is not None and not list(obj.list_connected_pins()):
        connect(content_pin, obj)
    text_pin = None
    for pin in cast.list_output_pins():
        if str(pin.get_pin_name()) not in ("then", "CastFailed"):
            text_pin = pin
    if text_pin is None:
        raise RuntimeError("cast has no text pin")
    return cast, text_pin


def patch_apply_prompt():
    if mentions("ApplyPrompt", "Cast To TextBlock"):
        log("ApplyPrompt already sets the hint text")
        return
    editor = editor_of("ApplyPrompt")
    show = None
    hinted = None
    for node in desk.all_nodes(editor):
        title = str(node.get_node_title())
        if title == "SetVisibility":
            show = node
        if title == "HintLine":
            hinted = node
    if show is None:
        raise RuntimeError("ApplyPrompt has no SetVisibility")
    term = editor.add_get_member_variable_node("TermHint")
    term_pin = result_pin(term)
    vis_self = desk.pin_named(show, "self")
    if not list(vis_self.list_connected_pins()):
        connect(term_pin, vis_self)
    if hinted is None:
        hinted = call(editor, CHAR_CLASS + ":HintLine")
    widget_cast = editor.create_node_from_name(
        "Утилиты|Casting|CastToWBP_TermHint", unreal.Vector2D(0, 0), [term_pin]
    )
    if widget_cast is None:
        raise RuntimeError("CastToWBP_TermHint missing")
    obj = desk.try_pin(widget_cast, "Object", True)
    if obj is not None and not list(obj.list_connected_pins()):
        connect(term_pin, obj)
    as_widget = None
    for pin in widget_cast.list_output_pins():
        if "As" in str(pin.get_pin_name()):
            as_widget = pin
    if as_widget is None:
        raise RuntimeError("hint cast has no object output")
    host = node_named(editor, "ПолучитьHintHost", as_widget)
    host_self = desk.try_pin(host, "self", True)
    if host_self is not None and not list(host_self.list_connected_pins()):
        connect(as_widget, host_self)
    text_cast, text_pin = text_from_host(editor, result_pin(host))
    setter = call(editor, "/Script/UMG.TextBlock.SetText")
    connect(text_pin, desk.pin_named(setter, "self"))
    converted = call(editor, "/Script/Engine.KismetTextLibrary.Conv_StringToText")
    connect(result_pin(hinted), desk.first_pin(converted, ("InString",), True))
    connect(result_pin(converted), desk.pin_named(setter, "InText"))
    connect(show.find_then_pin(), widget_cast.find_execute_pin())
    connect(widget_cast.find_then_pin(), text_cast.find_execute_pin())
    connect(text_cast.find_then_pin(), setter.find_execute_pin())
    log("ApplyPrompt sets hint text from HintLine")


def build_raise():
    if "RaiseArchive" in desk.graph_names(character()) and mentions("RaiseArchive", "ArchiveDepth"):
        log("RaiseArchive kept")
        return
    editor = desk.clear_function(character(), "RaiseArchive")
    greater = call(editor, "/Script/Engine.KismetMathLibrary.Greater_IntInt")
    connect(get_var(editor, "StageIndex"), desk.pin_named(greater, "A"))
    connect(get_var(editor, "ArchiveDepth"), desk.pin_named(greater, "B"))
    branch = editor.add_branch_node()
    connect(result_pin(greater), branch.find_condition_pin())
    connect(editor.find_graph_entry_pin(), branch.find_execute_pin())
    stored = editor.add_set_member_variable_node("ArchiveDepth")
    connect(get_var(editor, "StageIndex"), desk.pin_named(stored, "ArchiveDepth"))
    connect(branch.find_then_pin(), stored.find_execute_pin())
    log("RaiseArchive built")


def insert_call_first(graph_name, function_name):
    if mentions(graph_name, function_name):
        log(graph_name + " already calls " + function_name)
        return
    editor = editor_of(graph_name)
    entry = editor.find_graph_entry_pin()
    linked = list(entry.list_connected_pins())
    nxt = linked[0] if linked else None
    if nxt is not None:
        entry.break_pin_links()
    called = call(editor, CHAR_CLASS + ":" + function_name)
    connect(entry, called.find_execute_pin())
    if nxt is not None:
        connect(called.find_then_pin(), nxt)
    log(graph_name + " calls " + function_name)


def zero_depth_on_start():
    if mentions("StartNight", "ArchiveDepth"):
        log("StartNight already clears ArchiveDepth")
        return
    editor = editor_of("StartNight")
    target = None
    for node in desk.all_nodes(editor):
        if node.get_node_title() == "Set ErrorCount":
            target = node
    if target is None:
        raise RuntimeError("StartNight has no Set ErrorCount")
    then_pin = target.find_then_pin()
    linked = list(then_pin.list_connected_pins())
    nxt = linked[0] if linked else None
    if nxt is not None:
        then_pin.break_pin_links()
    stored = editor.add_set_member_variable_node("ArchiveDepth")
    connect(literal_int(editor, 0), desk.pin_named(stored, "ArchiveDepth"))
    connect(then_pin, stored.find_execute_pin())
    if nxt is not None:
        connect(stored.find_then_pin(), nxt)
    log("StartNight clears ArchiveDepth")


def build_show_archive():
    if "ShowArchive" in desk.graph_names(character()):
        log("ShowArchive kept")
        return
    editor = desk.clear_function(character(), "ShowArchive")
    desk_pin = get_var(editor, "DesktopWidget")
    window = node_named(editor, "ПолучитьWinArchive", desk_pin)
    self_pin = desk.try_pin(window, "self", True)
    if self_pin is not None and not list(self_pin.list_connected_pins()):
        connect(desk_pin, self_pin)
    shown = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result_pin(window), desk.pin_named(shown, "self"))
    desk.set_value(shown, "InVisibility", "Visible")
    connect(editor.find_graph_entry_pin(), shown.find_execute_pin())
    log("ShowArchive built")


def build_hide_archive():
    if "HideArchive" in desk.graph_names(character()):
        log("HideArchive kept")
        return
    editor = desk.clear_function(character(), "HideArchive")
    desk_pin = get_var(editor, "DesktopWidget")
    window = node_named(editor, "ПолучитьWinArchive", desk_pin)
    self_pin = desk.try_pin(window, "self", True)
    if self_pin is not None and not list(self_pin.list_connected_pins()):
        connect(desk_pin, self_pin)
    shown = call(editor, "/Script/UMG.Widget.SetVisibility")
    connect(result_pin(window), desk.pin_named(shown, "self"))
    desk.set_value(shown, "InVisibility", "Collapsed")
    connect(editor.find_graph_entry_pin(), shown.find_execute_pin())
    log("HideArchive built")


def build_show_log():
    if "ShowLog" in desk.graph_names(character()) and len(desk.all_nodes(editor_of("ShowLog"))) > 20:
        log("ShowLog kept")
        return
    editor = desk.clear_function(character(), "ShowLog")
    try:
        editor.add_graph_input_parameter("Index", desk.basic("int"))
    except Exception as error:
        log("ShowLog index kept " + str(error).splitlines()[0][:160])
    editor = editor_of("ShowLog")
    entry = editor.find_graph_entry_pin().get_owning_node()
    index_pin = entry.find_output_pin("Index")
    opened = call(editor, "/Script/Engine.KismetMathLibrary.Greater_IntInt")
    connect(index_pin, desk.pin_named(opened, "A"))
    connect(get_var(editor, "ArchiveDepth"), desk.pin_named(opened, "B"))
    branch = editor.add_branch_node()
    connect(result_pin(opened), branch.find_condition_pin())
    connect(editor.find_graph_entry_pin(), branch.find_execute_pin())
    desk_pin = get_var(editor, "DesktopWidget")
    host = node_named(editor, "ПолучитьLogHost", desk_pin)
    host_self = desk.try_pin(host, "self", True)
    if host_self is not None and not list(host_self.list_connected_pins()):
        connect(desk_pin, host_self)
    cast, text_pin = text_from_host(editor, result_pin(host))
    connect(branch.find_else_pin(), cast.find_execute_pin())
    pending = cast.find_then_pin()
    for index, (_name, words) in enumerate(LOGS):
        same = call(editor, "/Script/Engine.KismetMathLibrary.EqualEqual_IntInt")
        connect(index_pin, desk.pin_named(same, "A"))
        connect(literal_int(editor, index), desk.pin_named(same, "B"))
        choice = editor.add_branch_node()
        connect(result_pin(same), choice.find_condition_pin())
        connect(pending, choice.find_execute_pin())
        setter = call(editor, "/Script/UMG.TextBlock.SetText")
        connect(text_pin, desk.pin_named(setter, "self"))
        converted = call(editor, "/Script/Engine.KismetTextLibrary.Conv_StringToText")
        connect(literal_string(editor, words), desk.first_pin(converted, ("InString",), True))
        connect(result_pin(converted), desk.pin_named(setter, "InText"))
        connect(choice.find_then_pin(), setter.find_execute_pin())
        pending = choice.find_else_pin()
    log("ShowLog built")


def pressed_node(editor, desk_pin, marker):
    button = node_named(editor, marker, desk_pin)
    button_self = desk.try_pin(button, "self", True)
    if button_self is not None and not list(button_self.list_connected_pins()):
        connect(desk_pin, button_self)
    pressed = call(editor, "/Script/UMG.Button.IsPressed")
    connect(result_pin(button), desk.pin_named(pressed, "self"))
    return result_pin(pressed)


def build_poll_archive():
    if "PollArchive" in desk.graph_names(character()) and mentions("PollArchive", "File10"):
        log("PollArchive kept")
        return
    editor = desk.clear_function(character(), "PollArchive")
    desk_pin = get_var(editor, "DesktopWidget")
    pending = editor.find_graph_entry_pin()

    def on_press(marker, function_name, index=None):
        nonlocal pending
        flag = pressed_node(editor, desk_pin, marker)
        choice = editor.add_branch_node()
        connect(flag, choice.find_condition_pin())
        connect(pending, choice.find_execute_pin())
        called = call(editor, CHAR_CLASS + ":" + function_name)
        if index is not None:
            desk.set_value(called, "Index", str(index))
        connect(choice.find_then_pin(), called.find_execute_pin())
        pending = choice.find_else_pin()

    on_press("ПолучитьIconArchive", "ShowArchive")
    on_press("ПолучитьCloseArchive", "HideArchive")
    for index in range(11):
        on_press("ПолучитьFile{0}".format(index), "ShowLog", index)
    log("PollArchive built")


def attach_poll():
    if mentions("PollDesk", "PollArchive"):
        log("PollDesk already polls the archive")
        return
    editor = editor_of("PollDesk")
    free = None
    for node in desk.all_nodes(editor):
        if node.get_class().get_name() != "K2Node_IfThenElse":
            continue
        else_pin = node.find_else_pin()
        if else_pin.is_valid() and not list(else_pin.list_connected_pins()):
            free = else_pin
    if free is None:
        raise RuntimeError("PollDesk has no free else")
    called = call(editor, CHAR_CLASS + ":PollArchive")
    connect(free, called.find_execute_pin())
    log("PollDesk calls PollArchive")


def drop_scratch():
    names = desk.graph_names(character())
    if "Scratch14" not in names:
        return
    editor = editor_of("Scratch14")
    entry = editor.find_graph_entry_pin().get_owning_node().get_name()
    editor.remove_nodes([node for node in desk.all_nodes(editor) if node.get_name() != entry])
    log("Scratch14 cleared")


def run():
    open(LOG_PATH, "w", encoding="utf-8").write("")
    prepare_hint_widget()
    prepare_archive()
    drop_scratch()
    build_hint_line()
    save_asset(character(), "character-hints")
    patch_apply_prompt()
    build_raise()
    insert_call_first("UpdateStage", "RaiseArchive")
    zero_depth_on_start()
    build_show_archive()
    build_hide_archive()
    build_show_log()
    save_asset(character(), "character-logs")
    build_poll_archive()
    save_asset(character(), "character-poll-fn")
    attach_poll()
    save_asset(character(), "character-poll")
    log("done")


try:
    run()
except Exception:
    log(traceback.format_exc())
    raise
