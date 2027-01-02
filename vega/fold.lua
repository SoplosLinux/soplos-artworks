-- The Soplos S folds into the Vega V, then PROJECT VEGA turns in letter by letter.
local cos, sin, pi, sqrt = math.cos, math.sin, math.pi, math.sqrt
local CX, CY, SS, VS = 540, 720, 0.85, 0.36

local function clamp(x) return math.max(0, math.min(1, x)) end
local function ramp(a, b) return clamp((time - a) / (b - a)) end
local function inout(x) if x < 0.5 then return 4 * x * x * x end return 1 - (-2 * x + 2) ^ 3 / 2 end
local function outback(x) local c = 1.4 return 1 + (c + 1) * (x - 1) ^ 3 + c * (x - 1) ^ 2 end
local function rgb(h, p)
  return {tonumber(h:sub(1, 2), 16) / 255, tonumber(h:sub(3, 4), 16) / 255, tonumber(h:sub(5, 6), 16) / 255, p}
end
local function rot(v, k, a)
  local c, s = cos(a), sin(a)
  local d = (v[1] * k[1] + v[2] * k[2] + v[3] * k[3]) * (1 - c)
  return {v[1] * c + (k[2] * v[3] - k[3] * v[2]) * s + k[1] * d,
          v[2] * c + (k[3] * v[1] - k[1] * v[3]) * s + k[2] * d,
          v[3] * c + (k[1] * v[2] - k[2] * v[1]) * s + k[3] * d}
end

-- A fan from the first point through the outline.
local function fan(points, attributes)
  local n = #points - 2
  local mesh = geo.grid(1, 1, n, 1)
  local grid = mesh:get("position")
  local index = {}
  for i = 1, #grid do
    local g = grid[i]
    local x, y = g.x or g[1], g.y or g[2]
    index[i] = y < 0 and 1 or 2 + math.floor((x + 0.5) * n + 0.5)
  end
  local function fill(list)
    local out = {}
    for i, k in ipairs(index) do out[i] = list[k] end
    return buf.from(out)
  end
  mesh:set("position", fill(points))
  for name, list in pairs(attributes) do mesh:set(name, fill(list)) end
  return mesh
end

local gleam = 100 + 1500 * ramp(10.2, 12.0)

---------------------------------------------------------------- the logo
local function curve(list, a, c, b)
  for i = 1, 5 do
    local t = i / 5
    list[#list + 1] = {(1 - t) ^ 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1],
                       (1 - t) ^ 2 * a[2] + 2 * t * (1 - t) * c[2] + t * t * b[2]}
  end
end
local function flap(a, p1, c1, p2, c2, p3, c3, p4, barb)
  local l = {a, p1}
  curve(l, p1, c1, p2) curve(l, p2, c2, p3) curve(l, p3, c3, p4)
  l[#l + 1] = barb
  return l
end
local function mirror(list)
  local out = {}
  for i, p in ipairs(list) do out[i] = {1254 - p[1], p[2]} end
  return out
end

local vArm = {{9.6, 349.7}, {273.9, 257.7}, {375.4, 441.8}, {784, 1204}, {470, 1204}}
local vDark = {{9.6, 349.7}, {273.9, 257.7}, {375.4, 441.8}}
local vFlap = flap({9.6, 349.7}, {137, 78.3}, {151.2, 47.6}, {172.4, 50}, {193.7, 57.1}, {193.7, 87.8}, {193.7, 116.1}, {210.2, 132.6}, {323.5, 241.2})

local yellow = {
  s = {297, 3, 99, 176}, spin = -84.8, z = 0,
  {S = {{297, 3}, {336, 115}, {258, 158}, {99, 243}, {99, 110}}, V = vArm,
   sg = {99, 110, 270, 180, "ffd245", "fecb42", "fec23b"},
   vg = {151.7, 9.6, 252, 784, 1204, {"dd861c", 0}, {"dd861c", 0.245}, {"f6ab2e", 0.38}, {"ffc23b", 0.58}, {"ffd446", 1}}},
  {S = {{297, 3}, {336, 115}, {258, 158}}, V = vDark,
   sg = {297, 3, 290, 150, "f1992b", "ee972b", "ec962b"},
   vg = {109, 9.6, 252, 375.4, 441.8, {"f39a2d", 0}, {"dd8220", 1}}},
  {S = flap({297, 3}, {412, 57}, {425, 63}, {424, 72}, {421, 81}, {408, 81}, {396, 81}, {389, 88}, {343, 136}), V = vFlap, flap = true,
   sg = {343, 136, 420, 60, "ffc33e", "fecd43", "ffd449"},
   vg = {90, 9.6, 48, 323.5, 349.7, {"ffc640", 0}, {"ffd84e", 1}}},
}
local orange = {
  flip = 41.7, z = -6,
  {S = {{213, 493}, {177, 379}, {260, 328}, {413, 243}, {413, 376}}, V = mirror(vArm),
   sg = {225, 440, 412, 300, "fb6431", "ff8a30", "ffb038"},
   vg = {61.8, 470, 252, 1244.4, 1204, {"ffb640", 0}, {"ffa235", 0.3}, {"fd8230", 0.6}, {"fb6331", 0.92}}},
  {S = {{213, 493}, {177, 379}, {260, 328}}, V = mirror(vDark),
   sg = {250, 340, 215, 480, "d13d32", "d64136", "d74033"},
   vg = {71, 878.6, 252, 1244.4, 441.8, {"dc4638", 0}, {"be3029", 1}}},
  {S = flap({213, 493}, {93, 431}, {85, 428}, {85, 422}, {85, 417}, {96, 414}, {107, 411}, {113, 405}, {165, 347}), V = mirror(vFlap), flap = true,
   sg = {205, 480, 165, 360, "fb5a37", "fa5c3b", "fb6243"},
   vg = {90, 930.5, 48, 1244.4, 349.7, {"f95a3a", 0}, {"fd6c48", 1}}},
}
local black = {
  turn = true, z = 3,
  {S = {{258, 158}, {99, 243}, {260, 328}}, V = {{627, 180}, {527, 365}, {627, 550}},
   sg = {0, 158, 0, 328, "141213", "161415", "161415"},
   vg = {90, 527, 180, 627, 550, {"121011", 0}, {"1d1a1b", 1}}},
  {S = {{258, 158}, {413, 243}, {260, 328}}, V = {{627, 180}, {727, 365}, {627, 550}},
   sg = {0, 158, 0, 328, "2a2927", "2b2a28", "2b2a28"},
   vg = {90, 627, 180, 727, 550, {"262523", 0}, {"35332f", 1}}},
}

local appear = ramp(0.4, 1.3)
local alpha = clamp(appear * 1.6)
local pulse = 0.8 + 0.2 * outback(appear) - 0.05 * sin(pi * ramp(2.3, 3.1))
if time > 5.2 then pulse = pulse + 0.05 * sin((time - 5.2) * 9) * math.exp(-(time - 5.2) * 4) end

local function center(list, from, to)
  local x, y = 0, 0
  for i = from, to do x = x + list[i][1] y = y + list[i][2] end
  return x / (to - from + 1), y / (to - from + 1)
end

local function fold(group, q)
  local first = group[1]
  local sx, sy, vx, vy
  if group.turn then
    sx, sy, vx, vy = 258.5, 243, 627, 365
  else
    sx, sy = center(first.S, 3, 5)
    vx, vy = center(first.V, 3, 5)
  end
  local bump = sin(pi * q)
  local flat = {0, 0, 1}
  local axis, angle, undo = flat, 0, 0
  if group.spin then angle = math.rad(group.spin) undo = -angle end
  if group.flip then
    local b = math.rad(group.flip)
    axis, angle, undo = {cos(b), sin(b), 0}, pi, -pi
  end
  if group.turn then axis, angle, undo = {0, 1, 0}, 2 * pi, 0 end
  local ox = (CX + (sx - 256) * SS) * (1 - q) + (CX + (vx - 627) * VS) * q
  local oy = (CY + (sy - 256) * SS) * (1 - q) + (CY + (vy - 627) * VS) * q
  for order, piece in ipairs(group) do
    local flatPoints = {}
    for i, s in ipairs(piece.S) do
      local v = piece.V[i]
      local a = {(s[1] - sx) * SS, (s[2] - sy) * SS, 0}
      local b = rot({(v[1] - vx) * VS, (v[2] - vy) * VS, 0}, axis, undo)
      flatPoints[i] = {a[1] * (1 - q) + b[1] * q, a[2] * (1 - q) + b[2] * q, 0}
    end
    if piece.flap and bump > 0.001 then
      local a, b = flatPoints[1], flatPoints[#flatPoints]
      local dx, dy = b[1] - a[1], b[2] - a[2]
      local l = sqrt(dx * dx + dy * dy)
      local crease = {dx / l, dy / l, 0}
      for i, p in ipairs(flatPoints) do
        local r = rot({p[1] - a[1], p[2] - a[2], 0}, crease, 1.9 * bump)
        flatPoints[i] = {r[1] + a[1], r[2] + a[2], r[3]}
      end
    end
    local world = {}
    for i, p in ipairs(flatPoints) do
      local r = rot(p, axis, angle * q)
      if group.spin then r = rot(r, {0.8, 0.6, 0}, 0.75 * bump) end
      world[i] = r
    end
    local a, b, c = world[1], world[2], world[#world]
    local ux, uy, uz = b[1] - a[1], b[2] - a[2], b[3] - a[3]
    local wx, wy, wz = c[1] - a[1], c[2] - a[2], c[3] - a[3]
    local nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
    local facing = math.abs(nz) / (sqrt(nx * nx + ny * ny + nz * nz) + 1e-6)
    local lift = group.flip and -340 * bump or (group.spin and 40 * bump or 260 * bump)
    for i, r in ipairs(world) do
      world[i] = {CX + (ox + r[1] - CX) * pulse, CY + (oy + r[2] - CY) * pulse, r[3] * pulse + lift + group.z - order * 1.5}
    end
    local sg, vg = piece.sg, piece.vg
    local dx, dy = sg[3] - sg[1], sg[4] - sg[2]
    local l = sqrt(dx * dx + dy * dy)
    dx, dy = dx / l, dy / l
    local g = math.rad(vg[1])
    local ex, ey = cos(g), -sin(g)
    local low, high = 1e9, -1e9
    for _, x in ipairs{vg[2], vg[4]} do
      for _, y in ipairs{vg[3], vg[5]} do
        local d = x * ex + y * ey
        low, high = math.min(low, d), math.max(high, d)
      end
    end
    local uniforms = {
      sline = {dx, dy, sg[1] * dx + sg[2] * dy, sg[3] * dx + sg[4] * dy},
      s0 = rgb(sg[5], 0), s1 = rgb(sg[6], 0.5), s2 = rgb(sg[7], 1),
      vline = {ex, ey, low, high}, blend = q, light = 0.7 + 0.3 * facing ^ 0.8, fade = alpha, gleam = gleam,
    }
    for i = 0, 4 do
      local stop = vg[6 + i] or vg[#vg]
      uniforms["v" .. i] = rgb(stop[1], stop[2])
    end
    scene:add(fan(world, {sp = piece.S, vp = piece.V}), "paper", uniforms)
  end
end

fold(black, inout(ramp(2.7, 4.5)))
fold(yellow, inout(ramp(2.7, 5.0)))
fold(orange, inout(ramp(3.0, 5.3)))

