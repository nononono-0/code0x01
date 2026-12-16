import sys
import time

sys.path.append(
    r"C:\Program Files\Epic Games\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python"
)
import remote_execution

TARGET = sys.argv[1]
remote = remote_execution.RemoteExecution()
remote.start()
nodes = []
for _ in range(8):
    nodes = remote.remote_nodes
    if nodes:
        break
    time.sleep(0.5)
if not nodes:
    remote.stop()
    raise SystemExit("no editor")
remote.open_command_connection(nodes[0]["node_id"])
result = remote.run_command(
    TARGET,
    unattended=True,
    exec_mode=remote_execution.MODE_EXEC_FILE,
    raise_on_failure=False,
)
remote.stop()
out = r"c:\cursor\code0x01\game\Saved\remote_result.txt"
with open(out, "w", encoding="utf-8") as handle:
    handle.write("success={0}\n".format(result.get("success")))
    handle.write(str(result.get("result") or ""))
print("success", result.get("success"))
