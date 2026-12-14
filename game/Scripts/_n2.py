import unreal
for g in ("PollDesk", "HudShow"):
    print("GRAPH", g)
    for obj in unreal.ObjectIterator(unreal.K2Node):
        o = obj.get_outer()
        if o is None or o.get_name() != g:
            continue
        ins = []
        try:
            for p in obj.list_input_pins():
                ins.append("{0}<{1}".format(p.get_pin_name(), ",".join(x.get_owning_node().get_name() for x in p.list_connected_pins())))
        except Exception as e:
            ins.append("err")
        print("  N", obj.get_name(), str(obj.get_node_title()).replace("\n"," "), ins)

