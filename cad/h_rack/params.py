"""H-rack: every dimension lives here; positions are derived in model.py.

A rack is made of flat-printed plates glued together: a Gridfinity base, two stepped side
plates and four honeycomb bars (front H low, back H high). Tools stand vertically on the
floor through the hex cells. Decisions and what was considered:
docs/tool-rack-requirements.md (H-rack).

Coordinates: x = width, y = front (-) -> back (+), z = up; the footprint is centred on
x = y = 0 and the bottom of the feet is at z = 0.
"""
from cad import gridfinity as g

NY = 2                      # 2 tiles deep against tipping (requirements)

# ---- honeycomb bars --------------------------------------------------------
HEX_WALL = 2.0              # wall between two cells, and the cell walls at the zigzag
EDGE = 2.0                  # min wall between a cell and the front/back edge of the footprint
BAR_T = 8.0                 # bar thickness (z); was 10-12 in the concept, 8 holds a tool fine
# bar bottoms above the floor of the base; the middle bars must not share a height, so the
# 1 mm overlap of the front and back walls at the zigzag never collides
FRONT_MID, FRONT_TOP = 11.0, 37.0
BACK_MID, BACK_TOP = 21.0, 72.0
FRONT_H = FRONT_TOP + BAR_T  # 45: side plate height at the front (flush with the bar top)
BACK_H = BACK_TOP + BAR_T    # 80

# ---- side plates and how the bars sit in them ------------------------------
PLATE_T = 6.0               # side plate thickness (x)
TAB = 3.0                   # bar end tab into a blind slot of the side plate
SLOT_CL = 0.2               # slot clearance around the tab (y, z) and at its end (x);
                            # tuned by the test slice
TAB_INSET_OUT = 3.0         # tab starts this far from the front/back edge: the slot stays closed
TAB_INSET_SPLIT = 0.0       # ... and flush with the end block on the zigzag side: one flat
                            # face, no short edge (1.0 left a 1 mm edge between two 0.5
                            # chamfers, and in L the tab must also cover the 0.8 mm wall at
                            # the cell vertex next to it)

CAP_CLEAR = 1.5             # end blocks stop this far short of the zigzag valley when that
                            # valley runs through hex vertices (chamfer-safe edges >= 1.5)

# side-plate honeycomb: a fixed raster, cut off at the frame and around the slots
# (part cells at the border are fine, Roald 2026-12-08)
SIDE_CELL = 10.0            # across flats
SIDE_STRUT = 2.0
SIDE_FRAME = 3.0            # solid border of the plate
SIDE_SLOT_MARGIN = 2.5      # solid around every slot
SIDE_MIN_HOLE = 12.0        # mm2: smaller cut-off cell pieces are left closed
SIDE_MIN_EDGE = 1.2         # ... and so are pieces with an edge shorter than this: a cell just
                            # clipping the border leaves 0.2-0.4 mm edges and the chamfer fails

# ---- base ------------------------------------------------------------------
FLOOR = g.FLOOR             # floor top at z = 7
RIDGE_W, RIDGE_H = 2.0, 3.2  # alignment ridge on the floor, just inside each side plate
RIDGE_INSET = 2.0           # ridge ends this far from the front/back edge

EDGE_CHAMFER = 0.5          # all edges except the bed face (requirements)

# ---- variants (Roald 2026-12-08) --------------------------------------------
# hex: cell across flats; rot: False = a vertex points front/back, True = a vertex points
# sideways (only possible because the bars print flat); front_levels: how many of the cell
# levels (distinct y of the cell centres, front first) belong to the low front H;
# x_wall: min wall between a cell and the side plate's inner face.
VARIANTS = {
    "S": dict(nx=2, hex=10.0, rot=False, front_levels=3, x_wall=2.0),   # tools <= 8 mm
    "M": dict(nx=3, hex=15.0, rot=False, front_levels=2, x_wall=2.0),   # 9-13 mm
    # L: 23 mm for the 19-22 mm tools. With 2 mm side walls only 5 places fit; 8 places need
    # the outer cells' side vertex 0.8 mm from the side plate (see docs).
    "L": dict(nx=2, hex=23.0, rot=True, front_levels=2, x_wall=0.8),    # 14-22 mm
}

# ---- test slices (docs/h-rack-testprints.md) ---------------------------------
# One pair from the real M parts: a piece of the right side plate around the slot of the
# front middle bar, and the end of that bar with its tab. Same SLOT_CL in every variant.
SLICE_VERSION = {"slot": 1, "tab": 1}   # bump when a parameter that touches the slice changes
SLICE_VARIANT, SLICE_BAR = "M", "front_mid"
SLICE_MARGIN = 6.0          # plate kept around the slot (y, z)
SLICE_BAR_LEN = 20.0        # bar kept inwards from the side plate's inner face
TEXT_H, TEXT_DEPTH = 5.0, 0.6   # engraved version, mirrored into the bed face
