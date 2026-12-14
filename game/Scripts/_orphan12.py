import json
import sys

base = r"C:\Users\Анастасия Носкова\.cursor\projects\c-cursor-code0x01\agent-tools\%s.txt"
data = json.load(open(base % sys.argv[1], encoding="utf-8"))["returnValue"]
incoming = {}
out = {}
title = {}
for n in data:
    ref = n["node"]["refPath"].split(".")[-1]
    title[ref] = n.get("title") or n.get("type_id") or ""
    out.setdefault(ref, [])
    for p in n.get("output_pins", []):
        if p.get("type_id") == "Исполнение":
            for c in p.get("connected_pins", []):
                tgt = c["node"]["refPath"].split(".")[-1]
                out[ref].append((p["name"], tgt))
                incoming.setdefault(tgt, []).append(ref)
print("into MakeDesktopUi:", incoming.get("K2Node_CallFunction_105"))
execnodes = [r for r in title if r.startswith(("K2Node_CallFunction", "K2Node_CreateWidget", "K2Node_VariableSet", "K2Node_FunctionEntry"))]
roots = [r for r in execnodes if r not in incoming]
print("exec nodes without incoming:", roots)
for r in roots:
    print(r, title[r], out.get(r))
