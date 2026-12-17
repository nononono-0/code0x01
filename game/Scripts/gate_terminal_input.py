# Digits are accepted only while the terminal is on screen.
import importlib
import sys
import traceback

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk
importlib.reload(desk)

LOG_PATH = r"c:\cursor\code0x01\game\Saved\gate_terminal.log"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
SYS = "/Script/Engine.KismetSystemLibrary."
LIB = unreal.BlueprintEditorLibrary
LINES = []


def log(text):
    LINES.append(str(text))


def lit_bool(editor, value):
    node = desk.call(editor, SYS + "MakeLiteralBool")
    desk.set_value(node, "Value", "true" if value else "false")
    return desk.result_pin(node)


def editor_of(bp, name):
    return unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, name)


def mark(bp, name, value):
    editor = editor_of(bp, name)
    if desk.graph_mentions(editor, "bTermShown"):
        log("mark already " + name)
        return
    entry = editor.find_graph_entry_pin()
    old = desk.unlink_exec(entry)
    node = editor.add_set_member_variable_node("bTermShown")
    desk.connect(lit_bool(editor, value), desk.pin_named(node, "bTermShown"))
    desk.connect(entry, node.find_execute_pin())
    if old is not None:
        desk.connect(node.find_then_pin(), old)
    log("marked {0} {1}".format(name, value))


def gate(bp, name):
    editor = editor_of(bp, name)
    if desk.graph_mentions(editor, "bTermShown"):
        log("gate already " + name)
        return
    entry = editor.find_graph_entry_pin()
    old = desk.unlink_exec(entry)
    branch = editor.add_branch_node()
    desk.connect(entry, branch.find_execute_pin())
    desk.connect(desk.get_var(editor, "bTermShown"), branch.find_condition_pin())
    desk.connect(branch.find_then_pin(), old)
    log("gated " + name)


def main():
    bp = unreal.EditorAssetLibrary.load_asset(CHAR)
    desk.ensure_member(bp, "bTermShown", desk.basic("bool"))
    LIB.compile_blueprint(bp)
    mark(bp, "ShowTerminal", True)
    mark(bp, "HideTerminal", False)
    for name in ("TypeDigit", "EraseDigit", "CommitCode"):
        gate(bp, name)
    compiled = LIB.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    log("compiled " + str(compiled))


try:
    main()
except Exception:
    log(traceback.format_exc())
with open(LOG_PATH, "w", encoding="utf-8") as handle:
    handle.write("\n".join(LINES))
