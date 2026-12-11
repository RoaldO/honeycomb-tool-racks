import math

from build123d import Box, Pos

from cad import gridfinity as g


def test_foot_profile():
    f = g.foot(magnets=False)
    bb = f.bounding_box()
    assert math.isclose(bb.size.X, 41.5, abs_tol=0.01)
    assert math.isclose(bb.size.Z, 4.75, abs_tol=0.01)
    bottom = (f & Pos(0, 0, 0.01) * Box(60, 60, 0.02)).bounding_box()
    assert math.isclose(bottom.size.X, 35.6 + 0.02, abs_tol=0.05)


def test_foot_corners_are_rounded_to_fit_the_baseplate():
    """The baseplate pocket has R4 corners at its 42 mm opening: a square corner rides on them."""
    f = g.foot(magnets=False)
    d = 17.0 + 4.0 / math.sqrt(2)          # pocket corner on the diagonal, per axis
    assert not f.is_inside((d + 0.05, d + 0.05, 4.7))


def test_four_magnet_holes_per_foot():
    hole = math.pi * (g.MAGNET_D / 2) ** 2 * g.MAGNET_DEPTH
    removed = g.foot(magnets=False).volume - g.foot().volume
    assert math.isclose(removed, 4 * hole, rel_tol=0.01)


def test_base_is_feet_plus_a_floor_over_the_footprint():
    b = g.base(3, 2)
    bb = b.bounding_box()
    assert math.isclose(bb.size.X, 125.5, abs_tol=0.01)
    assert math.isclose(bb.size.Y, 83.5, abs_tol=0.01)
    assert math.isclose(bb.max.Z, g.floor_top(), abs_tol=0.01)
    assert math.isclose(g.floor_top(), 7.0, abs_tol=1e-9)
    assert math.isclose(bb.min.X, 0.0, abs_tol=0.01) and math.isclose(bb.min.Y, 0.0, abs_tol=0.01)


def test_base_floor_has_rounded_corners_and_keeps_all_magnet_holes():
    b = g.base(2, 2)
    assert not b.is_inside((0.3, 0.3, g.FOOT_H + 1))        # R3.75 corner, not square
    slab = g.size(2) ** 2 - (4 - math.pi) * g.R_TOP ** 2
    expected = g.feet(2, 2).volume + slab * g.FLOOR
    assert math.isclose(b.volume, expected, rel_tol=0.002)
