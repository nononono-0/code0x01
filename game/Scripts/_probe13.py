import unreal

LOG = r"c:\cursor\code0x01\game\Saved\probe13.log"
LIB = unreal.BlueprintEditorLibrary
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
lines = []

def log(msg):
    lines.append(str(msg))

bp = unreal.EditorAssetLibrary.load_asset(CHAR)
log("graphs:")
for name in LIB.list_graph_names(bp):
    log("  " + str(name))
log("vars:")
for name in LIB.list_member_variable_names(bp):
    text = str(name)
    if any(k in text.lower() for k in ("night", "error", "false", "desk", "view", "stage", "photo", "look", "yaw", "sens", "count", "shot")):
        log("  " + text)

def titles(graph_name):
    editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, graph_name)
    nodes = list(editor.list_all_nodes())
    log("--- " + graph_name + " nodes " + str(len(nodes)))
    for node in nodes:
        title = str(node.get_node_title())
        if any(k in title for k in ("SetupNight", "Night", "EnterDesk", "ExitDesk", "Begin", "Stand", "View", "Create Widget", "Ignore")):
            log("  " + node.get_name() + " | " + title)

for graph in ("EventGraph", "SetupNight", "NightWin", "NightDefeat", "EnterDesk", "ExitDesk", "ResetNight", "PollDesk", "HudShow"):
    try:
        titles(graph)
    except Exception as exc:
        log("no graph " + graph + " " + str(exc))

desk = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_Desktop")
tree = unreal.load_object(None, "/Game/UI/WBP_Desktop.WBP_Desktop:WidgetTree")
log("desktop widgets:")
for obj in unreal.ObjectIterator(unreal.Widget):
    if obj.get_outer() == tree:
        extra = ""
        if isinstance(obj, unreal.TextBlock):
            try:
                extra = " text=" + str(obj.get_editor_property("text"))
            except Exception:
                pass
        log("  " + obj.get_class().get_name() + " " + obj.get_name() + extra)

log("ui assets:")
for path in unreal.EditorAssetLibrary.list_assets("/Game/UI", recursive=True):
    log("  " + str(path))

with open(LOG, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))
print("wrote", len(lines))
