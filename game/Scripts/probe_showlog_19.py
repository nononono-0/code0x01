import traceback

import unreal

OUT = r"c:\cursor\code0x01\game\Saved\probe_showlog.txt"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
lines = []
try:
    ch = unreal.EditorAssetLibrary.load_asset(CHAR)
    ed = unreal.BlueprintGraphEditor.get_graph_editor_by_name(ch, "ShowLog")
    try:
        nodes = list(ed.list_all_nodes())
    except TypeError:
        nodes = []
        ed.list_all_nodes(nodes)
    for n in nodes:
        if "Literal" not in str(n.get_node_title()):
            continue
        for p in n.list_input_pins():
            for attr in ("get_default_value", "get_pin_value", "get_default_text_value"):
                try:
                    lines.append("{0} {1} {2} = {3!r}".format(n.get_name(), p.get_pin_name(), attr, str(getattr(p, attr)())[:60]))
                except Exception as e:
                    lines.append("{0} {1} {2} ERR {3}".format(n.get_name(), p.get_pin_name(), attr, str(e)[:60]))
    lines.append(str([a for a in dir(nodes[0].list_input_pins()[0]) if not a.startswith("_")]))
except Exception:
    lines.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(lines))
