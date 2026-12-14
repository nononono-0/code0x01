import json
p = r"C:\Users\Анастасия Носкова\.cursor\projects\c-cursor-code0x01\agent-tools\1a42f301-bb93-47c9-b2c6-751a5b1cb0d5.txt"
raw = json.load(open(p, encoding="utf-8"))["returnValue"]
data = json.loads(raw)
print("\n".join(sorted(data.keys())))
