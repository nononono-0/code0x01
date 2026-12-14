import unreal
try:
    unreal.BlueprintEditorLibrary.add_event_override()
except Exception as error:
    print("override", error)
try:
    unreal.BlueprintGraphEditor.add_custom_event_node()
except Exception as error:
    print("custom", error)
