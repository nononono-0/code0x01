import json
import sys

base = r"C:\Users\Анастасия Носкова\.cursor\projects\c-cursor-code0x01\agent-tools\%s.txt"


def summarize(name):
    data = json.load(open(base % name, encoding="utf-8"))["returnValue"]
    nodes = data if isinstance(data, list) else data.get("nodes", [])
    print("TYPE", type(data).__name__, "COUNT", len(nodes))
    for n in nodes:
        ref = n.get("node", {}).get("refPath", "").split(":")[-1]
        title = n.get("title") or n.get("type_id") or ""
        links = []
        for p in n.get("output_pins", []):
            if p.get("type_id") == "Исполнение":
                for c in p.get("connected_pins", []):
                    links.append("%s->%s" % (p["name"], c["node"]["refPath"].split(".")[-1]))
        print(ref, "|", title, "|", links)


summarize(sys.argv[1])
