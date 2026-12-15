import unreal
LIB = unreal.BlueprintEditorLibrary
for name in ("vector", "Vector", "rotator", "Rotator", "real", "int", "bool", "string", "name"):
    kind = LIB.get_basic_type_by_name(name)
    print(name, kind is not None, type(kind).__name__ if kind else None)
print("struct", [x for x in dir(LIB) if "struct" in x.lower() or "type" in x.lower()])
