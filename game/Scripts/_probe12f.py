import unreal
bp = unreal.EditorAssetLibrary.load_asset("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter")
graph = unreal.BlueprintEditorLibrary.find_graph(bp, "TickNight")
print("GRAPH", graph)
nodes = graph.get_editor_property("nodes")
print("N", len(nodes))
for node in nodes:
    title = ""
    try:
        title = str(node.get_node_title())
    except Exception:
        title = node.get_class().get_name()
    print(node.get_name(), "|", title)
