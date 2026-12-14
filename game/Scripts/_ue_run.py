import sys
import time
sys.path.insert(0, r"C:\Program Files\Epic Games\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution

path = sys.argv[1]
source = open(path, encoding="utf-8").read()
remote = remote_execution.RemoteExecution()
remote.start()
deadline = time.time() + 8
node = None
while time.time() < deadline:
    nodes = remote.remote_nodes
    if nodes:
        node = nodes[0]
        break
    time.sleep(0.4)
if node is None:
    remote.stop()
    raise SystemExit("no unreal node")
remote.open_command_connection(node["node_id"])
result = remote.run_command(source, exec_mode=remote_execution.MODE_EXEC_FILE)
print("KEYS", list(result.keys()))
for key, value in result.items():
    text = str(value)
    print("---", key, "---")
    print(text[:8000])
remote.stop()
