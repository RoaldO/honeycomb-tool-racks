---
# Printables listing for the H-racks S, M and L in one model. `make h-rack-printables`
# copies this file and the part STLs to build/printables/h-rack/<S|M|L>/.
name: Gridfinity honeycomb tool racks for tweezers, screwdrivers and pens (S/M/L)
license: Creative Commons — Attribution — Noncommercial — Share Alike (CC BY-NC-SA 4.0)
category: Hobby & Makers > Organizers
tags: [gridfinity, tweezers, screwdriver, tool holder, honeycomb, workshop, organizer]
---

Three Gridfinity racks that hold small tools upright: tweezers, scribers, small
screwdrivers, markers, pens and the like. The tools stand through two honeycomb grids. A
low grid in front and a higher grid at the back form two "H" shapes, so you can see and
reach the tools at the back over the ones in front. Each rack has its own cell size, so a
thin tool doesn't lean over in a hole that is too big.

| Rack | Gridfinity | Cell (across flats) | For tools | Places |
|---|---|---|---|---|
| S | 2×2 | 10 mm | up to ~8 mm | 32 |
| M | 3×2 | 15 mm | 9–13 mm | 28 |
| L | 2×2 | 23 mm, turned 90° | 14–22 mm | 8 |

The front grid is 45 mm above the bin floor, the back grid 80 mm. Each grid is split along
a zigzag of cell walls, so every cell is a whole hexagon.

## Parts

The files are in one folder per rack (S, M and L), each with its own base. Per rack:

| File | Count | Notes |
|---|---|---|
| `base-2x2.stl` or `base-3x2.stl` | 1 | Gridfinity base with magnet holes (Ø6.5 × 2.4, glue 6 × 2 mm magnets in) and alignment ridges. S and L use `base-2x2.stl`, M uses `base-3x2.stl`. |
| `side-plate-left.stl`, `side-plate-right.stl` | 1 each | Stepped honeycomb side plates with blind slots. They are mirror images, so print one of each. |
| `front-bar.stl` | 2 | The front grid: the middle and top bars are the same part. |
| `back-bar.stl` | 2 | The back grid, same for middle and top. |

The side plates differ a little between S, M and L (the slots follow the bars), so use
the ones of the same rack. All files are already in print orientation: put them on the
bed as they are.

## Printing

- PLA or PETG, 0.4 mm nozzle, no supports. I printed 0.15 mm layers; 0.2 mm works just
  as well.
- Some infill is needed, but not much: 15 % is plenty.
- Several parts can share a bed, and a brim is normally not needed.
- Only if your filament warps on large flat parts (my metallic PETG did): print the side
  plates and the base one per bed, centred, with an 8 mm brim, the part cooling fan at
  30 % max and gyroid infill.
- The fit uses 0.2 mm clearance in every slot.

## Assembly

1. Dry-fit first: the tabs at the bar ends drop into the blind slots of the side plates by
   hand.
2. Glue all four bars into one side plate (I used epoxy). Check they stand square.
3. Glue on the second side plate.
4. Put the frame on the base: the ridges on the base guide the side plates. Glue it. A
   rubber band holds it while the glue sets.

## Design

Modelled in build123d (Python). There is also a matching plier bin in the same style.

Want another size or cell size? The models are parametric (build123d, Python). Source,
tests and instructions: https://github.com/RoaldO/honeycomb-tool-racks
