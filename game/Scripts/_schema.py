import json
p = r"C:\Users\Анастасия Носкова\.cursor\projects\c-cursor-code0x01\agent-tools\2909985b-bb40-4bd4-a635-bf8270493d81.txt"
d = json.load(open(p, encoding="utf-8"))
for t in d["tools"]:
    name = t["name"].split(".")[-1]
    if name in ("create", "add_function_graph", "add_variable", "get_graph_dsl_docs", "list_functions"):
        print("====", name)
        print(json.dumps(t["inputSchema"], ensure_ascii=False)[:2500])
        print()
