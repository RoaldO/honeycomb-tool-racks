"""Plier bin: the agreements from docs/tool-rack-requirements.md (pliers, plier bin)."""
import functools
import itertools
import math

import pytest
from build123d import Pos

from cad import gridfinity as g
from cad.plier_bin import model as m
from cad.plier_bin import params as p


@functools.lru_cache(maxsize=None)
def parts(soften=True):
    return m.assembly(soften)


def test_no_part_touches_another():
    a = parts()
    for k0, k1 in itertools.combinations(a, 2):
        assert (a[k0] & a[k1]).volume < 1e-3, (k0, k1)


def test_no_edge_shorter_than_1_mm():
    """Thin skins and slivers (0.05 mm at the wall ends, 0.2 at the wall steps, both found
    by eye on 2026-12-10) show up as very short edges; the slicer can't print them.
    Checked before the chamfer: where two 0.5 chamfers meet they leave 0.35 mm edges, which
    is chamfer geometry, not a thin wall."""
    for k, part in parts(False).items():
        if k == "base":
            continue                      # Gridfinity foot profile has its own small steps
        short = [e for e in part.edges() if e.length < 1.0]
        assert not short, (k, [round(e.length, 2) for e in short][:5])


def test_side_walls_are_locked_front_to_back_by_the_ridges():
    a = parts(False)
    for k in ("side_r", "side_l"):
        for dy in (-1.0, 1.0):
            assert (Pos(0, dy, 0) * a[k] & a["base"]).volume > 1e-3, (k, dy)


def test_ridge_pocket_is_closed_at_both_ends():
    assert m.ridge_len() / 2 + p.SLOT_CL < m.D / 2 - 3.0


def test_pliers_fit_their_compartments():
    pl = m.pliers()
    for k, part in parts(False).items():
        assert (pl & part).volume < 1e-3, k


def test_handles_are_not_clamped():
    """Roald: the handles must not clamp against the walls (free span 65-75)."""
    assert 2 * m.XIN >= 75.0


def test_compartments_and_steps():
    assert p.CELL_D >= p.HANDLE[1] + 2.0
    assert [m.floor_z(i + 1) - m.floor_z(i) for i in range(p.N - 1)] == [p.STEP] * (p.N - 1)
    assert p.STEP == 15.0
    used = p.N * p.CELL_D + (p.N + 1) * p.PART_T
    assert used <= m.D


def test_every_plier_sticks_out_higher_than_the_one_in_front():
    tops = [m.floor_z(i) + L for i, L in enumerate(p.PLIER_L)]
    assert all(b > a for a, b in zip(tops, tops[1:]))


def test_inside_the_footprint():
    for k, part in parts().items():
        bb = part.bounding_box()
        assert bb.min.X >= -m.W / 2 - 1e-3 and bb.max.X <= m.W / 2 + 1e-3, k
        assert bb.min.Y >= -m.D / 2 - 1e-3 and bb.max.Y <= m.D / 2 + 1e-3, k


def test_tabs_reach_into_the_walls():
    for k, part in parts(False).items():
        if k.startswith(("part", "shelf")):
            bb = part.bounding_box()
            assert math.isclose(bb.max.X, m.XIN + p.TAB, abs_tol=1e-3), k


def test_base_has_all_magnet_holes():
    hole = math.pi * (g.MAGNET_D / 2) ** 2 * g.MAGNET_DEPTH
    ridges = 2 * p.RIDGE_W * m.ridge_len() * p.RIDGE_H
    removed = g.base(p.NX, p.NY, p.FLOOR, magnets=False).volume + ridges - m.base(False).volume
    assert math.isclose(removed, 4 * p.NX * p.NY * hole, rel_tol=0.01)


def test_every_part_prints_flat_on_the_mini():
    flat = {"side": p.WALL_T, "part": p.PART_T, "shel": p.SHELF_T, "base": 12.0}
    for k, part in parts().items():
        bb = m.print_orientation(k, part).bounding_box()
        assert bb.size.X <= 160 and bb.size.Y <= 160, k
        assert bb.size.Z <= flat[k[:4]] + 1e-3, k


def test_no_downward_faces_except_the_foot():
    """Printed flat, nothing but the standard foot profile may hang over (requirements)."""
    for k, part in parts().items():
        if k == "base":
            continue
        pc = m.print_orientation(k, part)
        down = [f for f in pc.faces() if f.normal_at(f.center()).Z < -0.05 and f.center().Z > 0.05]
        assert not down, (k, len(down))
