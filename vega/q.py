import sys
exec(open("drift.py").read().split('send("initialize"')[0])
send("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"c","version":"1"}}); send("notifications/initialized",{},answer=False)
r=send("tools/call",{"name":"apply","arguments":{"ops":[{"tool":"procedural_authoring_guide","args":{}}]}})["result"]
print(json.loads(r["content"][0]["text"])["done"][0]["result"]["guide"])
