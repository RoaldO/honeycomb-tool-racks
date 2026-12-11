# Tool storage — requirements (start here for a new design)

Collected 2026-12-04 … 2026-12-07 with Roald. On 2026-12-08 Roald decided the leaning
V-notch rack (`cad/tool_rack/`, commit 456a011) is **the wrong path**; this file keeps what
stays true so a new design can start from it without re-asking. The V-rack history (what was
tried and why) stays in `TODO.md` → Tool rack.

## What has to be stored

### Thin and thick tools: ~33 in total

Tweezers, pens, small screwdrivers, scribers. Measured by Roald:

| | Value |
|---|---|
| Diameter range | **4 mm** (scribers) to **22 mm**; next largest 19 mm |
| Most common | around **12–13 mm** (marker-pen thick) |
| Tweezers | between those, including **self-closing ones** (flat but thicker) |
| Split | **7 tools > 13 mm**, **~26 thinner** |
| Shortest | ~**60 mm** (nothing shorter) |
| Longest thin | ~**170+ mm** |
| Longest thick | ~**190 mm** |

Wish: **one reusable system** for all of them. No hole size per tool, and not split over two
systems (that gets messy).

### Small spring-loaded pliers: 4

| | Value |
|---|---|
| Length | 120–150 mm |
| Free span at the handle ends (spring open) | 65–75 mm |
| Thickest handle | 10 × 15 mm |
| Spring | pushes the handles **apart** (a ridge between them holds nothing) |

Roald earlier chose to store them **jaws up**.

## Hard constraints

- **Must not tip over.** Today's four 1×1 pen cups keep falling over. Every bin is **≥ 2 tiles
  deep** in the direction tools lean/stick out. Judge tipping on the **combined** CoG of
  bin + tools (40 g per tool assumed), including the worst case of only some places filled.
- **Gridfinity on the workbench**: baseplate with **2 magnets per tile**. Use the shared
  standard foot `cad/gridfinity.py` (R3.75 corners; square corners ride on the baseplate's
  R4 pocket corners).
- **Magnets in the bin**: plain round holes Ø6.5 × 2.4 mm for 6 × 2 mm magnets, **glued, no
  press fit**, at all 4 standard positions per foot (13 mm from the foot centre). Gluing tip:
  put the magnet on the baseplate's magnet first, so the polarity is always right.
- **Printer: Prusa MINI+**, 180 × 180 bed. `slicer-profiles` keeps a 10 mm margin (160 mm)
  for several parts; **one part up to 4 tiles (167.5 mm) is fine, sliced with `--centre`**
  (Roald 2026-12-07).

## Material and look

- **Tinmorry PETG-Metallic Space Grey** (spool #13, ~810 g left after the swatch). Profile
  `tinmorry-petg-metallic` (235 °C), swatch done. One look for the whole set.
- **Less bulky**: material only on the load path. Use frames, ribs and openings instead of
  closed walls, and don't just shave thickness. Keep the weight low (tipping).
- Open walls as a **honeycomb**: vertex up, struts ≥ 1.6–2 mm, cells ~10–15 mm. Not Voronoi.
- **Edges chamfered 0.5 mm** (less angular, more finished), but not on the bed face.
- Overhang is fine (tools weigh little), but check downward faces per part before slicing.

## How to build it (lessons from the V-rack and the phone stand)

- build123d, real model in `cad/<name>/` (params / model / build), tests in `tests/`, `make`
  target. Test slices first (versioned, engraved), with a plan in `docs/`. See the
  `cad-werkwijze` skill.
- **Folded-plate profiles**: trim each plate end to the line it meets, fuse, then chamfer
  last. Parts with cones or cylinders: chamfer the plate frame and the round parts
  **separately**, then fuse. One chamfer over everything fails on curved concave edges and
  cone seams. Avoid tangent and sliver edges (< ~1 mm); they make the chamfer fail. Keep a
  round boss ≥ 1 mm inside an edge, or let it run ≥ 1 mm into a plate.
- **Glued plates: lock every direction while the glue cures.** On the H-rack the base
  ridges only touched the side plates' inner faces, so a plate could still slide
  front/back. That happened on one rack (Roald, 2026-12-10). From the plier bin on, the
  ridge sits under the wall, in a pocket on the wall's bottom inner edge, closed at both
  ends. It is on the inner face because the wall prints on its outer face: there it is an
  open pit, while a groove in the middle would be a long roof. The racks keep the old
  ridges for a uniform look.
- Clip to the footprint. A slanted wall's outer face easily sticks out 1–3 mm and hits the
  bin behind it (a test caught this).
- Print time of the V-rack in Space Grey, `zuinig`, for reference: fine 4x2 6h47 / 103 g,
  coarse 3x2 5h29 / 79 g.

## New direction: H-rack (2026-12-08, concept)

Roald's idea: an "H" with an extra bar on top, seen from the front, with depth. The
top bar and the middle bar are honeycomb plates, and tools stand **vertically** through
the hex cells on the floor of the base. Two H's stand one behind the other (2 tiles deep).
The back one is higher, so you can see what stands behind. Between them the honeycomb
is split along a **zigzag of cell walls**, not a straight cut, so neither part ends in
half or trapezoid cells. The H's are glued onto a separate Gridfinity base, with a ridge
for alignment.

Concept in SolidCraft (4×2, 16 mm hexes, 38 holes). Roald: "helemaal geweldig". Saved as
`~/.local/share/solidcraft/recovery/h_rack_concept.solidcraft`. In that concept:

- Front H 45 mm above the floor, back H 80 mm. Bars 10/12 mm thick.
- Middle bars at different heights (16–26 / 27–37 mm), so each H keeps a full 2 mm wall
  at the zigzag. The 1 mm overlap in plan then never collides.
- 32 magnet holes Ø6.5 × 2.4 in the base (glued, roomy, no press fit).

Decided (Roald 2026-12-08): **three racks, one parametric design, one hex size each**:

| Rack | Hex (across flats) | Tools | Footprint | Places |
|---|---|---|---|---|
| S | 10 mm | ≤ 8 mm (scribers, small screwdrivers) | 2×2 | 39 |
| M | 15 mm | 9–13 mm (markers, tweezers) | 3×2 | 28 |
| L | 23 mm | 14–22 mm (the 7 thick ones) | 2×2 | 8 (*) |

(*) L at 2×2 gives only **5** places with hexes pointing front-to-back and 6 mm legs.
It gives 8 places with 4 mm legs, or with the hexes turned 90° (only possible when the
bars are printed flat). 8 places for 7 tools leaves 1 spare.

Considered:

- One rack, one size (16 mm): the 19/22 mm tools don't fit, and 4 mm tools wobble ~15°.
- One size of 23 mm: only ~22 places.
- S at 3×2 (60 places): far more than needed.

Decided (Roald 2026-12-08):

- **Flat-printed plates, glued.** Each rack is built from flat plates instead of two
  H's lying on their side. The plates are a base, 2 side plates and 4 honeycomb bars.
  Flat printing means:
  - the hex holes are vertical walls, with no overhang;
  - the print is fast, and the layer lines run around each hole;
  - the seams can go in a hex vertex;
  - the hex orientation is free.
- **L rack: hexes turned 90°.** This gives 8 places instead of 5 and keeps the 6 mm
  side plates.
- M keeps the vertex front-to-back: 28 places, against 25 when turned.

M rack concept in SolidCraft: `~/.local/share/solidcraft/recovery/h_rack_M_flat.solidcraft`.

| Part | Size (mm) | Notes |
|---|---|---|
| Base | 125.5 × 83.5 × 7 | 3×2 feet, 24 magnet holes Ø6.5 × 2.4, inner ridges 2 × 3.2 |
| Side plate (×2) | 83.5 × 80 profile, 6 thick | Stepped: front 45 high, back 80 high. Honeycomb 10 mm cells. 4 blind slots 3.2 deep, 0.2 clearance |
| Bars (×4) | 119.5 wide, 8 thick | Front 34 deep, back 49 deep. 3 mm tabs into the side-plate slots, 1.5–3 mm inset from the edges so the slots stay closed |

Bar heights above the floor of the base:

| Bar | Height |
|---|---|
| Front middle | 11–19 mm |
| Front top | 37–45 mm |
| Back middle | 21–29 mm |
| Back top | 72–80 mm |

The front and back middle bars do not overlap in height. That is what makes the zigzag
overlap safe.

Rejected: separate front and back legs (more parts, more glue joints). One stepped side
plate per side replaces them.

### Real model: `cad/h_rack/` (build123d, 2026-12-08)

`make h-rack` exports every part in print orientation. `make h-rack-viewer` builds the
3D preview (`build/h-rack-viewer.html`). Tests are in `tests/test_h_rack.py`. The shared
bare tile is `cad/gridfinity.base(nx, ny)`: the feet plus a floor slab, with the floor top
at z = 7.

What the model does, and why:

- **The cells come first.** Bars, slots, side-plate step and honeycomb all follow from
  them. Each bar is made of:
  - the full-walled outer hexes of its own cells;
  - a straight band from the outer edge up to the centre of its last row;
  - end blocks next to the side plates;
  - minus *all* holes.

  So every cell is a whole hexagon in its own bar. Tests check this, and also that a bar
  never covers a cell of the other bar.
- **No band or block edge runs through a hex vertex or along a hex edge.** If one does,
  the 0.5 mm chamfer fails. That is why:
  - the band ends at the row centre;
  - the end blocks stop 1.5 mm short of the zigzag valley (`CAP_CLEAR`);
  - the tabs are flush with the end block.
- **End blocks fill the corners at the side plates.** Without them a 10–15 mm deep open
  gap was left between the front and back bar. Now a strip of about 5 mm stays open
  there. That strip is the height gap between the bars, by design.
- **Chamfer only convex edges.** On an inside corner build123d adds material. At a zigzag
  valley that grew 0.35 mm into the other bar's cell, and in a slot it grew into the tab.
- **Side honeycomb.** A fixed raster of 10 mm cells, cut off at a 3 mm frame and 2.5 mm
  around each slot. Cut-off pieces are kept only if they are convex (a trapezium is fine,
  an L is not), at least 12 mm², and have no edge shorter than 1.2 mm. Shorter edges made
  the chamfer fail.
- **S has 32 places, not 39.** The 39 counted cells whose hole touched the side plate
  (0.75 mm). With a 2 mm wall to the side plate there are 32. That is still plenty.
- **L keeps 8 places, with a thinner wall at one spot.** The outer cells' side vertex is
  0.8 mm from the side plate (`x_wall`). With a 2 mm wall only 5 places fit. The tab runs
  past that vertex, so the bar end is not weak there.

## Plier bin (2026-12-10)

Same style as the H-rack, with the plates turned around. Two honeycomb side walls stand on
a Gridfinity **2×2** base. Between them are 5 vertical honeycomb partitions. They make 4
compartments of 17 mm deep, front to back, one plier in each, jaws up.

- **Floors step up 15 mm per compartment** (Roald: 10 was too little), so every plier
  sticks out above the one in front of it. The floors are loose solid 3 mm shelves in
  slots: honeycomb cells could catch the handle tips.
- **Thinner than the racks:** walls 4 mm, partitions and shelves 3 mm, cells 8 mm with
  1.6 mm struts. Roald: the racks' grids could easily have been 2/3 as thick.
- **The handles are not clamped** (Roald). The inner width of 75.5 mm takes the 65–75 mm
  free span without force. The widest plier just touches.
- **17 mm per compartment is enough** (Roald, "krap aan"). 3 mm partitions make it the
  maximum.
- **The ridges lock front-to-back** (see "How to build it").
- **Thin skins found and removed:** a 0.05 mm skin at the wall ends (Roald spotted it in
  the preview) and 0.2 mm slivers at the wall steps. A test now fails on any edge shorter
  than 1 mm in the unchamfered model.
- **Same 0.5 mm chamfer as the racks**, on convex edges only (Roald: "zoals bij de
  rekken").
- **Not optimised for fewer beds:** 6 beds, but the total print time hardly depends on the
  count (Roald: "don't overdo it").

Model `cad/plier_bin/`, tests `tests/test_plier_bin.py`, test plan
[`plier-bin-testprints.md`](plier-bin-testprints.md).

## Already considered for these tools (don't re-propose without a new reason)

| Idea | Why not |
|---|---|
| One hole size + TPU star inserts | One star can't span 4–22 mm; Roald liked it least |
| V slots where the tool hangs by its collar | Pens without a collar fall through |
| Insert with cells | Too coarse for 4 mm; thin tools hang crooked |
| Separate comb for flat tweezers | Self-closing tweezers are thicker; tools split over two systems |
| **Leaning V-notch rack** (tools in a cone cup, leaning 25° into a V rail, two rows tribune-style) | Built as the real model 2026-12-07, then rejected by Roald 2026-12-08: "the wrong path" (*reason: ask Roald and fill in*). Replaced by the H-rack (above). |
| Pliers on a ridge (Λ) between the handles | The spring pushes the handles apart, so a ridge holds nothing |
