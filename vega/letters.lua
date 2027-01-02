---------------------------------------------------------------- the letters
-- Each glyph is one strip of trapezoids; collapsed rows join the separate ones.
local function glyph(item, a, drop)
  local q, rows = item.q, #item.q / 8 * 4
  local mesh = geo.grid(1, 1, 1, rows - 1)
  local grid = mesh:get("position")
  local c, s = cos(a), sin(a)
  local position, info = {}, {}
  for i = 1, #grid do
    local g = grid[i]
    local x, y = g.x or g[1], g.y or g[2]
    local row = math.floor((y + 0.5) * (rows - 1) + 0.5)
    local k, part, right = (row // 4) * 8, row % 4, x > 0
    local px, py
    if part == 0 then px, py = q[k + 1], q[k + 2]
    elseif part == 1 then px, py = right and q[k + 3] or q[k + 1], q[k + 2]
    elseif part == 2 then px, py = right and q[k + 7] or q[k + 5], q[k + 6]
    else px, py = q[k + 7], q[k + 8] end
    local dx = px - item.mid
    position[i] = {item.mid + dx * c, py + drop, dx * s - 10}
    local f = item.fold
    info[i] = {((px - f[1]) * f[3] + (py - f[2]) * f[4]) / item.cap, 1 - (item.base - py) / item.cap, 1}
  end
  mesh:set("position", buf.from(position))
  mesh:set("info", buf.from(info))
  return mesh
end

local function word(list, start, step, crease, colors)
  for i, item in ipairs(list) do
    local t = ramp(start + (i - 1) * step, start + (i - 1) * step + 0.85)
    if t > 0 then
      local a = (1 - outback(t)) * pi / 2
      scene:add(glyph(item, a, 40 * (1 - t) ^ 3), "ink",
        {c0 = colors[1], c1 = colors[2], c2 = colors[3], light = 0.5 + 0.5 * math.abs(cos(a)), gleam = gleam, crease = crease})
    end
  end
end

word(PROJECT, 6.0, 0.1, 0.35, {rgb("ffeab0", 0), rgb("ffd673", 0), rgb("ffbb42", 0)})
word(VEGA, 6.9, 0.2, 1, {rgb("ffe27a", 0), rgb("ffb52e", 0), rgb("ff6a12", 0)})
