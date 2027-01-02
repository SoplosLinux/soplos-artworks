#!/usr/bin/env python3
"""Temporary: puts the folding scene in the vega-teaser project. "export" as argument also renders the video."""
import os
import sys
import time

exec(open("drift.py").read().split('send("initialize"')[0])
send("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "c", "version": "1"}})
send("notifications/initialized", {}, answer=False)
DATA = os.path.expanduser("~/.var/app/org.cutwire.Drift/data/vega-teaser")

HEAD = """#version 330 core
in vec3 a_position;
uniform mat4 u_model; uniform mat4 u_view; uniform mat4 u_proj;
out vec2 v_at;
"""
BODY = """    vec4 world = u_model * vec4(a_position, 1.0);
    v_at = a_position.xy;
    gl_Position = u_proj * u_view * world;
}
"""
SHINE = """    float g = (v_at.x + 0.35 * v_at.y - gleam) / 60.0;
    c += vec3(1.0, 0.93, 0.75) * 0.42 * exp(-g * g);
"""
FILES = {
    "main.lua": open("fold.lua").read() + open("glyphs.lua").read() + open("letters.lua").read(),
    "paper.vert": HEAD + "in vec2 a_sp; in vec2 a_vp;\nout vec2 v_s; out vec2 v_v;\nvoid main() {\n    v_s = a_sp; v_v = a_vp;\n" + BODY,
    "paper.frag": """#version 330 core
in vec2 v_at; in vec2 v_s; in vec2 v_v;
uniform vec4 sline; uniform vec4 s0; uniform vec4 s1; uniform vec4 s2;
uniform vec4 vline; uniform vec4 v0; uniform vec4 v1; uniform vec4 v2; uniform vec4 v3; uniform vec4 v4;
uniform float blend; uniform float light; uniform float fade; uniform float gleam;
out vec4 fragColor;
vec3 to(vec3 c, vec4 a, vec4 b, float t) { return mix(c, b.rgb, clamp((t - a.a) / max(b.a - a.a, 0.0001), 0.0, 1.0)); }
void main() {
    float t = clamp((dot(v_s, sline.xy) - sline.z) / (sline.w - sline.z), 0.0, 1.0);
    vec3 a = to(to(s0.rgb, s0, s1, t), s1, s2, t);
    t = clamp((dot(v_v, vline.xy) - vline.z) / (vline.w - vline.z), 0.0, 1.0);
    vec3 b = to(v0.rgb, v0, v1, t);
    if (v2.a > v1.a) b = to(b, v1, v2, t);
    if (v3.a > v2.a) b = to(b, v2, v3, t);
    if (v4.a > v3.a) b = to(b, v3, v4, t);
    vec3 c = mix(a, b, blend) * light;
""" + SHINE + "    fragColor = vec4(c, fade);\n}\n",
    "ink.vert": HEAD + "in vec3 a_info;\nout vec3 v_info;\nvoid main() {\n    v_info = a_info;\n" + BODY,
    "ink.frag": """#version 330 core
in vec2 v_at; in vec3 v_info;
uniform vec4 c0; uniform vec4 c1; uniform vec4 c2; uniform float crease; uniform float light; uniform float gleam;
out vec4 fragColor;
void main() {
    float y = clamp(v_info.y, 0.0, 1.0);
    vec3 c = mix(mix(c0.rgb, c1.rgb, clamp(y * 2.0, 0.0, 1.0)), c2.rgb, clamp(y * 2.0 - 1.0, 0.0, 1.0));
    float shade = mix(1.0, v_info.x > 0.0 ? smoothstep(0.0, 0.6, v_info.x) : 1.0, crease);
    c *= mix(vec3(0.80, 0.56, 0.38), vec3(1.0), shade) * light;
""" + SHINE + "    fragColor = vec4(c, 1.0);\n}\n",
}


def call(name, args):
    result = send("tools/call", {"name": name, "arguments": args})["result"]
    text = " ".join(part.get("text", "") for part in result.get("content", []))
    if result.get("isError"):
        raise SystemExit(name + " " + text[:1500])
    return json.loads(text) if text.startswith("{") else text


def apply(tool, args):
    return call("apply", {"ops": [{"tool": tool, "args": args}]})["done"][0]["result"]


def clips():
    return [item for track in call("inspect", {"clips": True})["tracks"] for item in track.get("items", [])]


if call("inspect", {})["name"] != "vega-teaser":
    apply("load_project", {"path": DATA + "/vega-teaser.drift"})
if call("inspect", {})["name"] != "vega-teaser":
    raise SystemExit("wrong project")
manifest = {"displayName": "Vega Fold", "description": "The Soplos S folds into the Vega V.", "category": "vega"}
known = [p["id"] for p in apply("list_procedurals", {})["procedurals"]]
if "user.vega_fold" in known:
    print(str(apply("update_procedural", {"id": "user.vega_fold", "files": FILES}))[:600])
else:
    print(str(apply("create_procedural", {"slug": "vega_fold", "manifest": manifest, "files": FILES}))[:600])
old = [c["id"] for c in clips() if c["name"].startswith("teaser_")]
if old:
    apply("delete_clips", {"clips": old})
if not any(c["name"] == "Vega Fold" for c in clips()):
    apply("add_procedural", {"id": "user.vega_fold", "at": 0, "duration": 15, "name": "Vega Fold"})
state = call("inspect", {"clips": True})
print(state["dur"], [[i["name"] for i in t.get("items", [])] for t in state["tracks"] if t.get("items")])
apply("save_project", {})
if "export" in sys.argv:
    out = DATA + "/project-vega.mp4"
    apply("export_video", {"path": out})
    while True:
        time.sleep(2)
        export = call("inspect", {})["export"]
        if not export.get("active"):
            break
    print(export, os.path.getsize(out))
else:
    for moment in sys.argv[1:]:
        print(moment, call("capture", {"at": float(moment), "full": True})["path"])
