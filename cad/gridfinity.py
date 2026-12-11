"""Gridfinity bin foot, shared by every model in this repo that stands on a baseplate.

Standard bin foot profile (Gridfinity spec), bottom to top:
0.8 at 45°, 1.8 straight, 2.15 at 45° -> 4.75 high, 41.5 square with R3.75 corners at the top
(35.6 with R0.8 at the bottom). The rounded corners matter: the baseplate pocket has R4 corners
at its 42 mm opening, so a square-cornered foot rides on its corners (2026-12-06, scope foot).

Magnet holes: plain round holes for 6 x 2 mm magnets, glued (Roald, 2026-12-04), on all four
standard positions, 13 mm from the foot centre.

base(): the bare tile, i.e. the feet plus a flat floor slab over the whole footprint
(n * 42 - 0.5, R3.75 corners like the foot tops). Models build on top of it (H-rack, 2026-12-08).
"""
from build123d import (Align, BuildPart, BuildSketch, Cylinder, Part, Plane, Pos, RectangleRounded,
                       extrude)

PITCH = 42.0
CLEAR = 0.5                     # outer size = n * PITCH - CLEAR
TOP = PITCH - CLEAR             # 41.5
R_TOP = 3.75
STEPS = (0.8, 1.8, 2.15)        # 45°, straight, 45°
FOOT_H = sum(STEPS)             # 4.75
BOTTOM = TOP - 2 * (STEPS[0] + STEPS[2])    # 35.6
R_BOTTOM = R_TOP - STEPS[0] - STEPS[2]      # 0.8

MAGNET_D = 6.5                  # 6 x 2 magnet + 0.5 glue gap, no press fit (Roald)
MAGNET_DEPTH = 2.4              # magnet sits just below the surface
MAGNET_OFFSET = 13.0            # from the foot centre, both axes (standard positions)

FLOOR = 2.25                    # base() floor slab above the feet: floor top at z = 7.0


def _layer(z, size, r, h, grow):
    """Rounded square at height z, extruded h; grow > 0: 45° outward (offset-like taper)."""
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(z)):
            RectangleRounded(size, size, r)
        extrude(amount=h, taper=-45 if grow else 0)
    return bp.part


def foot(magnets=True) -> Part:
    """One foot, centred on (0, 0), bottom at z = 0."""
    a, b, c = STEPS
    s1 = BOTTOM + 2 * a
    f = (_layer(0, BOTTOM, R_BOTTOM, a, True)
         + _layer(a, s1, R_BOTTOM + a, b, False)
         + _layer(a + b, s1, R_BOTTOM + a, c, True))
    if magnets:
        for dx in (-1, 1):
            for dy in (-1, 1):
                f -= Pos(dx * MAGNET_OFFSET, dy * MAGNET_OFFSET, 0) * Cylinder(
                    MAGNET_D / 2, MAGNET_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return f


def feet(nx, ny, magnets=True) -> Part:
    """nx x ny feet, the outer corner of the first foot's top at (0, 0) (footprint starts there)."""
    one = foot(magnets)
    out = Part()
    for i in range(nx):
        for j in range(ny):
            out += Pos(TOP / 2 + i * PITCH, TOP / 2 + j * PITCH) * one
    return out


def size(n) -> float:
    """Outer size of n tiles: n * 42 - 0.5."""
    return n * PITCH - CLEAR


def floor_top(floor=FLOOR) -> float:
    """z of the floor top of base(floor)."""
    return FOOT_H + floor


def base(nx, ny, floor=FLOOR, magnets=True) -> Part:
    """Bare tile: nx x ny feet plus a floor slab over the whole footprint (R3.75 corners).

    Same placement as feet(): the footprint starts at (0, 0), bottom at z = 0, floor top at
    floor_top(floor).
    """
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(FOOT_H)):
            RectangleRounded(size(nx), size(ny), R_TOP, align=(Align.MIN, Align.MIN))
        extrude(amount=floor)
    return feet(nx, ny, magnets) + bp.part
