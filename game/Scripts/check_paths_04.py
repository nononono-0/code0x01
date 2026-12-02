import re

import unreal

SOURCE = r"c:\cursor\code0x01\game\Scripts\build_viewfinder_04.py"
OUT = r"c:\cursor\code0x01\game\Saved\paths04.log"

with open(SOURCE, encoding="utf-8") as handle:
    text = handle.read()
paths = sorted(set(re.findall(r'"(/Script/[A-Za-z0-9_]+\.[A-Za-z0-9_]+\.[A-Za-z0-9_]+)"', text)))
lines = []
for path in paths:
    package, cls, fn = path.rsplit(".", 2)
    found = unreal.find_object(None, "{0}.{1}:{2}".format(package, cls, fn))
    lines.append(("ok   " if found else "MISS ") + path)
cls = unreal.find_object(None, "/Script/Engine.SceneComponent")
lines.append("SceneComponent funcs: " + ", ".join(n for n in dir(unreal.SceneComponent) if "transform" in n))
with open(OUT, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")
