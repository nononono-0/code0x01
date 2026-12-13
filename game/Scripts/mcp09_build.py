# Usage: python mcp09_build.py <task.py>  -> writes _run.py = mcp09_common.py + task (for $file: in execute_tool_script)
import sys, os
d = os.path.dirname(os.path.abspath(__file__))
c = open(os.path.join(d, 'mcp09_common.py'), encoding='utf-8').read()
t = open(os.path.join(d, sys.argv[1]), encoding='utf-8').read()
open(os.path.join(d, '_run.py'), 'w', encoding='utf-8').write(c + '\n' + t)
