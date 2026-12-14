import unreal
names = [n for n in dir(unreal.BlueprintGraphEditor) if "pin" in n.lower() or "break" in n.lower() or "connect" in n.lower() or "remove" in n.lower()]
print("\n".join(names))
