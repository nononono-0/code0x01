import traceback

import unreal

OUT = r"c:\cursor\code0x01\game\Saved\probe19.txt"
CHAR = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
LIB = unreal.BlueprintEditorLibrary
lines = []


def w(text):
    lines.append(str(text))


def nodes_of(editor):
    try:
        return list(editor.list_all_nodes())
    except TypeError:
        out = []
        editor.list_all_nodes(out)
        return list(out)


def main():
    ch = unreal.EditorAssetLibrary.load_asset(CHAR)
    w("graphs " + ", ".join(str(n) for n in LIB.list_graph_names(ch)))
    w("members " + ", ".join(str(n) for n in LIB.list_member_variable_names(ch)))
    for name in ("StartNight", "PollShell", "ResumeNight", "RefreshArchive"):
        ed = unreal.BlueprintGraphEditor.get_graph_editor_by_name(ch, name)
        w("== " + name)
        ns = nodes_of(ed)
        w("count " + str(len(ns)))
        for n in ns[:400]:
            th = n.find_then_pin()
            nxt = ""
            if th.is_valid():
                c = list(th.list_connected_pins())
                nxt = " -> " + (str(c[0].get_owning_node().get_name()) if c else "END")
            w("  {0} | {1}{2}".format(n.get_name(), str(n.get_node_title()).replace("\n", " "), nxt))
    path = "/Game/UI/WBP_Desktop"
    asset = unreal.EditorAssetLibrary.load_asset(path)
    tree = unreal.load_object(None, "{0}.{1}:WidgetTree".format(path, asset.get_name()))
    for obj in unreal.ObjectIterator(unreal.Widget):
        if obj.get_outer() == tree and obj.get_name() in ("File0", "File1", "WinArchive", "BarArchive", "CloseArchive", "FileList"):
            w("widget {0} {1}".format(obj.get_class().get_name(), obj.get_name()))
            if isinstance(obj, unreal.Button):
                c = obj.get_content()
                w("   content " + str(c.get_name()) + " " + str(c.get_editor_property("text")))
    w("tiny5 " + str(unreal.load_object(None, "/Game/UI/Fonts/Tiny5Font.Tiny5Font")))


try:
    main()
except Exception:
    lines.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(lines))
