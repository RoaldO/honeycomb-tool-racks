"""Plier bin model: base, 2 honeycomb side walls, 5 honeycomb partitions, 3 floor shelves.

Glued from flat-printed plates like the H-rack; helpers (honeycomb pieces, chamfer on convex
edges only, engraving) come from cad.h_rack.model. Each part has its bed face; every other
convex edge gets the 0.5 mm chamfer (requirements).
"""
import math

from build123d import (Axis, Box, Kind, Part, Plane, Polygon, Pos, Rot, Sketch, chamfer, extrude,
                       mirror, offset)

from cad import gridfinity as g
from cad.h_rack.model import _convex_face, _engrave_bed, _largest, _soften, hexagon, rect
from cad.plier_bin import params as p

Z0 = g.floor_top(p.FLOOR)
W, D = g.size(p.NX), g.size(p.NY)
XIN = W / 2 - p.WALL_T                    # inner face of the side walls
SQ3 = math.sqrt(3)


def part_y(j):
    """Front face (y) of partition j (0 = front, N = back)."""
    used = p.N * p.CELL_D + (p.N + 1) * p.PART_T
    return -used / 2 + j * (p.CELL_D + p.PART_T)


def floor_z(i):
    return Z0 + i * p.STEP


def top_z(j):
    """Partition j: as high as the wall over the compartment behind it (the back one: N-1)."""
    return floor_z(min(j, p.N - 1)) + p.PART_H


def honeycomb(region, vertex_up=True):
    """Fixed raster of cells clipped to `region` (a Sketch); only clean convex pieces."""
    r = p.CELL / SQ3
    pitch = p.CELL + p.STRUT
    dz = pitch * SQ3 / 2
    bb = region.bounding_box()
    out = []
    j = 0
    zc = bb.min.Y + r
    while zc < bb.max.Y + r:
        off = 0.0 if j % 2 == 0 else pitch / 2
        k0 = int((bb.min.X - pitch) / pitch) - 1
        for k in range(k0, k0 + int(bb.size.X / pitch) + 4):
            piece = hexagon(off + k * pitch, zc, r, not vertex_up) & region
            for f in piece.faces():
                fb = f.bounding_box()
                if (f.area >= p.MIN_HOLE and min(fb.size.X, fb.size.Y) >= 2.5
                        and min(e.length for e in f.edges()) >= p.MIN_EDGE and _convex_face(f)):
                    out.append(f)
        zc += dz
        j += 1
    return out


# ---------------------------------------------------------------- side wall (YZ plane)
def wall_profile():
    """Stepped outline (y, z): over compartment i (from partition i) the top is top_z(i)."""
    pts = [(-D / 2, Z0), (D / 2, Z0), (D / 2, top_z(p.N))]
    for j in range(p.N - 1, 0, -1):
        y = part_y(j) - p.SLOT_CL - p.STEP_LEAD   # solid wall in front of partition j's slot
        pts += [(y, top_z(j)), (y, top_z(j - 1))]
    pts += [(-D / 2, top_z(0))]
    return pts


def ridge_len():
    return D - 2 * p.RIDGE_INSET


def wall_slots():
    """(y0, z0, y1, z1) of each slot in a side wall: partitions and shelves, with clearance."""
    s = [(part_y(j) - p.SLOT_CL, Z0 - 1, part_y(j) + p.PART_T + p.SLOT_CL, top_z(j) + p.SLOT_CL)
         for j in range(p.N + 1)]
    # the front and back partitions sit 0.25 from the edge: their slots would leave a 0.05 mm
    # skin at the wall ends (Roald spotted it), so those slots run out through the end
    s[0] = (-D / 2 - 1,) + s[0][1:]
    s[p.N] = s[p.N][:2] + (D / 2 + 1,) + s[p.N][3:]
    for i in range(1, p.N):
        y0, y1 = part_y(i) + p.PART_T, part_y(i + 1)
        s.append((y0 - p.SLOT_CL, floor_z(i) - p.SHELF_T - p.SLOT_CL,
                  y1 + p.SLOT_CL, floor_z(i) + p.SLOT_CL))
    return s


def side_wall(right=True, soften=True):
    part = extrude(Plane.YZ.offset(XIN) * Polygon(*wall_profile(), align=None), amount=p.WALL_T)
    for y0, z0, y1, z1 in wall_slots():
        part -= Pos(XIN - 1 + (p.TAB + p.SLOT_CL + 1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
            p.TAB + p.SLOT_CL + 1, y1 - y0, z1 - z0)
    # pocket for the base's ridge: open at the bottom and the inner face, closed at both ends
    px = p.RIDGE_W + p.SLOT_CL + 1
    part -= Pos(XIN - 1 + px / 2, 0, Z0 + (p.RIDGE_H + p.SLOT_CL - 1) / 2) * Box(
        px, ridge_len() + 2 * p.SLOT_CL, p.RIDGE_H + p.SLOT_CL + 1)
    region = offset(Sketch() + Polygon(*wall_profile(), align=None), -p.FRAME,
                    kind=Kind.INTERSECTION)
    for y0, z0, y1, z1 in wall_slots():
        m = p.SLOT_MARGIN
        region = region - rect(y0 - m, z0 - m, y1 + m, z1 + m)
    part -= extrude(Plane.YZ.offset(XIN - 1) * (Sketch() + honeycomb(region)), amount=p.WALL_T + 2)
    if soften:
        part = _soften(part, part.faces().sort_by(Axis.X)[-1])   # printed on its outer face
    return part if right else mirror(part, Plane.YZ)


# ---------------------------------------------------------------- partition (XZ plane)
def _xz(y):
    """Plane at y whose local x = -X (profiles are symmetric) and local y = +Z."""
    return Plane(origin=(0, y, 0), x_dir=(-1, 0, 0), z_dir=(0, 1, 0))


def partition(j, soften=True):
    x = XIN + p.TAB
    outline = rect(-x, Z0, x, top_z(j))
    part = extrude(_xz(part_y(j)) * outline, amount=p.PART_T)
    for sx in (-1, 1):                    # notch over the base's alignment ridge
        nx0 = XIN - p.SLOT_CL             # the ridge is under the wall now
        part -= Pos(sx * (nx0 + (x + 1 - nx0) / 2), part_y(j) + p.PART_T / 2,
                    Z0 + (p.RIDGE_H + p.SLOT_CL) / 2 - 0.5) * Box(x + 1 - nx0, p.PART_T + 2,
                                                                 p.RIDGE_H + p.SLOT_CL + 1)
    region = rect(-XIN + p.FRAME, Z0 + p.FRAME, XIN - p.FRAME, top_z(j) - p.FRAME)
    for i in (j - 1, j):                  # keep solid where a shelf meets it
        if 1 <= i < p.N:
            region = region - rect(-XIN, floor_z(i) - p.SHELF_T - 1.5, XIN, floor_z(i) + 1.5)
    part -= extrude(_xz(part_y(j) - 1) * (Sketch() + honeycomb(region)), amount=p.PART_T + 2)
    if soften:
        part = _soften(part, part.faces().sort_by(Axis.Y)[0])    # printed on its front face
    return part


def shelf(i, soften=True):
    y0, y1 = part_y(i) + p.PART_T, part_y(i + 1)
    x = XIN + p.TAB
    part = Pos(0, (y0 + y1) / 2, floor_z(i) - p.SHELF_T / 2) * Box(2 * x, y1 - y0, p.SHELF_T)
    if soften:
        part = _soften(part, part.faces().sort_by(Axis.Z)[0])    # printed on its underside
    return part


def base(soften=True):
    part = Pos(-W / 2, -D / 2) * g.base(p.NX, p.NY, p.FLOOR)
    ridges = Part()
    for s in (-1, 1):
        ridges += Pos(s * (XIN + p.RIDGE_W / 2), 0, Z0 + p.RIDGE_H / 2) * Box(
            p.RIDGE_W, ridge_len(), p.RIDGE_H)
    if soften:
        top = next(f for f in part.faces() if abs(f.center().Z - Z0) < 1e-6
                   and f.normal_at().Z > 0.9)
        part = chamfer(top.outer_wire().edges(), p.EDGE_CHAMFER)
        ridges = chamfer(ridges.edges().filter_by_position(Axis.Z, Z0 + 0.01, Z0 + 99),
                         p.EDGE_CHAMFER)
    return part + ridges


def pliers():
    """Indication only: per compartment two handles from the floor up to the pivot, jaws above."""
    out = Part()
    for i, L in enumerate(p.PLIER_L):
        y = part_y(i) + p.PART_T + p.CELL_D / 2
        z0, pivot = floor_z(i), floor_z(i) + 0.45 * L
        for s in (-1, 1):
            bottom = (s * (p.SPAN - p.HANDLE[0]) / 2, z0 + p.HANDLE[0] / 2)
            top = (s * 5.0, pivot)
            dx, dz = top[0] - bottom[0], top[1] - bottom[1]
            ln = math.hypot(dx, dz)
            ang = math.degrees(math.atan2(dx, dz))
            h = Box(p.HANDLE[0], p.HANDLE[0], ln)
            out += Pos((bottom[0] + top[0]) / 2, y, (bottom[1] + top[1]) / 2) * Rot(0, ang, 0) * h
        out += Pos(0, y, (pivot + z0 + L) / 2) * Box(12, 8, z0 + L - pivot)
    return out


def assembly(soften=True):
    a = {"base": base(soften), "side_r": side_wall(True, soften),
         "side_l": side_wall(False, soften)}
    for j in range(p.N + 1):
        a[f"part_{j}"] = partition(j, soften)
    for i in range(1, p.N):
        a[f"shelf_{i}"] = shelf(i, soften)
    return a


def print_orientation(key, part):
    """As it lies on the bed: walls on their outer face, partitions on their front face,
    shelves and base as they are. Bottom at z = 0, centred on x = y = 0."""
    if key == "side_r":
        part = Rot(0, 90, 0) * part
    elif key == "side_l":
        part = Rot(0, -90, 0) * part
    elif key.startswith("part"):
        part = Rot(90, 0, 0) * part
    bb = part.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


# ---------------------------------------------------------------- test slices
def _keep(y1, z1, x0=-200.0, x1=200.0):
    """Box from the front edge to y1, from below the base to z1, between x0 and x1."""
    y0, z0 = -D / 2 - 2, -1.0
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def _version(name):
    from cad.h_rack import params as hp
    hp.TEXT_H, hp.TEXT_DEPTH = p.TEXT_H, p.TEXT_DEPTH        # same engraving as the racks
    return f"v{p.SLICE_VERSION[name]}"


def slice_wall():
    """Front-bottom corner of the right side wall: the open slot of partition 0, the slot of
    partition 1, the closed front end of the ridge pocket. Printed on its outer face."""
    y1 = -D / 2 + p.SLICE_Y
    piece = _largest(side_wall(True) & _keep(y1, Z0 + p.SLICE_Z))
    return _engrave_bed(print_orientation("side_r", piece), _version("wall"))


def slice_floor():
    """The base's floor slab with the front end of the right ridge, cut above the feet (the
    foot itself is the standard one). Printed on its underside."""
    y1 = -D / 2 + p.SLICE_Y
    keep = _keep(y1, Z0 + p.RIDGE_H + 1, x0=XIN - 12, x1=W / 2 + 1)
    piece = base(True) & keep & (Pos(0, 0, g.FOOT_H + 50) * Box(200, 200, 100))
    piece = Pos(0, 0, -g.FOOT_H) * _largest(piece)
    return _engrave_bed(Pos(-piece.bounding_box().center().X, -piece.bounding_box().center().Y, 0)
                        * piece, _version("floor"))


def slice_partition():
    """Right bottom corner of partition 1: its tab and the notch over the ridge. Printed on
    its front face."""
    keep = _keep(-D / 2 + p.SLICE_Y, Z0 + p.SLICE_Z, x0=XIN - 14, x1=XIN + 10)
    piece = _largest(partition(1, True) & keep)
    return _engrave_bed(print_orientation("part_1", piece), _version("partition"))
