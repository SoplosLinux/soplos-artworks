#!/usr/bin/env python3
"""Temporary: removes the inherited fade-outs, saves and exports the teaser."""
import os
import time

exec(open("drift.py").read().split('send("initialize"')[0])
send("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "c", "version": "1"}})
send("notifications/initialized", {}, answer=False)
OUT = os.path.expanduser("~/.var/app/org.cutwire.Drift/data/vega-teaser/vega-teaser.mp4")


def call(name, args):
    result = send("tools/call", {"name": name, "arguments": args})["result"]
    text = " ".join(part.get("text", "") for part in result.get("content", []))
    if result.get("isError"):
        raise SystemExit(name + " " + text[:600])
    return json.loads(text) if text.startswith("{") else text


state = call("inspect", {"clips": True})
if state["name"] != "vega-teaser":
    raise SystemExit("wrong project: " + state["name"])
ops = [{"tool": "set_fade", "args": {"clip": item["id"], "out": 0}}
       for track in state["tracks"] for item in track.get("items", [])]
call("apply", {"ops": ops})
call("apply", {"ops": [{"tool": "save_project", "args": {}}]})
print(call("capture", {"at": 14.5, "full": True})["path"])
call("apply", {"ops": [{"tool": "export_video", "args": {"path": OUT}}]})
for _ in range(100):
    time.sleep(2)
    export = call("inspect", {})["export"]
    if not export.get("active"):
        break
print(export, os.path.exists(OUT) and os.path.getsize(OUT))
