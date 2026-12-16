import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as desk

LOG = r"c:\cursor\code0x01\game\Saved\aim15.log"
LINES = []


def log(text):
    LINES.append(str(text))


def restore(graph):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph)
    bounds = []
    location = None
    for node in desk.all_nodes(editor):
        title = str(node.get_node_title()).lower()
        if "actor bounds" in title or "границ актора" in title:
            bounds.append(node)
        elif "actor location" in title or "положение актора" in title:
            location = node
    if location is None:
        raise RuntimeError(graph + " has no actor location")
    if not bounds:
        log(graph + " already on location")
        return
    result = desk.result_pin(location)
    moved = 0
    for node in bounds:
        origin = desk.first_pin(node, ("Origin",), False)
        targets = list(origin.list_connected_pins())
        origin.break_pin_links()
        for pin in targets:
            desk.connect(result, pin)
            moved += 1
    editor.remove_nodes(bounds)
    log("{0} restored links {1}, removed {2}".format(graph, moved, len(bounds)))


bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
restore("ConsiderTarget")
restore("TryCapture")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
log("compiled")
open(LOG, "w", encoding="utf-8").write("\n".join(LINES))
