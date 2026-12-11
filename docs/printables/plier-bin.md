---
# Printables listing for the plier bin. `make plier-bin-printables` copies this file and
# the part STLs to build/printables/plier-bin/. Text below the front matter is the
# description, in English (Printables audience).
name: Gridfinity plier bin for spring-loaded pliers (2×2, stepped)
license: Creative Commons — Attribution — Noncommercial — Share Alike (CC BY-NC-SA 4.0)
category: Household > Organization
tags: [gridfinity, pliers, tool holder, honeycomb, workshop, organizer, PETG]
---

A Gridfinity 2×2 bin that holds four small spring-loaded pliers upright, jaws up. Each
compartment's floor sits 15 mm higher than the one in front of it, so every plier sticks
out above the one before and you can see and grab them all at once.

The bin is built from flat honeycomb plates that are printed flat and glued together.
Flat plates print fast, need no supports and come out stiff, and the honeycomb keeps the
weight down while still letting you see the tools.

## What fits

- 4 compartments, front to back, 17 mm deep each: handles up to about 15 mm thick.
- Inner width 75.5 mm: the handles' free span (spring open) can be 65–75 mm without being
  clamped.
- Designed for pliers of 120, 130, 140 and 150 mm long (front to back). Shorter in
  front works best.
- Overall 83.5 × 83.5 × 92 mm.

## Parts

| File | Count | Notes |
|---|---|---|
| `base.stl` | 1 | Gridfinity 2×2 base with magnet holes (Ø6.5 × 2.4, glue 6 × 2 mm magnets in) and two alignment ridges |
| `side-wall-left.stl`, `side-wall-right.stl` | 1 each | 4 mm honeycomb walls with stepped tops and blind slots |
| `partition-0.stl` … `partition-4.stl` | 1 each | 3 mm honeycomb partitions, front (0) to back (4) |
| `shelf.stl` | 3 | solid 3 mm floor for compartments 2–4 (all three are the same) |

All files are already in print orientation: put them on the bed as they are.

## Printing

- PLA or PETG, 0.4 mm nozzle, no supports. I printed 0.15 mm layers; 0.2 mm works just
  as well.
- Some infill is needed, but not much: 15 % is plenty. A few pliers don't put much load
  on it.
- Several parts can share a bed, and a brim is normally not needed.
- Only if your filament warps on large flat parts (my metallic PETG did): print the side
  walls, the big partitions and the base one per bed, centred, with an 8 mm brim, the part
  cooling fan at 30 % max and gyroid infill.
- The fit uses 0.2 mm clearance in every slot. Print a corner first if your printer is
  far off.

## Assembly

1. Dry-fit everything first: the partition and shelf tabs drop into the blind slots of
   the side walls by hand.
2. Glue all partitions and shelves into one side wall (I used epoxy). Check they stand
   square.
3. Glue on the second side wall.
4. Put the frame on the base: the ridges on the base drop into pockets under the side
   walls and lock them front to back. Glue it.

## Design

Modelled in build123d (Python), part of a set of honeycomb Gridfinity tool racks.

Want another size, or room for different pliers? The model is parametric (build123d,
Python). Source, tests and instructions: https://github.com/RoaldO/honeycomb-tool-racks
