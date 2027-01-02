#!/usr/bin/env python3
"""Temporary: turns "Project Vega" in the Ubuntu typeface into trapezoids for the folding scene (glyphs.lua)."""
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.ttLib import TTFont

FONTS = "/usr/share/fonts/truetype/ubuntu/"


def contours(font, name):
    glyphs = font.getGlyphSet()
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    out, now = [], []
    for op, args in pen.value:
        if op == "moveTo":
            now = [args[0]]
        elif op == "lineTo":
            now.append(args[0])
        elif op == "qCurveTo":
            if args[-1] is None:
                raise SystemExit("unsupported contour in " + name)
            for control, end in decomposeQuadraticSegment(args):
                start = now[-1]
                for i in range(1, 9):
                    t = i / 8
                    now.append(tuple((1 - t) ** 2 * start[k] + 2 * t * (1 - t) * control[k] + t * t * end[k] for k in (0, 1)))
        elif op in ("closePath", "endPath"):
            out.append(now)
    return out


def bands(shapes):
    edges = [(a, b) for s in shapes for a, b in zip(s, s[1:] + s[:1]) if abs(a[1] - b[1]) > 1e-6]
    levels = sorted({round(p[1], 3) for s in shapes for p in s})
    merged = [levels[0]]
    for y in levels[1:]:
        if y - merged[-1] > 1.5:
            merged.append(y)
    merged[-1] = levels[-1]
    quads = []
    for low, high in zip(merged, merged[1:]):
        middle, crossing = (low + high) / 2, []
        for a, b in edges:
            if min(a[1], b[1]) <= middle < max(a[1], b[1]):
                def at(y, a=a, b=b):
                    return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
                crossing.append((at(middle), at(low), at(high), 1 if b[1] > a[1] else -1))
        crossing.sort()
        winding = 0
        for i, item in enumerate(crossing):
            if winding == 0:
                start = item
            winding += item[3]
            if winding == 0:
                quads.append((start[1], item[1], low, start[2], item[2], high))
    return quads


def word(text, file, size, baseline, spacing, kerns):
    font = TTFont(FONTS + file)
    scale = size / font["head"].unitsPerEm
    cap = font["OS/2"].sCapHeight * scale
    cmap, metrics = font.getBestCmap(), font["hmtx"]
    pen, items = 0, []
    for ch in text:
        shapes = contours(font, cmap[ord(ch)])
        xs, ys = [p[0] for s in shapes for p in s], [p[1] for s in shapes for p in s]
        items.append((ch, pen, shapes, min(xs), max(xs), min(ys), max(ys)))
        pen += metrics[cmap[ord(ch)]][0] + spacing / scale + kerns.get(ch, 0)
    left, right = items[0][1] + items[0][3], items[-1][1] + items[-1][4]
    offset = 540 - (left + right) / 2 * scale
    lines = []
    for ch, pen, shapes, x0, x1, y0, y1 in items:
        if ch == "V":
            points = shapes[0]
            foot = min((p for p in points if p[1] < 5), key=lambda p: p[0])
            feet = [p[0] for p in points if p[1] < 5]
            top = max(p[1] for p in points)
            notch = min((p for p in points if p[1] > top - 5 and p[0] > (x0 + x1) / 2), key=lambda p: p[0])
        else:
            foot = ((x0 + x1) / 2 - 266, (y0 + y1) / 2 - 500)
            notch = ((x0 + x1) / 2 + 266, (y0 + y1) / 2 + 500)
        dx, dy = notch[0] - foot[0], notch[1] - foot[1]
        length = (dx * dx + dy * dy) ** 0.5

        def place(x, y):
            return offset + (pen + x) * scale, baseline - y * scale
        fx, fy = place(*foot)
        quads = []
        for a, b, low, c, d, high in bands(shapes):
            quads += [*place(c, high), *place(d, high), *place(a, low), *place(b, low)]
        middle = place((x0 + x1) / 2, 0)[0]
        lines.append("{mid=%.2f, base=%.1f, cap=%.2f, fold={%.2f,%.2f,%.4f,%.4f}, q={%s}}" % (
            middle, baseline, cap, fx, fy, -dy / length, -dx / length, ",".join("%.2f" % v for v in quads)))
    print(text, "x", round(place(items[-1][4], 0)[0]), "cap", round(cap), "quads", sum(l.count(",") for l in lines) // 8)
    return "{\n" + ",\n".join(lines) + "}"


with open("glyphs.lua", "w") as out:
    out.write("local PROJECT = " + word("Project", "Ubuntu-M.ttf", 104, 1262, 7, {}) + "\n")
    out.write("local VEGA = " + word("Vega", "Ubuntu-B.ttf", 270, 1490, 0, {"V": -45}) + "\n")
