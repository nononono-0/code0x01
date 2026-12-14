import json
import sys

base = r"C:\Users\Анастасия Носкова\.cursor\projects\c-cursor-code0x01\agent-tools\%s.txt"
data = json.load(open(base % sys.argv[1], encoding="utf-8"))["returnValue"]
by = {}
for n in data:
    ref = n["node"]["refPath"].split(".")[-1]
    nxt = []
    for p in n.get("output_pins", []):
        if p.get("type_id") == "Исполнение":
            for c in p.get("connected_pins", []):
                nxt.append(c["node"]["refPath"].split(".")[-1])
    by[ref] = (n.get("title") or n.get("type_id") or "", nxt)
cur = sys.argv[2]
count = 0
seen = set()
last = None
while cur and cur not in seen:
    seen.add(cur)
    title, nxt = by.get(cur, ("?", []))
    last = (cur, title, nxt)
    count += 1
    cur = nxt[0] if nxt else None
print("walked", count, "nodes; last:", last)
