"""Plier bin (concept, 2026-12-10): 4 spring pliers standing jaws up on a stepped floor.

Same style as the H-rack (flat-printed honeycomb plates, glued), turned around: two side
walls with vertical partitions between them, one compartment per plier front to back, each
floor a step higher so every plier sticks out a bit above the one in front of it.
Plates are ~2/3 as thick as the racks' (Roald: the rack grids could have been thinner).
Requirements: docs/tool-rack-requirements.md (small spring-loaded pliers).

Coordinates as the H-rack: x = width, y = front (-) -> back (+), z = up, footprint centred.
"""
from cad import gridfinity as g

NX, NY = 2, 2

# ---- the pliers (requirements) --------------------------------------------------
PLIER_L = (120.0, 130.0, 140.0, 150.0)   # front -> back: shortest in front (assumed)
HANDLE = (10.0, 15.0)                     # thickest handle
SPAN = 70.0                               # handle ends, spring open: 65-75

# ---- layout ---------------------------------------------------------------------
N = 4                                     # compartments
CELL_D = 17.0                             # compartment depth (y): 15 handle + 2 (Roald: enough, tight)
STEP = 15.0                               # each floor this much above the one in front (Roald: 15)
PART_H = 40.0                             # partition / wall top above its compartment floor
STEP_LEAD = 1.5                           # wall steps up this far in front of a partition slot
                                          # (stepping at the partition left a 0.2 mm sliver)

# ---- plates (2/3 of the H-rack) -------------------------------------------------
WALL_T = 4.0                              # side walls (rack: 6)
PART_T = 3.0                              # partitions
SHELF_T = 3.0                             # floor shelves of compartments 1..3
TAB = 2.0                                 # into a blind slot of the side wall (wall 4)
SLOT_CL = 0.2                             # as the H-rack (slices v1 passed)

# ---- honeycomb ------------------------------------------------------------------
CELL, STRUT, FRAME = 8.0, 1.6, 2.5
SLOT_MARGIN = 2.0
MIN_HOLE, MIN_EDGE = 8.0, 1.2

FLOOR = g.FLOOR
EDGE_CHAMFER = 0.5                        # every convex edge except the bed face
# Alignment ridges sit UNDER the side walls, in a pocket in the wall's bottom inner edge.
# The pocket stops short of the front and back, so its closed ends lock the wall front-to-back
# too. On the H-rack the ridge only touched the inner face, and one rack's wall slid
# forward/back while the glue cured (Roald, 2026-12-10). The pocket sits on the inner face,
# not as a groove in the middle of the wall: printed on its outer face, a middle groove is
# an 80 mm long roof, while an inner-face pocket is an open pit.
RIDGE_W, RIDGE_H = 2.0, 3.2
RIDGE_INSET = 5.0                         # ridge ends this far from the front/back edge

# ---- printing ---------------------------------------------------------------------
# One bed per group (print orientation); "(r)" = turned 90 deg on the bed. Every part stays
# >= 25 mm from the bed edges. Side walls and the tall partitions are too big to pair up
# within the 160 mm usable bed; the total print time hardly depends on the number of beds.
BEDS = [["base", "shelf_1", "shelf_2(r)"], ["side_r", "shelf_3"], ["side_l"],
        ["part_1", "part_2"], ["part_3", "part_0(r)"], ["part_4"]]

# ---- test slices (docs/plier-bin-testprints.md) -----------------------------------------
SLICE_VERSION = {"wall": 1, "floor": 1, "partition": 1}
SLICE_Y = 26.0                    # slices keep the front 26 mm: partition 0 + 1, the ridge end
SLICE_Z = 18.0                    # ... and the bottom 18 mm above the floor
TEXT_H, TEXT_DEPTH = 5.0, 0.6
