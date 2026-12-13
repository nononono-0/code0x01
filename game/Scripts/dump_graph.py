# Compact reader for get_connected_subgraph JSON saved by the MCP tool. Usage: python dump_graph.py <file>
import json
import sys


def short(ref):
    return ref["refPath"].split(".")[-1]


def main(path):
    nodes = json.load(open(path, encoding="utf-8"))["returnValue"]
    for node in nodes:
        print("{0} [{1}]".format(short(node["node"]), node["type_id"]))
        for pin in node["input_pins"]:
            conns = ",".join(
                "{0}:{1}".format(short(c["node"]), c["index_id"]) for c in pin["connected_pins"]
            )
            if conns or pin["value"]:
                print("   in  {0} ({1}) = {2!r} <- {3}".format(pin["name"], pin["type_id"], pin["value"], conns))
        for pin in node["output_pins"]:
            conns = ",".join(
                "{0}:{1}".format(short(c["node"]), c["index_id"]) for c in pin["connected_pins"]
            )
            if conns:
                print("   out {0} -> {1}".format(pin["name"], conns))


if __name__ == "__main__":
    main(sys.argv[1])
