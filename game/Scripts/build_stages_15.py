# Slice 15. Places the ten new photo targets and extends the night to ten stages.
import os
import sys
import traceback

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG_PATH = r"c:\cursor\code0x01\game\Saved\stages15.log"
CHAR_PATH = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
CHAR_CLASS = CHAR_PATH + ".BP_FirstPersonCharacter_C"
TARGET_CLASS_PATH = "/Game/FirstPerson/Blueprints/BP_PhotoTarget"
FBX_DIR = r"c:\cursor\code0x01\art\ps1\fbx"
CARD_DIR = r"c:\cursor\code0x01\game\SourceArt"
MESH_DIR = "/Game/Meshes/Ps1"
UI_DIR = "/Game/UI"
MATERIAL_PATH = "/Game/Materials/M_VertexUnlit"
LINES = []

# Index 0-8 apartment, 9 silhouette, 10-18 false. TryCapture treats index >= 10 as a false photo.
ROWS = (
    ("vhs", 0.25, 0.40, "exposure", "/Game/UI/T_VhsCard"),
    ("radio", 0.55, 0.30, "exposure", "/Game/UI/T_RadioCard"),
    ("frame", 0.35, 0.70, "spectrum", "/Game/UI/T_FrameCard"),
    ("kettle", 0.70, 0.45, "exposure", "/Game/UI/T_KettleCard"),
    ("clock", 0.90, 0.05, "stencil", "/Game/UI/T_ClockCard"),
    ("calendar", 0.05, 0.65, "spectrum", "/Game/UI/T_CalendarCard"),
    ("cds", 0.90, 0.90, "degauss", "/Game/UI/T_CdsCard"),
    ("cactus", 0.30, 0.05, "spectrum", "/Game/UI/T_CactusCard"),
    ("panel", 0.75, 0.80, "stencil", "/Game/UI/T_PanelCard"),
    ("silhouette", 0.20, 0.80, "degauss", "/Game/UI/T_SilhouetteCard"),
    ("tape", 0.60, 0.55, "exposure", "/Game/UI/T_TapeCard"),
    ("phone", 0.48, 0.15, "exposure", "/Game/UI/T_PhoneCard"),
    ("mug", 0.85, 0.60, "exposure", "/Game/UI/T_MugCard"),
    ("mirror", 0.15, 0.50, "exposure", "/Game/UI/T_MirrorCard"),
    ("alarm", 0.05, 0.20, "exposure", "/Game/UI/T_AlarmCard"),
    ("poster", 0.95, 0.35, "exposure", "/Game/UI/T_PosterCard"),
    ("books", 0.40, 0.95, "exposure", "/Game/UI/T_BooksCard"),
    ("ficus", 0.65, 0.05, "exposure", "/Game/UI/T_FicusCard"),
    ("meter", 0.05, 0.95, "exposure", "/Game/UI/T_MeterCard"),
)

DECK = ("vhs", "radio", "frame", "kettle", "clock", "calendar", "cds", "cactus", "panel")

# label, mesh, target id, yaw, location. Wall clock is not the desk timer.
# Spots sit next to the actors placed in slice 10, not inside them.
PLACEMENTS = (
    ("WallClock", "WallClock", "clock", -90, (415.0, 324.9, 191.0)),
    ("Calendar", "Calendar", "calendar", 0, (2.5, 440.0, 160.0)),
    ("Poster", "Poster", "poster", -90, (125.0, 585.7, 149.0)),
    ("Panel", "Panel", "panel", 0, (2.7, 370.0, 138.0)),
    ("Alarm", "Alarm", "alarm", 90, (366.0, 42.0, 48.0)),
    ("Ficus", "Ficus", "ficus", 180, (548.0, 120.0, 82.0)),
    ("Cds", "Cds", "cds", 0, (50.0, 150.0, 39.1)),
    ("Books", "Books", "books", 90, (275.0, 20.0, 153.0)),
    ("Cactus", "Cactus", "cactus", 180, (548.0, 430.0, 82.0)),
    ("Meter", "Meter", "meter", 90, (400.0, 353.5, 115.0)),
)

AFTERS = {
    4: "Точка 4 подтверждена.",
    5: "Точка 5 подтверждена.",
    6: "Точка 6 подтверждена.",
    7: "Точка 7 подтверждена.",
    8: "Точка 8 подтверждена.",
    9: "Точка 9 подтверждена. Последняя точка не в комнате.",
}

NEW_CARDS = (
    "T_ClockCard",
    "T_CalendarCard",
    "T_CdsCard",
    "T_CactusCard",
    "T_PanelCard",
    "T_AlarmCard",
    "T_PosterCard",
    "T_BooksCard",
    "T_FicusCard",
    "T_MeterCard",
)


def log(text):
    LINES.append(str(text))


def flush():
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write("\n".join(LINES))


def character():
    return unreal.EditorAssetLibrary.load_asset(CHAR_PATH)


def call_first(editor, paths):
    last = None
    for path in paths:
        try:
            return desk.call(editor, path)
        except RuntimeError as error:
            last = error
    raise last


def pin_text(pin):
    try:
        return str(pin.get_pin_value())
    except Exception:
        return ""


def import_cards():
    tasks = []
    for name in NEW_CARDS:
        filename = os.path.join(CARD_DIR, name + ".png")
        if not os.path.isfile(filename):
            raise RuntimeError("missing card " + filename)
        task = unreal.AssetImportTask()
        task.filename = filename
        task.destination_path = UI_DIR
        task.destination_name = name
        task.automated = True
        task.replace_existing = True
        task.save = True
        tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for name in NEW_CARDS:
        if not unreal.EditorAssetLibrary.does_asset_exist(UI_DIR + "/" + name):
            raise RuntimeError("card import failed " + name)
    log("cards imported")


def import_one(filename, name):
    task = unreal.AssetImportTask()
    task.filename = filename
    task.destination_path = MESH_DIR
    task.destination_name = name
    task.automated = True
    task.replace_existing = True
    task.save = True
    options = unreal.FbxImportUI()
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_textures", False)
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_as_skeletal", False)
    data = options.static_mesh_import_data
    data.set_editor_property("combine_meshes", True)
    data.set_editor_property("generate_lightmap_u_vs", False)
    data.set_editor_property("auto_generate_collision", True)
    try:
        data.set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
    except Exception as error:
        log("vertex color option skipped: " + str(error))
    task.options = options
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    path = MESH_DIR + "/" + name
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        raise RuntimeError("mesh import failed " + name)
    return unreal.EditorAssetLibrary.load_asset(path)


def prepare_mesh(mesh, material):
    mesh.set_material(0, material)
    try:
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.enabled = False
        mesh.set_editor_property("nanite_settings", nanite)
    except Exception as error:
        log("nanite: " + str(error))
    try:
        body = mesh.get_editor_property("body_setup")
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    except Exception as error:
        log("collision flag: " + str(error))
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)


def trace_only(component):
    component.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    component.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
    component.set_collision_response_to_channel(
        unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_BLOCK
    )


def place_targets():
    material = unreal.EditorAssetLibrary.load_asset(MATERIAL_PATH)
    if material is None:
        raise RuntimeError("M_VertexUnlit missing")
    target_class = unreal.EditorAssetLibrary.load_blueprint_class(TARGET_CLASS_PATH)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    found = {}
    for actor in sub.get_all_level_actors():
        found.setdefault(actor.get_actor_label(), actor)
    for label, mesh_name, target_id, yaw, loc in PLACEMENTS:
        mesh = import_one(os.path.join(FBX_DIR, mesh_name + ".fbx"), mesh_name)
        prepare_mesh(mesh, material)
        extent = mesh.get_bounds().box_extent
        log("mesh {0} extent {1:.1f} {2:.1f} {3:.1f}".format(mesh_name, extent.x, extent.y, extent.z))
        location = unreal.Vector(loc[0], loc[1], loc[2])
        actor = found.get(label)
        if actor is None:
            actor = sub.spawn_actor_from_class(
                unreal.StaticMeshActor, location, unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw))
            )
            actor.set_actor_label(label)
            found[label] = actor
            log("spawned " + label)
        actor.set_actor_location(location, False, True)
        actor.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)), False)
        actor.set_folder_path("Photo")
        comp = actor.static_mesh_component
        comp.set_static_mesh(mesh)
        comp.set_material(0, material)
        comp.set_simulate_physics(False)
        widest = max(extent.x, extent.y, extent.z)
        if widest > 150.0:
            actor.set_actor_scale3d(unreal.Vector(0.01, 0.01, 0.01))
            log(label + " scaled 0.01")
        else:
            actor.set_actor_scale3d(unreal.Vector(1.0, 1.0, 1.0))
        trace_only(comp)
        photo = actor.get_component_by_class(target_class)
        if photo is None:
            data = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
            handles = list(data.k2_gather_subobject_data_for_instance(actor))
            params = unreal.AddNewSubobjectParams()
            params.set_editor_property("parent_handle", handles[0])
            params.set_editor_property("new_class", target_class)
            params.set_editor_property("blueprint_context", None)
            data.add_new_subobject(params)
            photo = actor.get_component_by_class(target_class)
        if photo is None:
            raise RuntimeError("PhotoTarget missing on " + label)
        photo.set_editor_property("TargetId", target_id)
        log("target " + target_id)
    unreal.EditorLevelLibrary.save_current_level()
    log("level saved")


def widget_line(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and str(obj.get_name()) == "Line":
            return asset, obj
    raise RuntimeError("no Line on " + path)


def set_words(block, words):
    try:
        block.set_editor_property("text", unreal.Text.from_string(words))
    except Exception:
        block.set_editor_property("text", words)


def point_widgets():
    asset, line = widget_line("/Game/UI/WBP_TermAfter4")
    set_words(line, AFTERS[4])
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    log("after 4 text")
    for index in range(5, 10):
        dest = "/Game/UI/WBP_TermAfter{0}".format(index)
        if not unreal.EditorAssetLibrary.does_asset_exist(dest):
            unreal.EditorAssetLibrary.duplicate_asset("/Game/UI/WBP_TermAfter4", dest)
        asset, line = widget_line(dest)
        set_words(line, AFTERS[index])
        unreal.EditorAssetLibrary.save_loaded_asset(asset)
        log("after {0} text".format(index))


def replace_strings(bp):
    replacements = (
        ("Калибровка 5 опорных точек", "Калибровка 10 опорных точек"),
        ("Пять кодов до 06:00.", "Десять кодов до 06:00."),
    )
    changed = 0
    for name in desk.graph_names(bp):
        editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)
        for node in desk.all_nodes(editor):
            for pin in node.list_input_pins():
                text = pin_text(pin)
                updated = text
                for old, new in replacements:
                    updated = updated.replace(old, new)
                if updated != text:
                    pin.set_pin_value(updated)
                    changed += 1
                    log("string {0} in {1}".format(name, node.get_node_title()))
    log("strings " + str(changed))


def matching_pins(editor, title_part, pin_name):
    found = []
    for node in desk.all_nodes(editor):
        if title_part not in str(node.get_node_title()):
            continue
        pin = desk.try_pin(node, pin_name, True)
        if pin is not None:
            found.append(pin)
    return found


def set_pin_if(editor, title_part, pin_name, expected, value):
    count = 0
    for pin in matching_pins(editor, title_part, pin_name):
        current = pin_text(pin)
        if current in (str(expected), str(float(expected))):
            if not pin.set_pin_value(str(value)):
                raise RuntimeError("pin rejected " + pin_name)
            count += 1
    return count


def count_value(editor, title_part, pin_name, value):
    count = 0
    for pin in matching_pins(editor, title_part, pin_name):
        if pin_text(pin) in (str(value), str(float(value))):
            count += 1
    return count


def patch_numbers(bp):
    commit = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CommitCode")
    wins = set_pin_if(commit, "Equal", "B", 5, 10) or count_value(commit, "Equal", "B", 10)
    log("win compare " + str(wins))
    if wins != 1:
        raise RuntimeError("CommitCode win compare count " + str(wins))
    capture = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "TryCapture")
    fakes = set_pin_if(capture, ">=", "B", 5, 10) or count_value(capture, ">=", "B", 10)
    log("false threshold " + str(fakes))
    if fakes != 1:
        raise RuntimeError("TryCapture threshold count " + str(fakes))
    deck = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "LogDeck")
    loops = set_pin_if(deck, "For Loop", "LastIndex", 4, 9) or count_value(deck, "For Loop", "LastIndex", 9)
    loops += set_pin_if(deck, "For Loop", "LastIndex", 8, 18) or count_value(deck, "For Loop", "LastIndex", 18)
    log("log loops " + str(loops))
    if loops != 2:
        raise RuntimeError("LogDeck loop count " + str(loops))


def add_to_array(editor, member, value):
    node = desk.call(editor, "/Script/Engine.KismetArrayLibrary.Array_Add")
    desk.connect(desk.get_var(editor, member), desk.pin_named(node, "TargetArray"))
    desk.set_value(node, "NewItem", value)
    return node


def build_generate(bp):
    editor = desk.clear_function(bp, "GenerateCodes")
    chain = desk.Chain(editor.find_graph_entry_pin())
    cleared = desk.call(editor, "/Script/Engine.KismetArrayLibrary.Array_Clear")
    desk.connect(desk.get_var(editor, "ClueCodes"), desk.pin_named(cleared, "TargetArray"))
    chain.to(cleared)
    for index in range(19):
        low = 1000 + index * 473
        high = low + 472
        roll = desk.call(editor, "/Script/Engine.KismetMathLibrary.RandomIntegerInRange")
        desk.set_value(roll, "Min", str(low))
        desk.set_value(roll, "Max", str(high))
        text = desk.call(editor, "/Script/Engine.KismetStringLibrary.Conv_IntToString")
        desk.connect(desk.result_pin(roll), desk.pin_named(text, "InInt"))
        added = desk.call(editor, "/Script/Engine.KismetArrayLibrary.Array_Add")
        desk.connect(desk.get_var(editor, "ClueCodes"), desk.pin_named(added, "TargetArray"))
        desk.connect(desk.result_pin(text), desk.pin_named(added, "NewItem"))
        chain.to(added)
    shuffled = desk.call(editor, "/Script/Engine.KismetArrayLibrary.Array_Shuffle")
    desk.connect(desk.get_var(editor, "ClueCodes"), desk.pin_named(shuffled, "TargetArray"))
    chain.to(shuffled)
    log("GenerateCodes 19")


def build_deck(bp):
    editor = desk.clear_function(bp, "BuildDeck")
    chain = desk.Chain(editor.find_graph_entry_pin())
    cleared = desk.call(editor, "/Script/Engine.KismetArrayLibrary.Array_Clear")
    desk.connect(desk.get_var(editor, "DeckIds"), desk.pin_named(cleared, "TargetArray"))
    chain.to(cleared)
    for name in DECK:
        chain.to(add_to_array(editor, "DeckIds", name))
    shuffled = desk.call(editor, "/Script/Engine.KismetArrayLibrary.Array_Shuffle")
    desk.connect(desk.get_var(editor, "DeckIds"), desk.pin_named(shuffled, "TargetArray"))
    chain.to(shuffled)
    chain.to(add_to_array(editor, "DeckIds", "silhouette"))
    chain.to(desk.call(editor, CHAR_CLASS + ":GenerateCodes"))
    stored = editor.add_set_member_variable_node("StageIndex")
    desk.set_value(stored, "StageIndex", "0")
    chain.to(stored)
    chain.to(desk.call(editor, CHAR_CLASS + ":UpdateStage"))
    chain.to(desk.call(editor, CHAR_CLASS + ":LogDeck"))
    log("BuildDeck 10")


def graph_has(bp, graph, needle):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    return desk.graph_mentions(editor, needle)


def spawn_named(editor, needle):
    names = [str(name) for name in editor.list_available_nodes([])]
    matches = [name for name in names if needle in name]
    if not matches:
        loose = needle.lower().replace(" ", "")
        matches = [name for name in names if loose in name.lower().replace(" ", "")]
    if not matches:
        raise RuntimeError("no node " + needle)
    node = editor.create_node_from_name(matches[0], unreal.Vector2D(0.0, 0.0), [])
    if node is None:
        raise RuntimeError("spawn failed " + matches[0])
    log("spawned node " + matches[0])
    return node


def pins_mention(bp, graph, needle):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    for node in desk.all_nodes(editor):
        for pin in list(node.list_input_pins()) + list(node.list_output_pins()):
            if needle in pin_text(pin):
                return True
    return False


def fill_after(bp):
    if pins_mention(bp, "SetupTermExtras", "WBP_TermAfter5"):
        log("after widgets already filled")
        return
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "SetupTermExtras")
    chain = desk.Chain(desk.tail_pin(editor))
    cleared = desk.call(editor, "/Script/Engine.KismetArrayLibrary.Array_Clear")
    desk.connect(desk.get_var(editor, "AfterWidgets"), desk.pin_named(cleared, "TargetArray"))
    chain.to(cleared)
    for member in ("TermBlank", "TermAfter1", "TermAfter2", "TermAfter3", "TermAfter4"):
        added = desk.call(editor, "/Script/Engine.KismetArrayLibrary.Array_Add")
        desk.connect(desk.get_var(editor, "AfterWidgets"), desk.pin_named(added, "TargetArray"))
        desk.connect(desk.get_var(editor, member), desk.pin_named(added, "NewItem"))
        chain.to(added)
    player = desk.call(editor, "/Script/Engine.GameplayStatics.GetPlayerController")
    desk.set_value(player, "PlayerIndex", "0")
    for index in range(5, 10):
        created = desk.call(editor, "/Script/UMG.WidgetBlueprintLibrary.Create")
        class_pin = None
        owner_pin = None
        for pin in created.list_input_pins():
            name = str(pin.get_pin_name()).lower()
            if "class" in name or "класс" in name or "widgettype" in name or "тип" in name:
                class_pin = pin
            if "owning" in name or "player" in name or "игрок" in name:
                owner_pin = pin
        if class_pin is None or owner_pin is None:
            names = [str(pin.get_pin_name()) for pin in created.list_input_pins()]
            raise RuntimeError("create pins " + ", ".join(names))
        if not class_pin.set_pin_value("/Game/UI/WBP_TermAfter{0}.WBP_TermAfter{0}_C".format(index)):
            raise RuntimeError("widget class rejected")
        desk.connect(desk.result_pin(player), owner_pin)
        chain.to(created)
        shown = desk.call(editor, "/Script/UMG.UserWidget.AddToViewport")
        desk.connect(desk.result_pin(created), desk.pin_named(shown, "self"))
        desk.set_value(shown, "ZOrder", "0")
        chain.to(shown)
        hidden = desk.call(editor, "/Script/UMG.Widget.SetVisibility")
        desk.connect(desk.result_pin(created), desk.pin_named(hidden, "self"))
        desk.set_value(hidden, "InVisibility", "Collapsed")
        chain.to(hidden)
        added = desk.call(editor, "/Script/Engine.KismetArrayLibrary.Array_Add")
        desk.connect(desk.get_var(editor, "AfterWidgets"), desk.pin_named(added, "TargetArray"))
        desk.connect(desk.result_pin(created), desk.pin_named(added, "NewItem"))
        chain.to(added)
    log("after widgets 5-9")


def collapse_all(bp):
    if graph_has(bp, "CollapseAfters", "For Each"):
        log("collapse loop kept")
        return
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "CollapseAfters")
    loop = None
    for needle in ("ForEachLoop", "For Each Loop", "Для каждого"):
        try:
            loop = spawn_named(editor, needle)
            break
        except RuntimeError as error:
            log(str(error))
    if loop is None:
        log("collapse loop skipped")
        return
    desk.connect(desk.get_var(editor, "AfterWidgets"), desk.first_pin(loop, ("Array",), True))
    desk.connect(desk.tail_pin(editor), desk.first_pin(loop, ("execute", "Exec"), True))
    hidden = desk.call(editor, "/Script/UMG.Widget.SetVisibility")
    desk.connect(
        desk.first_pin(loop, ("Array Element", "ArrayElement"), False),
        desk.pin_named(hidden, "self"),
    )
    desk.set_value(hidden, "InVisibility", "Collapsed")
    desk.connect(desk.first_pin(loop, ("LoopBody", "Loop Body"), False), hidden.find_execute_pin())
    log("collapse loop")


def ensure_raise_on_win(bp):
    if graph_has(bp, "NightWin", "RaiseArchive"):
        log("NightWin already raises")
        return
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "NightWin")
    entry = editor.find_graph_entry_pin()
    linked = list(entry.list_connected_pins())
    nxt = linked[0] if linked else None
    if nxt is not None:
        entry.break_pin_links()
    called = desk.call(editor, CHAR_CLASS + ":RaiseArchive")
    desk.connect(entry, called.find_execute_pin())
    if nxt is not None:
        desk.connect(called.find_then_pin(), nxt)
    log("NightWin raises archive")


def depth_print(bp):
    if graph_has(bp, "RaiseArchive", "CODE0X01 DEPTH"):
        log("depth print kept")
        return
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "RaiseArchive")
    stored = None
    for node in desk.all_nodes(editor):
        if str(node.get_node_title()) == "Set ArchiveDepth":
            stored = node
    if stored is None:
        log("no Set ArchiveDepth")
        return
    then_pin = stored.find_then_pin()
    linked = list(then_pin.list_connected_pins())
    nxt = linked[0] if linked else None
    if nxt is not None:
        then_pin.break_pin_links()
    text = desk.call(editor, "/Script/Engine.KismetStringLibrary.Concat_StrStr")
    desk.set_value(text, "A", "CODE0X01 DEPTH ")
    number = desk.call(editor, "/Script/Engine.KismetStringLibrary.Conv_IntToString")
    desk.connect(desk.get_var(editor, "ArchiveDepth"), desk.pin_named(number, "InInt"))
    desk.connect(desk.result_pin(number), desk.pin_named(text, "B"))
    printed = desk.call(editor, "/Script/Engine.KismetSystemLibrary.PrintString")
    desk.connect(desk.result_pin(text), desk.pin_named(printed, "InString"))
    desk.connect(then_pin, printed.find_execute_pin())
    if nxt is not None:
        desk.connect(printed.find_then_pin(), nxt)
    log("depth print")


def open_late_hints(bp):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "HintLine")
    opened = set_pin_if(editor, "Greater", "B", 4, 99)
    log("hint cutoff opened " + str(opened))


def build_status(bp):
    editor = desk.clear_function(bp, "StatusLine")
    try:
        editor.add_graph_output_parameter("Line", desk.basic("string"))
    except Exception as error:
        log("status output " + str(error).splitlines()[0][:160])
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "StatusLine")
    plus = desk.call(editor, "/Script/Engine.KismetMathLibrary.Add_IntInt")
    desk.connect(desk.get_var(editor, "StageIndex"), desk.pin_named(plus, "A"))
    desk.connect(desk.literal_int(editor, 1), desk.pin_named(plus, "B"))
    capped = call_first(
        editor,
        (
            "/Script/Engine.KismetMathLibrary.MinInt",
            "/Script/Engine.KismetMathLibrary.Min_IntInt",
            "/Script/Engine.KismetMathLibrary.Min",
        ),
    )
    desk.connect(desk.result_pin(plus), desk.pin_named(capped, "A"))
    desk.connect(desk.literal_int(editor, 10), desk.pin_named(capped, "B"))
    def joined(left, right):
        node = desk.call(editor, "/Script/Engine.KismetStringLibrary.Concat_StrStr")
        desk.connect(left, desk.pin_named(node, "A"))
        desk.connect(right, desk.pin_named(node, "B"))
        return desk.result_pin(node)

    def as_int(source):
        node = desk.call(editor, "/Script/Engine.KismetStringLibrary.Conv_IntToString")
        desk.connect(source, desk.pin_named(node, "InInt"))
        return desk.result_pin(node)

    text = joined(desk.literal_string(editor, "ЭТАП "), as_int(desk.result_pin(capped)))
    text = joined(text, desk.literal_string(editor, "/10  "))
    text = joined(text, desk.get_var(editor, "ClockLabel"))
    text = joined(text, desk.literal_string(editor, "  ОШИБОК "))
    text = joined(text, as_int(desk.get_var(editor, "ErrorCount")))
    ret = editor.add_return_node()
    desk.connect(text, desk.first_pin(ret, ("Line",), True))
    desk.connect(editor.find_graph_entry_pin(), ret.find_execute_pin())
    log("StatusLine /10")


def store_clues(bp):
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    ids = [row[0] for row in ROWS]
    bright = [row[1] for row in ROWS]
    contrast = [row[2] for row in ROWS]
    modes = [row[3] for row in ROWS]
    cards = []
    for row in ROWS:
        card = unreal.EditorAssetLibrary.load_asset(row[4])
        if card is None:
            raise RuntimeError("missing card asset " + row[4])
        cards.append(card)
    cdo.set_editor_property("ClueIds", ids)
    cdo.set_editor_property("ClueBright", bright)
    cdo.set_editor_property("ClueContrast", contrast)
    cdo.set_editor_property("ClueCards", cards)
    try:
        kind = unreal.EdGraphPinType()
        kind.set_editor_property("pin_category", "string")
        kind.set_editor_property("container_type", unreal.EPinContainerType.ARRAY)
        if "ClueMode" not in desk.member_names(bp):
            if not unreal.BlueprintEditorLibrary.add_member_variable(bp, "ClueMode", kind):
                log("ClueMode member rejected")
            else:
                log("ClueMode member added")
        cdo.set_editor_property("ClueMode", modes)
    except Exception as error:
        log("ClueMode skipped: " + str(error).splitlines()[0][:180])
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    log("stored ids " + str(len(list(cdo.get_editor_property("ClueIds")))))
    log("stored bright " + str(len(list(cdo.get_editor_property("ClueBright")))))
    log("stored cards " + str(len(list(cdo.get_editor_property("ClueCards")))))
    unreal.EditorAssetLibrary.save_loaded_asset(bp)


def main():
    import_cards()
    place_targets()
    point_widgets()
    bp = character()
    replace_strings(bp)
    patch_numbers(bp)
    build_generate(bp)
    build_deck(bp)
    fill_after(bp)
    collapse_all(bp)
    ensure_raise_on_win(bp)
    depth_print(bp)
    build_status(bp)
    open_late_hints(bp)
    store_clues(bp)
    log("done")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log(traceback.format_exc())
        flush()
        raise
    flush()
