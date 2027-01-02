#!/usr/bin/env python3
"""Temporary Drift MCP client. Reads the access from ~/.claude.json and never prints it."""
import base64
import configparser
import json
import os
import sys
import urllib.request

with open(os.path.expanduser("~/.claude.json")) as handle:
    config = json.load(handle)
server = config["projects"]["/home/soplos/Descargas/Soplos"]["mcpServers"]["drift"]
settings = configparser.RawConfigParser()
settings.read(os.path.expanduser("~/.var/app/org.cutwire.Drift/config/CutWire Drift/CutWire Drift.conf"))
headers = {"Authorization": "Bearer " + settings["mcp"]["token"].strip('"')}
headers.update({"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
number = 0


def send(method, params, answer=True):
    global number
    message = {"jsonrpc": "2.0", "method": method, "params": params}
    if answer:
        number += 1
        message["id"] = number
    request = urllib.request.Request(server["url"], json.dumps(message).encode(), headers)
    with urllib.request.urlopen(request, timeout=600) as response:
        session = response.headers.get("Mcp-Session-Id")
        if session:
            headers["Mcp-Session-Id"] = session
        body = response.read().decode()
    if not answer:
        return None
    if body.lstrip().startswith("{"):
        return json.loads(body)
    for line in body.splitlines():
        if line.startswith("data:"):
            reply = json.loads(line[5:])
            if reply.get("id") == number:
                return reply
    raise SystemExit("no reply")


send("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "client", "version": "1"}})
send("notifications/initialized", {}, answer=False)

if sys.argv[1] == "list":
    for tool in send("tools/list", {})["result"]["tools"]:
        if len(sys.argv) > 2 and tool["name"] not in sys.argv[2:]:
            continue
        schema = tool.get("inputSchema", {})
        if len(sys.argv) > 2:
            print(tool["name"], tool.get("description", ""), json.dumps(schema))
        else:
            print(tool["name"], list(schema.get("properties", {})))
else:
    with open(sys.argv[1]) as handle:
        calls = json.load(handle)
    for index, (name, arguments) in enumerate(calls):
        reply = send("tools/call", {"name": name, "arguments": arguments})
        result = reply.get("result", reply.get("error"))
        parts = result.get("content", []) if isinstance(result, dict) else []
        text = " ".join(part.get("text", "") for part in parts)
        for part in parts:
            if part.get("type") == "image":
                with open("preview.png", "wb") as image:
                    image.write(base64.b64decode(part["data"]))
        print(index, name, "FAILED" if result.get("isError") else "", text[:int(os.environ.get("LIMIT", "1500"))])
