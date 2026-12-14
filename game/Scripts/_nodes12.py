import unreal

for graph_name in ("HudMake", "HudShow", "HudHide"):
    print("GRAPH", graph_name)
    for obj in unreal.ObjectIterator(unreal.K2Node):
        outer = obj.get_outer()
        if outer is None or outer.get_name() != graph_name:
            continue
        has_exec = False
        try:
            has_exec = obj.find_execute_pin().is_valid()
        except Exception:
            pass
        title = ""
        try:
            title = str(obj.get_node_title(unreal.NodeTitleType.LIST_VIEW))
        except Exception:
            pass
        print("  N", obj.get_name(), "exec" if has_exec else "-", title.replace("\n", " "))
