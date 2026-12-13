# python mcp09_dump_run.py Graph1 Graph2 ...  -> _run.py
import sys, os
d = os.path.dirname(os.path.abspath(__file__))
c = open(os.path.join(d, 'mcp09_common.py'), encoding='utf-8').read()
t = open(os.path.join(d, 'mcp09_dump.py'), encoding='utf-8').read()
open(os.path.join(d, '_run.py'), 'w', encoding='utf-8').write(c + '\nGRAPHS=' + repr(sys.argv[1:]) + '\n' + t)
