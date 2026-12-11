# H-rack — test prints

Model: `cad/h_rack/` (parameters in `params.py`). Design and decisions:
[`tool-rack-requirements.md`](tool-rack-requirements.md) → H-rack.

The racks are glued from flat-printed plates: each bar ends in a 3 mm **tab** that drops
into a blind **slot** in the side plate. Only that fit needs a test print. Everything
else is either standard (the Gridfinity foot from `cad/gridfinity.py`, already printed
for the scope case and phone stand) or not a fit at all. Examples: the zigzag between
the front and back bars (they never touch) and the cells (tools stand loose in them).

**Print the slices exactly like the real parts.**

- Filament: **Tinmorry PETG-Metallic Space Grey**, spool #13.
- Printer: **Prusa MINI+**.
- Orientation: the same side on the bed as the real part. The STLs are already in that
  orientation.
- Profile: with slicer-profiles, purpose `snel` against the target profile of the real
  rack:

  ```sh
  slicer-profiles slice <stl> --printer prusa-mini \
      --filament tinmorry-petg-metallic --purpose snel --target mooi
  ```

  `snel` only changes infill and skirt. Layer height, extrusion widths, perimeters and
  elephant-foot compensation stay those of the target profile.
- Target profile: `mooi` is an **assumption**. If you print the rack with another purpose,
  slice the slices against that one.

`make h-rack-slices` → `build/h-rack-slice-slot-v<N>.stl`, `build/h-rack-slice-tab-v<N>.stl`

Sliced v1 (both pieces on one plate, `snel` ← `mooi`, 2026-12-08): **23 min, 1.59 m,
4.9 g**. The output is in
`build/sliced/h-rack-slice-slot-v1-snel-mooi-tinmorry-petg-metallic/`: the `.bgcode` to
print and the `.3mf` to review.

## Round 1 — slot and tab (`SLOT_CL`)

Both pieces come from the real **M** parts (the tab is the same in S, M and L):

| Slice | What it is | Size | Bed face |
|---|---|---|---|
| `h-rack-slice-slot-v1` | Right side plate, cut 6 mm around the slot of the front middle bar | 20 × 37 × 6 | Outer face of the plate |
| `h-rack-slice-tab-v1` | Last 20 mm of the front middle bar, with its tab | 23 × 36 × 8 | Top of the bar (printed upside down) |

The version is engraved, mirrored, in the bed face of each piece. It reads correctly
when you turn the piece over.

Check, **dry, without glue**:

1. **Push in.** The tab goes into the slot by hand, without force and without sanding.
   It goes in up to the inner face of the plate: the bar's end face lies against the
   plate.
2. **Play.** Held in the slot, the bar can hardly wobble: at most ~0.2 mm, just felt.
   That gap is the room for the glue.
3. **Square.** Put the slot piece flat on the table: the bar stands square to it. Check
   with a set square or the corner of a phone.
4. **Length.** The tab is not too long for the slot: it doesn't stop at the slot's ends
   before it is fully in.
5. **Elephant foot.** The tab's bed face (the top of the bar) can have a widened first
   layer. If only that edge catches, it is elephant foot, not the clearance: first check
   the elephant-foot compensation of the profile.

| Complaint | Parameter (`params.py`) |
|---|---|
| Too tight, needs force | `SLOT_CL` up by 0.1 (0.2 → 0.3) |
| Wobbles clearly (> 0.3 mm), glue would have to fill | `SLOT_CL` down by 0.05 |
| Only the first layer of the tab catches | elephant-foot compensation in the profile, not `SLOT_CL` |
| Tab doesn't reach the bottom, end face stays off the plate | end clearance: also `SLOT_CL` (x); check the tab length `TAB` |
| Bar leans in the slot | `SLOT_CL` down, or `TAB` up (deeper slot, more guidance; plate is 6 mm, keep ≥ 2 mm behind the slot) |

After a change: `make h-rack-slices`, bump `SLICE_VERSION` for the slice(s) that changed,
print only those, and add a row below.

## Then: print the racks

After round 1 passes, run `make h-rack` (every part in print orientation). Per rack:

- 1 base;
- 2 side plates, printed on their outer face;
- 4 bars, printed upside down.

Print each part as a separate object, so you can cancel one on the printer.

**A whole rack does not fit on one bed.** slicer-profiles keeps 10 mm clear along every
edge of the MINI bed, which leaves 160 × 160 mm. Two side plates side by side need
165 mm, and a side plate next to the base doesn't fit either. So every side plate needs
a bed of its own: S and L take 3 beds, M takes 4.

L, purpose `mooi`, uploaded to the MINI on 2026-12-08:

| Bed | Parts | Time, filament | File on the printer |
|---|---|---|---|
| 1 | base + back middle bar | 2 h 12, 36.5 g | `hrack-L-1-voet.bgcode` |
| 2 | right side plate + both front bars | 2 h 25, 31.7 g | `hrack-L-2-zijplaat-balken.bgcode` |
| 3 | left side plate + back top bar | 2 h 06, 27.0 g | `hrack-L-3-zijplaat-balk.bgcode` |

Total 6 h 43, 95 g.

**Bed 2 (2026-12-08): the front top bar was cancelled.** Its first-layer edges came loose
and frayed, most at the high-x end, 10 mm from the right bed edge (bed clean). The
identical front middle bar at the left edge printed fine.

The bar is reprinted on its own as `hrack-L-4-voorste-bovenbalk.bgcode` (31 min, 7.4 g).
A single part is spread to at least 20 mm from every edge; this one lands at 66, 116. The
layout question is open in slicer-profiles `TODO.md`.

On bed 3 the same kind of bar sat 10 mm from the **left** edge and printed fine. So the
cause is most likely the front right of the bed (Live Z / mesh), not the edge margin.

M, purpose `mooi`, uploaded to the MINI on 2026-12-10. Every part stays at least 27 mm
from the bed edges, well clear of the front right:

| Bed | Parts | Time, filament | File on the printer |
|---|---|---|---|
| 1 | base | 2 h 10, 39.4 g | `hrack-M-1-voet.bgcode` |
| 2 | right side plate + front middle bar | 2 h 21, 29.9 g | `hrack-M-2-zijplaat-r-balk.bgcode` |
| 3 | left side plate + front top bar | 2 h 20, 29.9 g | `hrack-M-3-zijplaat-l-balk.bgcode` |
| 4 | both back bars | 2 h 35, 34.5 g | `hrack-M-4-achterbalken.bgcode` |

Total 9 h 26, 134 g.

S, purpose `mooi`, uploaded to the MINI on 2026-12-10. Every 3-bed layout without turning
put two bars side by side, one of them 10 mm from the right edge at the front: the same
spot as the cancelled bar of L bed 2. So three bars are turned 90° on the bed
(`*-rot.stl`, made by hand from the print-oriented part). Everything then stays ≥ 22.7 mm
from every edge.

| Bed | Parts | Time, filament | File on the printer |
|---|---|---|---|
| 1 | base + front middle bar + front top bar (turned) | 3 h 17, 47.8 g | `hrack-S-1-voet-balken.bgcode` |
| 2 | right side plate + back middle bar (turned) | 2 h 32, 30.1 g | `hrack-S-2-zijplaat-r-balk.bgcode` |
| 3 | left side plate + back top bar (turned) | 2 h 32, 30.1 g | `hrack-S-3-zijplaat-l-balk.bgcode` |

**2026-12-10/11: S reprinted one part per bed.** Bed 2's side plate warped at the bed
edge and was cancelled. After that every part was sliced alone and centred. The large flat
parts (side plates, base) also got brim 8 (5 on the right plate), fan 30 % and gyroid. See
the warp note in slicer-profiles `filaments/tinmorry-petg-metallic.md`. Print order: all
four bars come before the left side plate, because the second plate only goes on once
every bar is glued into the first.

| # | File on the printer | Part | Time |
|---|---|---|---|
| 1 | `hrack-S-2a-zijplaat-r-midden` | right side plate (brim 5) | came out flat |
| 2 | `hrack-S-2b-achtermiddenbalk` | back middle bar | 1 h 07 |
| 3 | `hrack-S-2c-voorstemiddenbalk` | front middle bar | 53 min |
| 4 | `hrack-S-3b-achterbovenbalk` | back top bar | 1 h 07 |
| 5 | `hrack-S-2d-voorstebovenbalk` | front top bar | 53 min |
| 6 | `hrack-S-3a-zijplaat-l-midden` | left side plate (brim 8, gyroid) | 1 h 31 |
| 7 | `hrack-S-1-voet` | base (brim 8, gyroid) | 1 h 43 |

The table above was the original 3-bed plan. M was printed and glued on 2026-12-10, with slight corner warping on
the base and side plates (see slicer-profiles `TODO.md`).

**2026-12-09: L rack done and glued (Roald: "best blij mee").** It holds desoldering
pumps, markers and pens, and stands steady. A rubber band holds it while the glue sets.
Next: M and S. Glue the bars
into one side plate, then put on the second plate, then set the frame on the base: the
ridges guide the plates.

## Versions

| Version | Date | Changed parameters | Result |
|---|---|---|---|
| slot v1, tab v1 | 2026-12-08 | first version: `SLOT_CL` 0.2, `TAB` 3 | **Pass** (Roald). The tab fits with a little room, good for the glue, not too much. Almost square, a marginal lean, probably elephant foot; the glue takes it up. No change. |
