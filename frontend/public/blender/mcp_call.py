#!/usr/bin/env python3
"""AGRI-GRID: thin stdio client for the Blender MCP server living on the mitaoe box.

WHY THIS EXISTS
    The Blender MCP server (djeada/blender-mcp-server, 27 tools) is installed in
    ~/agri-grid-3d/.venv on the mitaoe box, next to Blender 4.2.9. It is
    registered in ~/.config/opencode/opencode.json as the "blender" MCP server,

        /usr/bin/sshpass -p mitaoe ssh ... mitaoe@100.69.215.63 \\
            ~/agri-grid-3d/run-blender-mcp.sh

    so OpenCode gets all 27 tools once it is restarted. This script reaches the
    SAME server, over the SAME pipe, with the SAME JSON-RPC framing, and is what
    to use in a session that started before that config entry existed.

    Everything 3D happens on the box. This client only shuttles JSON frames down
    an SSH pipe, which is the constraint the team set: no Blender, no GPU and no
    render workload on the laptop.

USAGE
    python3 mcp_call.py <tool_name> [json_args]

    python3 mcp_call.py blender_scene_get_info
    python3 mcp_call.py blender_python_exec '{"code":"import bpy; print(len(bpy.data.objects))","transport":"headless"}'
    python3 mcp_call.py blender_python_exec '{"script_path":"~/agri-grid-3d/build_agri_grid_node.py","transport":"headless","timeout_seconds":900}'

    With no tool name it defaults to blender_scene_get_info, so a bare
    `python3 mcp_call.py` doubles as a connectivity smoke test.

ARGUMENTS
    json_args is a single JSON object (or a @path/to/file.json) passed as the
    tool's `arguments`. For blender_python_exec, prefer script_path over code
    for anything long: the box's copy is the source of truth and there is no
    double-escaping to get wrong.
"""

import json
import os
import subprocess
import sys

SSH_CMD = [
    "/usr/bin/sshpass", "-p", "mitaoe",
    "ssh",
    "-o", "StrictHostKeyChecking=no",
    "-o", "ServerAliveInterval=30",
    "-o", "ServerAliveCountMax=6",
    "-o", "PubkeyAuthentication=no",
    "-o", "PreferredAuthentications=password",
    "mitaoe@100.69.215.63",
    "~/agri-grid-3d/run-blender-mcp.sh",
]

PROTOCOL_VERSION = "2024-11-05"


def build_request(tool_name, arguments):
    """Return the three JSON-RPC frames one MCP session needs: initialize,
    the initialized notification, and the actual tool call. MCP over stdio is
    newline-delimited JSON, one object per frame -- no Content-Length headers,
    which is the HTTP transport's framing and is silently ignored here."""
    return [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "agri-grid-mcp-call", "version": "1.0"},
            },
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": tool_name, "arguments": arguments},
        },
    ]


def parse_args(argv):
    tool_name = argv[1] if len(argv) > 1 else "blender_scene_get_info"
    raw = argv[2] if len(argv) > 2 else "{}"
    if raw.startswith("@"):
        with open(raw[1:]) as f:
            return tool_name, json.load(f)
    return tool_name, json.loads(raw)


def main():
    tool_name, arguments = parse_args(sys.argv)
    frames = build_request(tool_name, arguments)
    payload = "".join(json.dumps(f) + "\n" for f in frames)

    # A long timeout: the headless transport spawns a full `blender -b` process
    # on the box, and a Cycles render of the node is minutes, not seconds.
    proc = subprocess.run(
        SSH_CMD,
        input=payload,
        capture_output=True,
        text=True,
        timeout=3600,
    )

    if proc.returncode != 0 or not proc.stdout.strip():
        sys.stderr.write("SSH/MCP transport failed (rc=%s)\n" % proc.returncode)
        sys.stderr.write("STDOUT: %s\n" % proc.stdout[-2000:])
        sys.stderr.write("STDERR: %s\n" % proc.stderr[-2000:])
        return 2

    # Frames can be interleaved with the server's human-readable chatter, which
    # goes to stdout too ("Could not connect to Blender on startup..." etc), so
    # only well-formed JSON objects that answer id=2 are acted on.
    answer = None
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("id") == 2:
            answer = msg

    if answer is None:
        sys.stderr.write("No response to the tool call.\n")
        sys.stderr.write("RAW:\n%s\n" % proc.stdout[-3000:])
        return 3

    if "error" in answer:
        sys.stderr.write("MCP error: %s\n" % json.dumps(answer["error"], indent=2))
        return 4

    result = answer.get("result", {})
    if result.get("isError"):
        sys.stderr.write("Tool reported isError\n")

    content = result.get("content", [])
    text = "\n".join(
        item.get("text", "") for item in content if item.get("type") == "text"
    )
    if not text:
        text = json.dumps(result, indent=2)

    # The headless executor returns {result, stdout, stderr, error, ...}; the
    # Blender-side stdout is the part that actually carries the numbers, so it
    # is printed even when the tool itself succeeded.
    print(text.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
