#!/usr/bin/env python3
"""Temporary MCP client: runs the tool calls of a JSON file and saves the previews."""
import base64
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
app, calls_file = sys.argv[1], sys.argv[2]
if app == "vector":
    command = ["vectorcraft-cli", "mcp", "--connect", "127.0.0.1:7979"]
    env = dict(os.environ, VECTORCRAFT_CONTROL_TOKEN_FILE=os.path.expanduser("~/.vectorcraft-token"))
elif app == "craft":
    command = ["craft-ai-mcp", "--stdio"]
    env = dict(os.environ)
else:
    command = ["photocraft-cli", "mcp", "--bridge", "127.0.0.1:7878", "--control-token-file", os.path.expanduser("~/.photocraft-token")]
    env = dict(os.environ)

process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env, text=True, cwd=HERE)
number = 0


def send(method, params, answer=True):
    global number
    message = {"jsonrpc": "2.0", "method": method, "params": params}
    if answer:
        number += 1
        message["id"] = number
    process.stdin.write(json.dumps(message) + "\n")
    process.stdin.flush()
    while answer:
        line = process.stdout.readline()
        if not line:
            raise SystemExit("the server closed")
        reply = json.loads(line)
        if reply.get("id") == number:
            return reply


send("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "client", "version": "1"}})
send("notifications/initialized", {}, answer=False)

with open(calls_file) as handle:
    calls = json.load(handle)
for index, (name, arguments) in enumerate(calls):
    reply = send("tools/call", {"name": name, "arguments": arguments})
    if "error" in reply:
        print(index, name, "ERROR", reply["error"])
        continue
    result = reply["result"]
    for part in result.get("content", []):
        if part.get("type") == "image":
            with open(os.path.join(HERE, "preview.png"), "wb") as image:
                image.write(base64.b64decode(part["data"]))
            print(index, name, "preview.png")
        elif result.get("isError"):
            print(index, name, "FAILED", part.get("text", "")[:400])
        elif app == "photo":
            print(index, name, part.get("text", "")[:2500])
process.stdin.close()
process.wait(timeout=10)
