import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(bp, "EnterDesk")
pin = editor.find_graph_entry_pin()
print("PIN", [a for a in dir(pin) if not a.startswith("_")])
print("ED", [a for a in dir(editor) if "link" in a.lower() or "break" in a.lower() or "connect" in a.lower() or "remove" in a.lower()])
print("connected", [str(p.get_pin_name()) for p in pin.list_connected_pins()])
