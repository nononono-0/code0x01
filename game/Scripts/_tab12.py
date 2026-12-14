import unreal
hits = {}
for obj in unreal.ObjectIterator(unreal.K2Node):
    try:
        t = str(obj.get_node_title())
    except Exception:
        continue
    if "TabPhoto" in t or "TabCode" in t:
        o = obj.get_outer()
        print("HIT", o.get_outer().get_name() if o and o.get_outer() else "?", o.get_name() if o else "?", obj.get_name(), t.replace("\n"," "))
