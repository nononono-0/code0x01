import unreal
names = [name for name in dir(unreal.UserWidget) if "idget" in name or "name" in name.lower()]
print("METHODS")
for name in names:
    print(name)
cls = unreal.UserWidget.static_class()
print("CLASS", cls)
