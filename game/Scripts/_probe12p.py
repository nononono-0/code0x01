import unreal
lib = unreal.BlueprintEditorLibrary
print("\n".join(n for n in dir(lib) if "event" in n.lower() or "over" in n.lower() or "widget" in n.lower()))
ed = unreal.BlueprintGraphEditor
print("---editor---")
print("\n".join(n for n in dir(ed) if "over" in n.lower() or "add_" in n.lower()))
