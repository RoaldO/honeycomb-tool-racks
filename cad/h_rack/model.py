"""H-rack model: layout of the cells, then the real plates (base, side plates, bars).

The cells come first (layout()); everything else follows from them:
- the bars are the union of the full-walled outer hexes of their own cells plus a straight
  band from the outer edge up to the zigzag valley, minus *all* holes (front and back), so
  each bar ends on the cell walls along a zigzag and never cuts a cell;
- the side plate steps from FRONT_H to BACK_H halfway between the two zigzag valleys;
- a slot in the side plate is the bar's end tab plus clearance;
- the side honeycomb is a fixed raster clipped to the plate minus frame and slot margins.
"""
import math
from dataclasses import dataclass, field

from build123d import (Align, Axis, Box, Kind, Part, Plane, Polygon, Pos, Rectangle, Rot,
                       Sketch, Text, chamfer, extrude, mirror, offset)

from cad import gridfinity as g
from cad.h_rack import params as p

SQ3 = math.sqrt(3)
Z0 = g.floor_top(p.FLOOR)
BARS = (("front_mid", True, p.FRONT_MID), ("front_top", True, p.FRONT_TOP),
        ("back_mid", False, p.BACK_MID), ("back_top", False, p.BACK_TOP))


@dataclass
class Layout:
    name: str
    nx: int
    hex: float
    rot: bool
    x_wall: float
    W: float = 0.0
    D: float = 0.0
    xin: float = 0.0                 # inner face of the side plates (x)
    pitch: float = 0.0
    r_hole: float = 0.0              # circumradius of a hole
    r_out: float = 0.0               # circumradius of a cell incl. its full wall
    front: list = field(default_factory=list)   # cell centres (x, y)
    back: list = field(default_factory=list)
    front_end: float = 0.0           # zigzag valley of the front bar (deepest point)
    back_start: float = 0.0
    front_band: float = 0.0          # straight band of the front bar ends here: the centre of
    back_band: float = 0.0           # the lowest last-level cell, so the band never runs along
                                     # a hex edge or through a hex vertex (chamfer-safe)
    front_cap: float = 0.0           # end blocks next to the side plates fill up to here, so
    back_cap: float = 0.0            # no open gap is left between the bars at the plates
    front_cap_x: float = 0.0         # end blocks run from |x| = cap_x to the side plate
    back_cap_x: float = 0.0
    y_step: float = 0.0              # side plate steps from FRONT_H to BACK_H here

    @property
    def cells(self):
        return self.front + self.back


def layout(name) -> Layout:
    v = p.VARIANTS[name]
    L = Layout(name, v["nx"], v["hex"], v["rot"], v["x_wall"])
    L.W, L.D = g.size(L.nx), g.size(p.NY)
    L.xin = L.W / 2 - p.PLATE_T
    d = L.hex
    L.pitch = d + p.HEX_WALL
    step = L.pitch * SQ3 / 2                      # distance between cell levels
    L.r_hole = d / SQ3
    L.r_out = (d / 2 + p.HEX_WALL) * 2 / SQ3
    # rows run along a; levels are stacked along b. A hole reaches d/2 along a (flat) and
    # r_hole along b (vertex).
    lim_x, lim_y = L.xin - L.x_wall, L.D / 2 - p.EDGE
    lim_a, lim_b = (lim_y, lim_x) if L.rot else (lim_x, lim_y)
    n = int((2 * lim_b - 2 * L.r_hole) / step + 1e-9) + 1
    levels = [(j - (n - 1) / 2) * step for j in range(n)]

    def row(off):
        return [off + k * L.pitch for k in range(-50, 51)
                if abs(off + k * L.pitch) + d / 2 <= lim_a + 1e-9]

    r0, r1 = row(0.0), row(L.pitch / 2)
    first, second = (r0, r1) if len(r0) >= len(r1) else (r1, r0)
    cells = [(a, b) for j, b in enumerate(levels) for a in (first if j % 2 == 0 else second)]
    cells = [(b, a) for a, b in cells] if L.rot else cells
    ys = sorted({round(y, 6) for _, y in cells})
    split = (ys[v["front_levels"] - 1] + ys[v["front_levels"]]) / 2
    L.front = [c for c in cells if c[1] < split]
    L.back = [c for c in cells if c[1] > split]
    if L.rot:
        a_out = d / 2 + p.HEX_WALL                # flat of a cell incl. wall, along y
        xs = sorted({round(x, 6) for x, _ in cells})
        L.front_band = min(max(y for x, y in L.front if round(x, 6) == c) for c in xs)
        L.back_band = max(min(y for x, y in L.back if round(x, 6) == c) for c in xs)
        L.front_end, L.back_start = L.front_band + a_out, L.back_band - a_out
    else:
        L.front_band = max(y for _, y in L.front)
        L.back_band = min(y for _, y in L.back)
        L.front_end = L.front_band + L.r_out / 2
        L.back_start = L.back_band - L.r_out / 2
    L.y_step = (L.front_end + L.back_start) / 2
    # end blocks: up to the zigzag valley; on a hex flat (rot) that line merges cleanly, on
    # the vertices (not rot) it would pass through them, so stay CAP_CLEAR below
    clear = 0.0 if L.rot else p.CAP_CLEAR
    L.front_cap, L.back_cap = L.front_end - clear, L.back_start + clear
    # from a quarter pitch past the outermost own cell next to the gap (all own cells: rot)
    for front, own, band in ((True, L.front, L.front_band), (False, L.back, L.back_band)):
        edge = own if L.rot else [c for c in own if abs(c[1] - band) < 1e-6]
        x = max(abs(x) for x, _ in edge) + L.pitch / 4
        if front:
            L.front_cap_x = x
        else:
            L.back_cap_x = x
    return L


# ---------------------------------------------------------------- 2D helpers
def hexagon(cx, cy, r, vertex_on_x):
    a0 = 0.0 if vertex_on_x else 90.0
    return Polygon(*[(cx + r * math.cos(math.radians(a0 + 60 * k)),
                      cy + r * math.sin(math.radians(a0 + 60 * k))) for k in range(6)],
                   align=None)


def rect(x0, y0, x1, y1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(abs(x1 - x0), abs(y1 - y0))


def holes(L, cells=None) -> Sketch:
    return Sketch() + [hexagon(x, y, L.r_hole, L.rot) for x, y in (cells or L.cells)]


def tab_span(L, front):
    """y range of a bar's end tabs."""
    if front:
        return -L.D / 2 + p.TAB_INSET_OUT, L.front_cap - p.TAB_INSET_SPLIT
    return L.back_cap + p.TAB_INSET_SPLIT, L.D / 2 - p.TAB_INSET_OUT


def bar_sketch(L, front) -> Sketch:
    own = L.front if front else L.back
    band = (rect(-L.xin, -L.D / 2, L.xin, L.front_band) if front
            else rect(-L.xin, L.back_band, L.xin, L.D / 2))
    region = band + [hexagon(x, y, L.r_out, L.rot) for x, y in own]
    for s in (-1, 1):                              # end blocks next to the side plates
        region += (rect(s * L.front_cap_x, L.front_band, s * L.xin, L.front_cap) if front
                   else rect(s * L.back_cap_x, L.back_cap, s * L.xin, L.back_band))
    region = region & rect(-L.xin, -L.D / 2, L.xin, L.D / 2)
    region = region - holes(L)
    ty0, ty1 = tab_span(L, front)
    lap = min(0.5, L.x_wall / 2)
    for s in (-1, 1):
        region += rect(s * (L.xin - lap), ty0, s * (L.xin + p.TAB), ty1)
    return region


def side_profile(L):
    """Stepped outline of a side plate in (y, z)."""
    return [(-L.D / 2, Z0), (L.D / 2, Z0), (L.D / 2, Z0 + p.BACK_H), (L.y_step, Z0 + p.BACK_H),
            (L.y_step, Z0 + p.FRONT_H), (-L.D / 2, Z0 + p.FRONT_H)]


def slots(L):
    """(y0, z0, y1, z1) of every slot in a side plate, clearance included."""
    out = []
    for _, front, zb in BARS:
        ty0, ty1 = tab_span(L, front)
        out.append((ty0 - p.SLOT_CL, Z0 + zb - p.SLOT_CL, ty1 + p.SLOT_CL,
                    Z0 + zb + p.BAR_T + p.SLOT_CL))
    return out


def _convex_face(face) -> bool:
    """A cut-off cell may be a trapezium, not an L: compare with its convex hull."""
    pts = sorted({(round(v.X, 6), round(v.Y, 6), round(v.Z, 6)) for v in face.vertices()})
    # the face lies in a plane x = const (YZ sketch): use the two coordinates that vary
    span = [max(q[i] for q in pts) - min(q[i] for q in pts) for i in range(3)]
    i, j = sorted(range(3), key=lambda k: -span[k])[:2]
    pts = sorted({(q[i], q[j]) for q in pts})

    def half(seq):
        h = []
        for q in seq:
            while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (q[1] - h[-2][1])
                                   - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(q)
        return h[:-1]

    hull = half(pts) + half(pts[::-1])
    area = abs(sum(hull[k][0] * hull[k - 1][1] - hull[k - 1][0] * hull[k][1]
                   for k in range(len(hull)))) / 2
    return face.area >= 0.98 * area


def side_holes(L) -> list:
    """Honeycomb pieces of a side plate in (y, z): a fixed raster cut to the open region."""
    region = Sketch() + Polygon(*side_profile(L), align=None)
    region = offset(region, -p.SIDE_FRAME, kind=Kind.INTERSECTION)
    for y0, z0, y1, z1 in slots(L):
        m = p.SIDE_SLOT_MARGIN
        region = region - rect(y0 - m, z0 - m, y1 + m, z1 + m)
    r = p.SIDE_CELL / SQ3
    pitch = p.SIDE_CELL + p.SIDE_STRUT
    dz = pitch * SQ3 / 2
    pieces = []
    for j in range(int((p.BACK_H + 20) / dz) + 1):
        zc = Z0 + p.SIDE_FRAME + r + j * dz
        off = 0.0 if j % 2 == 0 else pitch / 2
        for k in range(-12, 13):
            yc = off + k * pitch
            piece = hexagon(yc, zc, r, False) & region
            for f in piece.faces():
                bb = f.bounding_box()
                if (f.area >= p.SIDE_MIN_HOLE and min(bb.size.X, bb.size.Y) >= 3.0
                        and min(e.length for e in f.edges()) >= p.SIDE_MIN_EDGE
                        and _convex_face(f)):
                    pieces.append(f)
    return pieces


# ---------------------------------------------------------------- parts
def _convex(part, edge, faces) -> bool:
    """True for an outside (convex) edge. A chamfer on an inside corner adds material: at a
    zigzag valley that grows into the other bar's cell, in a slot it grows into the tab."""
    mid = edge.position_at(0.5)
    f0, f1 = faces
    n0, n1 = f0.normal_at(mid), f1.normal_at(mid)
    eps = 0.05
    return not part.is_inside(mid - n0 * eps + n1 * eps)


def _soften(part, bed):
    """0.5 mm chamfer on every convex edge except those of the bed face (requirements)."""
    keep = {hash(e) for e in bed.edges()}
    by_edge = {}
    for f in part.faces():
        for e in f.edges():
            by_edge.setdefault(hash(e), []).append(f)
    edges = [e for e in part.edges()
             if hash(e) not in keep and len(by_edge.get(hash(e), [])) == 2
             and _convex(part, e, by_edge[hash(e)])]
    return chamfer(edges, p.EDGE_CHAMFER)


def bar(L, which, soften=True) -> Part:
    name, front, zb = next(b for b in BARS if b[0] == which)
    part = extrude(Plane.XY.offset(Z0 + zb) * bar_sketch(L, front), amount=p.BAR_T)
    if soften:
        part = _soften(part, part.faces().sort_by(Axis.Z)[-1])   # printed upside down
    return part


def side_plate(L, right=True, soften=True) -> Part:
    plane = Plane.YZ.offset(L.xin)
    part = extrude(plane * Polygon(*side_profile(L), align=None), amount=p.PLATE_T)
    for y0, z0, y1, z1 in slots(L):
        x1 = L.xin + p.TAB + p.SLOT_CL
        part -= Pos((L.xin - 1 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
            x1 - (L.xin - 1), y1 - y0, z1 - z0)
    cut = Sketch() + side_holes(L)
    part -= extrude(Plane.YZ.offset(L.xin - 1) * cut, amount=p.PLATE_T + 2)
    if soften:
        part = _soften(part, part.faces().sort_by(Axis.X)[-1])   # printed on its outer face
    return part if right else mirror(part, Plane.YZ)


def base(L, soften=True) -> Part:
    part = Pos(-L.W / 2, -L.D / 2) * g.base(L.nx, p.NY, p.FLOOR)
    ridges = Part()
    for s in (-1, 1):
        x0 = s * (L.xin - p.RIDGE_W / 2)
        ridges += Pos(x0, 0, Z0 + p.RIDGE_H / 2) * Box(
            p.RIDGE_W, L.D - 2 * p.RIDGE_INSET, p.RIDGE_H)
    if soften:
        top = next(f for f in part.faces() if abs(f.center().Z - Z0) < 1e-6
                   and f.normal_at().Z > 0.9)
        part = chamfer(top.outer_wire().edges(), p.EDGE_CHAMFER)
        ridges = chamfer(ridges.edges().filter_by_position(Axis.Z, Z0 + 0.01, Z0 + 99),
                         p.EDGE_CHAMFER)
    return part + ridges


def assembly(name, soften=True) -> dict:
    L = layout(name)
    parts = {"base": base(L, soften), "side_r": side_plate(L, True, soften),
             "side_l": side_plate(L, False, soften)}
    for which, _, _ in BARS:
        parts[which] = bar(L, which, soften)
    return parts


def print_orientation(key, part) -> Part:
    """The part as it lies on the bed, bottom at z = 0, centred on x = y = 0."""
    if key.startswith("side"):
        part = (Rot(0, 90, 0) if key == "side_r" else Rot(0, -90, 0)) * part
    elif key != "base":
        part = Rot(180, 0, 0) * part
    bb = part.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


# ---------------------------------------------------------------- test slices
def _largest(part):
    """Keep the biggest solid: a crop through the honeycomb can leave loose crumbs.
    (Part(solid.wrapped) gives an empty Part with volume 0: return the Solid itself.)"""
    return max(part.solids(), key=lambda s: s.volume)


def _engrave_bed(part, text) -> Part:
    """Engrave `text` mirrored into the bed face (z = 0), so it reads when the piece is turned
    over, on the first spot where the text plus 1 mm all round is solid material."""
    t = extrude(Text(text, font_size=p.TEXT_H, align=(Align.CENTER, Align.CENTER)),
                amount=p.TEXT_DEPTH).mirror(Plane.YZ)
    tb = t.bounding_box()
    bb = part.bounding_box()
    spots = []
    for rot in (0, 90):
        w, h = ((tb.size.X, tb.size.Y) if rot == 0 else (tb.size.Y, tb.size.X))
        w, h = w + 2, h + 2
        nx, ny = int((bb.size.X - w) / 1.0) + 1, int((bb.size.Y - h) / 1.0) + 1
        for i in range(max(nx, 0)):
            for j in range(max(ny, 0)):
                x, y = bb.min.X + w / 2 + i, bb.min.Y + h / 2 + j
                spots.append((math.hypot(x - bb.center().X, y - bb.center().Y), x, y, rot, w, h))
    for _, x, y, rot, w, h in sorted(spots):          # closest to the middle first
        probe = Pos(x, y, p.TEXT_DEPTH / 2) * Box(w, h, p.TEXT_DEPTH)
        if abs((probe & part).volume - probe.volume) < 1e-3:
            return part - Pos(x, y, 0) * Rot(0, 0, rot) * t
    raise ValueError(f"no solid spot for '{text}' on the bed face")


def _slice_slot_box(L):
    y0, z0, y1, z1 = slots(L)[[b[0] for b in BARS].index(p.SLICE_BAR)]
    mg = p.SLICE_MARGIN
    return (max(y0 - mg, -L.D / 2), max(z0 - mg, Z0), min(y1 + mg, L.D / 2), z1 + mg)


def slice_slot() -> Part:
    """Piece of the real right side plate around the slot of SLICE_BAR, outer face down."""
    L = layout(p.SLICE_VARIANT)
    y0, z0, y1, z1 = _slice_slot_box(L)
    keep = Pos(L.W / 2 - p.PLATE_T / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        p.PLATE_T + 2, y1 - y0, z1 - z0)
    piece = _largest(side_plate(L, True) & keep)
    return _engrave_bed(print_orientation("side_r", piece), f"v{p.SLICE_VERSION['slot']}")


def slice_tab() -> Part:
    """The end of the real SLICE_BAR with its tab, printed upside down like the bar."""
    L = layout(p.SLICE_VARIANT)
    x0, x1 = L.xin - p.SLICE_BAR_LEN, L.xin + p.TAB + 1
    keep = Pos((x0 + x1) / 2, 0, Z0 + 50) * Box(x1 - x0, L.D + 2, 120)
    piece = _largest(bar(L, p.SLICE_BAR) & keep)
    return _engrave_bed(print_orientation(p.SLICE_BAR, piece), f"v{p.SLICE_VERSION['tab']}")
