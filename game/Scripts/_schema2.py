import json
p = r"C:\Users\Анастасия Носкова\.cursor\projects\c-cursor-code0x01\agent-tools\2909985b-bb40-4bd4-a635-bf8270493d81.txt"
d = json.load(open(p, encoding="utf-8"))
for t in d["tools"]:
    name = t["name"].split(".")[-1]
    if name in ("find_nodes", "read_graph_dsl", "get_node_infos"):
        print("====", name)
        print(json.dumps(t["inputSchema"], ensure_ascii=False)[:1800])
