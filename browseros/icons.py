#!/usr/bin/env python3
"""上流のブランドのライセンス（LICENSE-BRAND）に掛かる操作アイコンのうち、MIT / Apache-2.0 の版が無いものを、Progate の絵で描く。

形は id の意味だけから決めている。上流の絵は写さない。溶接の記号は種類が多く、教材では使わないので、共通の 1 枚を指す
（上流と同じ `aliases.toml` の仕組み）。掛け直すと同じ SVG を書く。
"""
import math
import pathlib
import re

DESIGN = pathlib.Path(__file__).resolve().parent.parent / "crates/look/icons/design"
SVG = DESIGN / "svg"
TOP, LEFT, RIGHT, INK = "#e2e8ef", "#b8c3cf", "#8e9faf", "#34465b"
PALE, SKY, BLUE = "#b9ddf8", "#328bd3", "#236ead"
OUT, ACT, NAV = 2.55, 4.25, 5.6
CUR = "currentColor"


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def d(pts, close=False):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + ("Z" if close else "")


def fill(pts, c):
    return f'<path d="{d(pts, True)}" fill="{c}"/>'


def line(pts, c=INK, w=OUT, close=False):
    return path(d(pts, close), c, w)


def path(data, c=INK, w=OUT, f="none"):
    return f'<path d="{data}" fill="{f}" stroke="{c}" stroke-width="{n(w)}" stroke-linejoin="round" stroke-linecap="round"/>'


def dot(x, y, r=4, c=BLUE):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c}"/>'


def ring(x, y, r, c=INK, w=OUT, f="none"):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{f}" stroke="{c}" stroke-width="{n(w)}" stroke-linejoin="round" stroke-linecap="round"/>'


def iso(x, y, z, k=1.0, cx=32, cy=32):
    return cx + (x - y) * math.sqrt(3) / 2 * k, cy + (x + y) / 2 * k - z * k


def poly(pts, c, w=OUT):
    return [fill(pts, c), line(pts, w=w, close=True)]


def box(x0, x1, y0, y1, z0, z1, cols=(TOP, LEFT, RIGHT), **kw):
    p = lambda x, y, z: iso(x, y, z, **kw)
    return [
        *poly([p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)], cols[0]),
        *poly([p(x0, y1, z1), p(x1, y1, z1), p(x1, y1, z0), p(x0, y1, z0)], cols[1]),
        *poly([p(x1, y0, z1), p(x1, y1, z1), p(x1, y1, z0), p(x1, y0, z0)], cols[2]),
    ]


NEW = (PALE, SKY, BLUE)


def dashed(a, b, count=4, c=RIGHT, w=OUT):
    out = []
    for i in range(count):
        s, e = i / count, (i + 0.55) / count
        at = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        out.append(line([at(s), at(e)], c, w))
    return out


def arrow(a, b, c=BLUE, w=ACT, head=8):
    t = math.atan2(b[1] - a[1], b[0] - a[0])
    wing = lambda s: (b[0] - head * math.cos(t + s), b[1] - head * math.sin(t + s))
    return [line([a, b], c, w), line([wing(0.6), b, wing(-0.6)], c, w)]


def curve(f, a, b, steps=36):
    return [f(a + (b - a) * i / steps) for i in range(steps + 1)]


def arc(cx, cy, rx, ry, a, b):
    return curve(lambda t: (cx + rx * math.cos(math.radians(t)), cy + ry * math.sin(math.radians(t))), a, b)


def cylinder(cx, top, bottom, rx, ry, cols):
    side = [*arc(cx, top, rx, ry, 180, 0), *arc(cx, bottom, rx, ry, 0, 180)]
    return [*poly(side, cols[1]), *poly(arc(cx, top, rx, ry, 0, 360)[:-1], cols[0])]


M, F = {}, {}

# 拘束（スケッチ）
M["c_horizontal"] = ("Horizontal", [line([(11, 32), (53, 32)], BLUE, ACT), dot(11, 32, 5.5), dot(53, 32, 5.5)])
M["c_vertical"] = ("Vertical", [line([(32, 11), (32, 53)], BLUE, ACT), dot(32, 11, 5.5), dot(32, 53, 5.5)])
M["c_pierce"] = ("Pierce", [*poly([(8, 38), (30, 26), (56, 34), (34, 48)], TOP), *arrow((32, 5), (32, 34)), *dashed((32, 48), (32, 60), 2, BLUE, ACT)])
M["c_group"] = ("Group", [ring(24, 25, 9, BLUE, ACT), line([(38, 32), (48, 32), (48, 46), (38, 46)], BLUE, ACT, True),
                *[line(p) for p in ([(7, 16), (7, 7), (16, 7)], [(48, 7), (57, 7), (57, 16)], [(57, 48), (57, 57), (48, 57)], [(16, 57), (7, 57), (7, 48)])]])
M["constrain"] = ("Constrain", [*poly([(8, 34), (28, 34), (28, 54), (8, 54)], LEFT), *poly([(36, 34), (56, 34), (56, 54), (36, 54)], LEFT), *arrow((8, 18), (28, 18)), *arrow((56, 18), (36, 18))])

# 拘束（組み立て）
M["constraint_mate"] = ("Mate", [*poly([(7, 14), (27, 14), (27, 50), (7, 50)], LEFT), *poly([(37, 14), (57, 14), (57, 50), (37, 50)], LEFT), line([(27, 14), (27, 50)], BLUE, ACT), line([(37, 14), (37, 50)], BLUE, ACT)])
M["constraint_flush"] = ("Flush", [*poly([(7, 24), (28, 24), (28, 54), (7, 54)], LEFT), *poly([(36, 24), (57, 24), (57, 42), (36, 42)], LEFT), line([(5, 14), (59, 14)], BLUE, ACT)])
M["constraint_angle"] = ("Angle", [line([(9, 52), (55, 52)], INK, ACT), line([(9, 52), (44, 14)], INK, ACT), line(arc(9, 52, 30, 30, -47, 0), BLUE, ACT)])
M["constraint_distance"] = ("Distance", [line([(9, 10), (9, 54)], INK, ACT), line([(55, 10), (55, 54)], INK, ACT), *arrow((32, 32), (17, 32)), *arrow((32, 32), (47, 32))])
M["constraint_tangent"] = ("Tangent", [*[ring(32, 26, 17, INK, OUT, LEFT)], line([(7, 45), (57, 45)], BLUE, ACT)])
M["constraint_concentric"] = ("Concentric", [ring(32, 32, 24, INK, OUT, LEFT), ring(32, 32, 13, BLUE, ACT, TOP), dot(32, 32, 3.5)])
M["constraint_insert"] = ("Insert", [*poly([(8, 38), (56, 38), (56, 56), (8, 56)], LEFT), *poly([(24, 6), (40, 6), (40, 48), (24, 48)], SKY), line([(24, 38), (24, 48), (40, 48), (40, 38)], INK)])
M["constraint_point_on_axis"] = ("Point on axis", [*dashed((9, 55), (55, 9), 5, INK), dot(32, 32, 7)])

# 立体・板金・骨組み
M["dome"] = ("Dome", [*poly([(10, 36), *arc(32, 48, 22, 9, 180, 0), (54, 36)], LEFT), *poly([*arc(32, 36, 22, 25, 180, 360), *arc(32, 36, 22, 9, 0, 180)], SKY)])
M["extrude_cut"] = ("Extruded cut", [*box(-13, 13, -13, 13, -14, 4, k=1.05), *poly([iso(x, y, 4, 1.05) for x, y in ((-6, -6), (6, -6), (6, 6), (-6, 6))], BLUE), *arrow((32, 4), (32, 24), SKY)])
M["wedge"] = ("Wedge", [*poly([iso(-14, 12, -9), iso(14, 12, -9), iso(-14, 12, 14)], LEFT), *poly([iso(-14, 12, 14), iso(-14, -12, 14), iso(14, -12, -9), iso(14, 12, -9)], SKY)])
M["helix"] = ("Helix", [line(curve(lambda t: (32 + 18 * math.sin(t), 9 + t * 1.83), 0, 8 * math.pi, 96), BLUE, ACT)])
M["end_plate"] = ("End plate", [*box(-14, 10, -5, 5, -5, 5), *box(10, 14, -13, 13, -13, 13, NEW)])
M["end_cap"] = ("End cap", [*box(-15, 9, -8, 8, -8, 8), *box(9, 13, -8, 8, -8, 8, NEW)])
M["end_cap_inward"] = ("End cap, inward", [*M["end_cap"][1], *arrow((60, 60), (46, 52), BLUE, OUT, 6)])
M["end_cap_outward"] = ("End cap, outward", [*M["end_cap"][1], *arrow((46, 52), (60, 60), BLUE, OUT, 6)])
M["frame_plate"] = ("Plate", [*box(-15, 15, -15, 15, -3, 3, NEW), *[dot(*iso(x, y, 3), 2.6, INK) for x in (-9, 9) for y in (-9, 9)]])
M["frame_cope"] = ("Cope", [*poly([(6, 24), (34, 24), *arc(46, 34, 14, 14, 226, 134), (34, 44), (6, 44)], LEFT), ring(46, 34, 14, BLUE, ACT)])
_g = [*poly([(8, 8), (18, 8), (18, 46), (56, 46), (56, 56), (8, 56)], LEFT)]
M["gusset"] = ("Gusset", [*_g, *poly([(18, 18), (46, 46), (18, 46)], SKY)])
for _k, _x in (("center", 32), ("negative", 17), ("positive", 47)):
    M[f"gusset_side_{_k}"] = (f"Gusset side, {_k}", [*poly([(10, 12), (54, 12), (54, 52), (10, 52)], TOP), *poly([(_x - 4, 12), (_x + 4, 12), (_x + 4, 52), (_x - 4, 52)], SKY)])
M["rotate_member"] = ("Rotate member", [*poly([(22, 24), (42, 24), (42, 40), (22, 40)], LEFT), line(arc(32, 32, 24, 24, -60, 200), BLUE, ACT), *arrow((41, 9.7), (36, 7.5), BLUE, ACT, 7)])
M["jog"] = ("Jog", [line([(7, 44), (25, 44), (39, 20), (57, 20)], INK, 9), line([(7, 44), (25, 44), (39, 20), (57, 20)], SKY, ACT)])
M["sheet_tab"] = ("Tab", [*poly([(8, 30), (56, 30), (56, 54), (8, 54)], LEFT), *poly([(22, 10), (42, 10), (42, 30), (22, 30)], SKY)])
M["midsurface"] = ("Midsurface", [*poly([iso(x, y, 9) for x, y in ((-14, -14), (14, -14), (14, 14), (-14, 14))], TOP), *poly([iso(x, y, 0) for x, y in ((-14, -14), (14, -14), (14, 14), (-14, 14))], SKY), line([iso(-14, 14, -9), iso(14, 14, -9), iso(14, -14, -9)]), *[line([iso(x, y, 9), iso(x, y, -9)]) for x, y in ((-14, 14), (14, 14), (14, -14))]])
M["overhang_analysis"] = ("Overhang analysis", [*poly([(26, 56), (26, 34), (6, 12), (58, 12), (38, 34), (38, 56)], LEFT), line([(26, 34), (6, 12)], BLUE, NAV), line([(38, 34), (58, 12)], BLUE, NAV)])
_s = [p for i in range(12) for p in arc(32, 32, 24 if i % 2 else 18, 24 if i % 2 else 18, i * 30 + 3, i * 30 + 27)[::12]]
M["shaft_spline"] = ("Shaft spline", [*poly(_s, SKY), ring(32, 32, 8, INK, OUT, TOP)])
M["dogbone"] = ("Dogbone", [*poly([(6, 6), (58, 6), (58, 58), (6, 58)], LEFT), *[ring(x, y, 5, INK, OUT, BLUE) for x in (19, 45) for y in (19, 45)], fill([(18, 18), (46, 18), (46, 46), (18, 46)], SKY)])
M["airfoil"] = ("Airfoil", [path("M7 38C10 20 30 17 57 42C38 40 15 48 7 38Z", INK, OUT, SKY)])
M["extend_law"] = ("Extend by law", [*poly([(6, 24), (32, 14), (32, 46), (6, 56)], LEFT), *poly([(32, 14), *curve(lambda t: (46 + 9 * math.sin(t), 9 + 32 * t / math.pi / 2), 0, 2 * math.pi), (32, 46)], SKY)])
M["face_offset_curve"] = ("Offset curve on face", [*poly([iso(x, y, 0, 0.92) for x, y in ((-18, -18), (18, -18), (18, 18), (-18, 18))], TOP), line([iso(-11 + 22 * t / 20, 7 * math.sin(t / 3.2) + 5, 0, 0.92) for t in range(21)], INK), line([iso(-11 + 22 * t / 20, 7 * math.sin(t / 3.2) - 5, 0, 0.92) for t in range(21)], BLUE, ACT)])

# T スプライン
_t = [*poly([iso(x, y, 0, 0.92) for x, y in ((-18, -18), (18, -18), (18, 18), (-18, 18))], TOP)]
_l = lambda a, b, c=INK, w=OUT: line([iso(*a, 0, 0.92), iso(*b, 0, 0.92)], c, w)
_grid = [_l((-6, -18), (-6, 18)), _l((6, -18), (6, 18)), _l((-18, -6), (18, -6)), _l((-18, 6), (18, 6))]
M["tspline"] = ("T-spline", [*_t, *_grid, *[dot(*iso(x, y, 0, 0.92), 3.4) for x in (-6, 6) for y in (-6, 6)]])
M["tspline_split"] = ("Split T-spline", [*_t, _l((0, -18), (0, 18), BLUE, ACT), _l((-18, 0), (18, 0), BLUE, ACT)])
M["tspline_split_lengthwise"] = ("Split T-spline lengthwise", [*_t, _l((-18, 0), (18, 0), BLUE, ACT)])
M["tspline_split_crosswise"] = ("Split T-spline crosswise", [*_t, _l((0, -18), (0, 18), BLUE, ACT)])
M["tspline_merge"] = ("Merge T-spline", [*_t, *arrow(iso(-15, 0, 0, 0.92), iso(-3, 0, 0, 0.92)), *arrow(iso(15, 0, 0, 0.92), iso(3, 0, 0, 0.92))])

# 作図・図面
M["plane_auto"] = ("Automatic plane", [*poly([iso(x, y, -4, 0.92) for x, y in ((-18, -18), (18, -18), (18, 18), (-18, 18))], PALE), line([(32, 8), (32, 26)], BLUE, ACT), line([(23, 17), (41, 17)], BLUE, ACT)])
M["plane_square_to_line"] = ("Plane square to a line", [line([iso(-26, 0, 0), iso(0, 0, 0)]), *poly([iso(0, y, z) for y, z in ((-15, -15), (15, -15), (15, 15), (-15, 15))], PALE), *arrow(iso(0, 0, 0), iso(26, 0, 0))])
M["rect_edge_center"] = ("Rectangle from an edge centre", [line([(9, 16), (55, 16), (55, 48), (9, 48)], BLUE, ACT, True), dot(9, 32, 6, INK), dot(55, 16, 5, INK)])
M["sketch3d"] = ("3D sketch", [*[line([(26, 40), p]) for p in ((26, 8), (6, 54), (56, 52))], line([(26, 24), (44, 18), (50, 36), (34, 54)], BLUE, ACT), *[dot(x, y, 4) for x, y in ((26, 24), (44, 18), (50, 36), (34, 54))]])
M["merge_lines"] = ("Merge lines", [line([(8, 20), (28, 20)], INK, ACT), line([(36, 20), (56, 20)], INK, ACT), line([(8, 46), (56, 46)], BLUE, ACT), *arrow((32, 26), (32, 38), BLUE, OUT, 5)])
M["drawing_centre_line"] = ("Centre line", [line([(18, 10), (18, 54)], INK, ACT), line([(46, 10), (46, 54)], INK, ACT), line([(32, 5), (32, 22)], BLUE, OUT), line([(32, 30), (32, 34)], BLUE, OUT), line([(32, 42), (32, 59)], BLUE, OUT)])
M["eraser"] = ("Eraser", [*poly([(8, 40), (34, 10), (54, 26), (28, 56)], LEFT), *poly([(8, 40), (18, 28), (38, 44), (28, 56)], SKY), line([(34, 57), (56, 57)])])
M["favorite_look"] = ("Favourite look", [*poly([p for i in range(5) for p in ((32 + 26 * math.sin(i * 1.2566), 33 - 26 * math.cos(i * 1.2566)), (32 + 11 * math.sin(i * 1.2566 + 0.6283), 33 - 11 * math.cos(i * 1.2566 + 0.6283)))], SKY)])

# 組み立ての操作・タイムライン
M["collision_auto"] = ("Automatic collision", [ring(23, 36, 16, INK, OUT, LEFT), ring(41, 36, 16, INK, OUT, "none"), fill([*arc(23, 36, 16, 16, -56, 56), *arc(41, 36, 16, 16, 124, 236)], BLUE), line([(32, 5), (32, 14)], BLUE, ACT)])
M["joint_folder"] = ("Joint folder", [*poly([(6, 14), (24, 14), (30, 21), (58, 21), (58, 54), (6, 54)], LEFT), ring(24, 38, 6, BLUE, ACT), ring(42, 38, 6, BLUE, ACT), line([(30, 38), (36, 38)], BLUE, ACT)])
M["timeline_1d"] = ("Timeline in one row", [line([(6, 32), (58, 32)]), *[p for x in (8, 26, 44) for p in poly([(x, 25), (x + 12, 25), (x + 12, 39), (x, 39)], SKY if x == 26 else LEFT)]])
M["timeline_2d"] = ("Timeline in rows", [line([(14, 16), (14, 48), (50, 48)]), line([(14, 16), (50, 16)]), *[p for x, y in ((8, 9), (26, 9), (44, 9), (26, 41), (44, 41)) for p in poly([(x, y), (x + 12, y), (x + 12, y + 14), (x, y + 14)], SKY if y > 9 else LEFT)]])


def scope(kind, c, ink, w):
    """つかんで動かす範囲: 部品 1 つ・関節・まとまり・全体"""
    sq = lambda x, y, on: [fill([(x, y), (x + 16, y), (x + 16, y + 16), (x, y + 16)], c) if on else "", line([(x, y), (x + 16, y), (x + 16, y + 16), (x, y + 16)], ink, w, True)]
    on = {"none": (), "joint": (), "subassembly": (0, 1), "assembly": (0, 1, 2)}[kind]
    cells = [s for i, (x, y) in enumerate(((9, 9), (39, 9), (9, 39))) for s in sq(x, y, i in on)]
    tail = {"none": [line([(42, 42), (55, 55)], c, w), line([(55, 42), (42, 55)], c, w)], "joint": [ring(47, 47, 8, c, w), line([(25, 25), (41, 41)], c, w)]}
    return [s for s in cells if s] + tail.get(kind, [line([(47, 40), (47, 55)], c, w), line([(40, 47), (55, 47)], c, w)])


for _k in ("assembly", "joint", "none", "subassembly"):
    M[f"drag_scope_{_k}"] = (f"Drag scope, {_k}", scope(_k, BLUE, INK, OUT))
    F[f"drag_{_k}"] = (f"Drag {_k}", scope(_k, CUR, CUR, ACT))

# 視点: 見えている面だけを塗った立方体。裏の面は、向きの矢印を付けて分ける
_faces = {
    "top": [(-13, -13, 13), (13, -13, 13), (13, 13, 13), (-13, 13, 13)],
    "front": [(-13, 13, 13), (13, 13, 13), (13, 13, -13), (-13, 13, -13)],
    "right": [(13, -13, 13), (13, 13, 13), (13, 13, -13), (13, -13, -13)],
}


def view(hit, back=None):
    out = []
    for name, pts in _faces.items():
        out += poly([iso(*p, 1.0) for p in pts], SKY if name in hit else TOP)
    return out + (arrow(*back) if back else [])


M["view_iso"] = ("Isometric view", view(("top", "front", "right")))
M["view_top"] = ("Top view", view(("top",)))
M["view_front"] = ("Front view", view(("front",)))
M["view_right"] = ("Right view", view(("right",)))
M["view_bottom"] = ("Bottom view", view((), ((32, 61), (32, 47))))
M["view_back"] = ("Back view", view((), ((57, 5), (45, 13))))
M["view_left"] = ("Left view", view((), ((7, 5), (19, 13))))

# 窓・欄（単色）
_win = lambda f: [path("M8 12L56 12L56 52L8 52Z", CUR, NAV - 1), line([(8, 23), (56, 23)], CUR, ACT), *f]
_here = [fill([(16, 30), (48, 30), (48, 45), (16, 45)], CUR)]
_other = [line([(8, 8), (42, 8), (42, 34), (8, 34)], CUR, ACT, True), path("M22 44L22 56L56 56L56 22L52 22", CUR, ACT)]
F["window_here"] = ("This window", _win(_here))
F["window_other"] = ("Another window", _other)
_panel = lambda x, y, w, h: [path("M8 10L56 10L56 54L8 54Z", CUR, ACT), fill([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], CUR)]
F["panel_dock_left"] = ("Dock left", _panel(8, 10, 16, 44))
F["panel_dock_right"] = ("Dock right", _panel(40, 10, 16, 44))
F["panel_dock_bottom"] = ("Dock bottom", _panel(8, 38, 48, 16))
F["panel_float"] = ("Float", _panel(24, 24, 20, 17))
F["panel_popout"] = ("Pop out", [path("M30 12L10 12L10 54L52 54L52 34", CUR, ACT), *arrow((28, 36), (54, 10), CUR, ACT, 13)])
F["panel_reset_height"] = ("Reset height", [line([(10, 8), (54, 8)], CUR, ACT), line([(10, 56), (54, 56)], CUR, ACT), *arrow((32, 32), (32, 17), CUR, ACT), *arrow((32, 32), (32, 47), CUR, ACT)])

# 単色の操作
_eye = path("M6 32Q32 6 58 32Q32 58 6 32Z", CUR, ACT)
F["isolate"] = ("Isolate", [_eye, dot(32, 32, 8, CUR)])
F["unisolate"] = ("End isolate", [_eye, dot(32, 32, 8, CUR), line([(12, 54), (52, 10)], CUR, ACT)])
F["link"] = ("Link", [path("M28 20L36 12Q44 6 51 13Q58 20 52 28L44 36", CUR, NAV), path("M36 44L28 52Q20 58 13 51Q6 44 12 36L20 28", CUR, NAV), line([(25, 39), (39, 25)], CUR, NAV)])
F["link_broken"] = ("Broken link", [*F["link"][1][:2], line([(14, 12), (19, 18)], CUR, ACT), line([(50, 52), (45, 46)], CUR, ACT)])
_turn = lambda a, b: [line(arc(32, 33, 20, 20, a, b), CUR, NAV)]
F["reload"] = ("Reload", [*_turn(-30, 260), line([(35, 24), (50, 23), (52, 9)], CUR, NAV)])
F["reset"] = ("Reset", [*_turn(-80, 210), line([(29, 24), (14, 23), (12, 9)], CUR, NAV)])
F["briefcase"] = ("Briefcase", [path("M8 20L56 20L56 52L8 52Z", CUR, NAV - 1), path("M23 20L23 11L41 11L41 20", CUR, ACT), line([(8, 34), (56, 34)], CUR, ACT)])
F["find_kinds"] = ("Find by kind", [ring(26, 26, 17, CUR, NAV - 1), line([(39, 39), (55, 55)], CUR, NAV), line([(18, 22), (34, 22)], CUR, ACT), line([(18, 31), (28, 31)], CUR, ACT)])
F["review_mark"] = ("Review mark", [path("M8 10L56 10L56 44L34 44L22 56L22 44L8 44Z", CUR, NAV - 1), line([(21, 27), (29, 34), (43, 20)], CUR, ACT)])
F["prefs_pen"] = ("Pen", [path("M10 54L14 40L42 12L52 22L24 50Z", CUR, NAV - 1), line([(35, 19), (45, 29)], CUR, ACT)])
F["line_width_ideal"] = ("Ideal line width", [line([(8, 16), (56, 16)], CUR, 2), line([(8, 32), (56, 32)], CUR, 2), line([(8, 48), (56, 48)], CUR, 2)])
F["line_width_paper"] = ("Paper line width", [line([(8, 14), (56, 14)], CUR, 2), line([(8, 29), (56, 29)], CUR, ACT), line([(8, 47), (56, 47)], CUR, 8)])

# 溶接（共通の 1 枚）
M["own_weld"] = ("Weld", [*poly([(6, 38), (32, 38), (32, 54), (6, 54)], LEFT), *poly([(32, 12), (48, 12), (48, 54), (32, 54)], TOP), *poly([(18, 38), (32, 24), (32, 38)], SKY)])
F["own_weld_flat"] = ("Weld", [path("M8 50L56 50", CUR, NAV), line([(32, 50), (32, 14)], CUR, NAV), fill([(12, 50), (32, 30), (32, 50)], CUR)])

ALIAS = "# Progate: 教材で使わない溶接の絵は、共通の 1 枚で出す（browseros/icons.py が書く）"


def main():
    for family, icons in (("model", M), ("flat", F)):
        for name, (title, parts) in icons.items():
            body = "\n".join(f"  {p}" for p in parts)
            (SVG / family / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">\n  <title>{title}</title>\n{body}\n</svg>\n', encoding="utf-8")
    table = DESIGN / "aliases.toml"
    weld = (pathlib.Path(__file__).parent / "weld-icons.txt").read_text(encoding="utf-8").split()
    lines = [f'{name.split("/")[1]} = "{"own_weld" if name.startswith("model/") else "own_weld_flat"}"' for name in weld]
    kept = table.read_text(encoding="utf-8").split(ALIAS)[0].rstrip("\n")
    table.write_text("\n".join([kept, "", ALIAS, *lines, ""]), encoding="utf-8")
    print(f"{len(M) + len(F)} icons, {len(lines)} weld aliases")


if __name__ == "__main__":
    main()
