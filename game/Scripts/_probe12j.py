import unreal
names = [n for n in dir(unreal.BlueprintGraphEditor) if "widget" in n.lower() or "event" in n.lower() or "bind" in n.lower()]
print("\n".join(names))
