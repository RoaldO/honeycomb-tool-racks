"""H-rack: the agreements from docs/tool-rack-requirements.md, per variant (S, M, L)."""
import functools
import itertools
import math

import pytest
from build123d import Axis, Face, Plane, extrude

from cad import gridfinity as g
from cad.h_rack import model as m
from cad.h_rack import params as p

VARIANTS = list(p.VARIANTS)


@functools.lru_cache(maxsize=None)
def parts(name):
    return m.assembly(name)


@pytest.mark.parametrize("name,places", [("S", 32), ("M", 28), ("L", 8)])
def test_number_of_places(name, places):
    """S/M/L counts as agreed (S 2x2: 32 with 2 mm side walls, M 3x2: 28, L 2x2: 8)."""
    assert len(m.layout(name).cells) == places


@pytest.mark.parametrize("name", VARIANTS)
def test_cells_keep_their_walls(name):
    L = m.layout(name)
    reach_x = L.r_hole if L.rot else L.hex / 2      # vertex sideways when rotated
    reach_y = L.hex / 2 if L.rot else L.r_hole
    for x, y in L.cells:
        assert abs(x) + reach_x <= L.xin - L.x_wall + 1e-6
        assert abs(y) + reach_y <= L.D / 2 - p.EDGE + 1e-6
    for (x0, y0), (x1, y1) in itertools.combinations(L.cells, 2):
        assert math.hypot(x1 - x0, y1 - y0) >= L.pitch - 1e-6     # neighbours: full wall


@pytest.mark.parametrize("name", VARIANTS)
def test_every_cell_is_a_whole_hexagon_in_its_own_bar(name):
    """No trapezium cells: the bed face of every bar shows exactly its own cells, whole."""
    L = m.layout(name)
    hole = 3 * math.sqrt(3) / 2 * L.r_hole ** 2
    for which, front, _ in m.BARS:
        # unchamfered: the 0.5 chamfer on the vertical cell corners trims the bed face a bit
        top = m.bar(L, which, soften=False).faces().sort_by(Axis.Z)[-1]
        inner = top.inner_wires()
        assert len(inner) == len(L.front if front else L.back)
        for w in inner:
            assert math.isclose(Face(w).area, hole, rel_tol=1e-3)


@pytest.mark.parametrize("name", VARIANTS)
def test_a_bar_never_covers_a_cell_of_the_other_bar(name):
    L = m.layout(name)
    for which, front, zb in m.BARS:
        other = L.back if front else L.front
        tube = extrude(Plane.XY.offset(0) * m.holes(L, other), amount=200)
        assert (parts(name)[which] & tube).volume < 1e-3


@pytest.mark.parametrize("name", VARIANTS)
def test_no_part_touches_another(name):
    """Bars sit in the slots with clearance; front/back walls overlap in plan only at other heights."""
    a = parts(name)
    for k0, k1 in itertools.combinations(a, 2):
        assert (a[k0] & a[k1]).volume < 1e-3, (k0, k1)


@pytest.mark.parametrize("name", VARIANTS)
def test_tabs_reach_into_the_slots(name):
    L = m.layout(name)
    for which, _, _ in m.BARS:
        bb = parts(name)[which].bounding_box()
        assert math.isclose(bb.max.X, L.xin + p.TAB, abs_tol=1e-3)
        assert math.isclose(bb.min.X, -(L.xin + p.TAB), abs_tol=1e-3)


@pytest.mark.parametrize("name", VARIANTS)
def test_inside_the_footprint(name):
    L = m.layout(name)
    for k, part in parts(name).items():
        bb = part.bounding_box()
        assert bb.min.X >= -L.W / 2 - 1e-3 and bb.max.X <= L.W / 2 + 1e-3, k
        assert bb.min.Y >= -L.D / 2 - 1e-3 and bb.max.Y <= L.D / 2 + 1e-3, k


@pytest.mark.parametrize("name", VARIANTS)
def test_heights(name):
    a = parts(name)
    assert math.isclose(a["side_r"].bounding_box().max.Z, m.Z0 + p.BACK_H, abs_tol=1e-3)
    assert math.isclose(a["front_top"].bounding_box().max.Z, m.Z0 + p.FRONT_H, abs_tol=1e-3)
    assert math.isclose(m.Z0, 7.0, abs_tol=1e-9)
    # the shortest tool (60 mm) still sticks out of the front H
    assert 60 - p.FRONT_H >= 10


@pytest.mark.parametrize("name", VARIANTS)
def test_base_has_all_magnet_holes(name):
    L = m.layout(name)
    hole = math.pi * (g.MAGNET_D / 2) ** 2 * g.MAGNET_DEPTH
    ridges = 2 * p.RIDGE_W * (L.D - 2 * p.RIDGE_INSET) * p.RIDGE_H
    bare = g.base(L.nx, p.NY, p.FLOOR, magnets=False).volume
    removed = bare + ridges - m.base(L, soften=False).volume
    assert math.isclose(removed, 4 * L.nx * p.NY * hole, rel_tol=0.01)


@pytest.mark.parametrize("name", VARIANTS)
def test_every_part_prints_flat_on_the_mini(name):
    for k, part in parts(name).items():
        bb = m.print_orientation(k, part).bounding_box()
        assert bb.size.X <= 180 and bb.size.Y <= 180, k
        assert bb.size.Z <= (p.PLATE_T if k.startswith("side") else
                             p.BAR_T if k not in ("base",) else 20) + 1e-3, k


@pytest.mark.parametrize("name", VARIANTS)
def test_side_honeycomb_stays_clear_of_slots_and_frame(name):
    L = m.layout(name)
    for f in m.side_holes(L):
        bb = f.bounding_box()           # sketch plane: x = y (world), y = z (world)
        for y0, z0, y1, z1 in m.slots(L):
            mg = p.SIDE_SLOT_MARGIN - 1e-6
            assert (bb.max.X <= y0 - mg or bb.min.X >= y1 + mg or
                    bb.max.Y <= z0 - mg or bb.min.Y >= z1 + mg)
        assert bb.min.Y >= m.Z0 + p.SIDE_FRAME - 1e-6
        assert bb.min.X >= -L.D / 2 + p.SIDE_FRAME - 1e-6
        assert bb.max.X <= L.D / 2 - p.SIDE_FRAME + 1e-6


@pytest.mark.parametrize("name", ["slot", "tab"])
def test_test_slices_are_small_flat_and_carry_their_version(name):
    piece = getattr(m, f"slice_{name}")()
    bb = piece.bounding_box()
    assert math.isclose(bb.min.Z, 0.0, abs_tol=1e-6)
    assert max(bb.size.X, bb.size.Y) <= 45 and bb.size.Z <= p.BAR_T + 1e-3
    assert len(piece.solids()) == 1
    engraved = [f for f in piece.faces()
                if abs(f.center().Z - p.TEXT_DEPTH) < 1e-3 and f.normal_at().Z < -0.9]
    assert engraved, "version not engraved in the bed face"


def test_slot_slice_holds_the_whole_slot_and_tab_slice_the_whole_tab():
    L = m.layout(p.SLICE_VARIANT)
    y0, z0, y1, z1 = m.slots(L)[[b[0] for b in m.BARS].index(p.SLICE_BAR)]
    sy0, sz0, sy1, sz1 = m._slice_slot_box(L)
    assert sy0 < y0 and sy1 > y1 and sz0 < z0 and sz1 > z1
    ty0, ty1 = m.tab_span(L, True)
    assert m.slice_tab().bounding_box().size.Y >= ty1 - ty0
