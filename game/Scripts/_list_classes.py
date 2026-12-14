import re
p = r"C:\Users\Анастасия Носкова\.cursor\projects\c-cursor-code0x01\agent-tools\b169fd09-1d70-4466-9e95-709d83c6feff.txt"
t = open(p, encoding="utf-8").read()
paths = set(re.findall(r"/Script/[A-Za-z0-9_./]+", t))
keys = [x for x in sorted(paths) if "ython" in x or "Widget" in x or "Exec" in x]
print("\n".join(keys[:120]))
print("TOTAL", len(paths))
