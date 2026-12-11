# Plier bin — test prints

Model: `cad/plier_bin/` (parameters in `params.py`). Design and decisions:
[`tool-rack-requirements.md`](tool-rack-requirements.md) → plier bin.

The plier bin is glued from flat-printed plates like the H-rack, but thinner. Two fits are
new and get tested before the full print:

- **Partition tab in the wall slot.** The tab is 2 mm deep in a 4 mm wall. On the racks it
  was 3 mm in 6 mm. The clearance is the same, `SLOT_CL` 0.2, which passed on the racks.
- **The ridge under the wall, in a pocket closed at both ends.** It has to lock the wall
  front-to-back. On the racks a wall could slide while the glue cured.

**Print the slices like the real parts:**
- filament: PETG Space Grey (#13), on the MINI;
- profile: `snel` against the target `mooi`;
- orientation: the same side on the bed as the real part. The STLs are already in that
  orientation.

`make plier-bin-slices` → `build/plier-bin-slice-<wall|floor|partition>-v<N>.stl`.
All three on one bed: 18 min, 3.0 g. The version is engraved mirrored in each bed face.

## Round 1 — slot, tab and ridge

| Slice | What it is | Size | Bed face |
|---|---|---|---|
| `wall-v1` | Front bottom corner of the right side wall: the open slot of the front partition, the slot of partition 1, the closed front end of the ridge pocket | 18 × 26 × 4 | outer face |
| `floor-v1` | Floor slab with the front end of the right ridge, cut off above the feet | 16 × 26 × 5.5 | underside |
| `partition-v1` | Bottom right corner of partition 1: its tab and the notch over the ridge | 16 × 18 × 3 | front face |

Check, **dry, without glue**:

1. **Wall on the floor.** Put the wall slice on the floor slice: the ridge drops into the
   pocket and the wall stands flat. It is fully down, with no gap at the bottom.
2. **Locked front-to-back.** Push the wall forward and back. It can't slide: at most a
   little glue play (~0.2 mm).
3. **Partition in the slot.** The tab of the partition slice goes into the slot of
   partition 1 by hand, without force, and all the way to the bottom. The notch sits over
   the ridge, so the partition stands on the floor too.
4. **Square.** The partition stands square to the wall.

| Complaint | Parameter (`params.py`) |
|---|---|
| Wall doesn't drop over the ridge / stands high | `SLOT_CL` up (also the pocket clearance) |
| Wall slides front/back a lot | `SLOT_CL` down, or check `RIDGE_INSET` against the pocket ends |
| Tab too tight / too loose | `SLOT_CL` up by 0.1 / down by 0.05 |
| Partition stands on the ridge | the notch: `RIDGE_W`, `RIDGE_H` + `SLOT_CL` |
| Only the first layer catches | elephant foot in the profile, not `SLOT_CL` |

After a change: `make plier-bin-slices`, bump `SLICE_VERSION` for the slices that
changed, print only those, and add a row below.

## Then: the whole bin

`make plier-bin` → one STL per part, named per bed, in print orientation
(`plier-bin-bed<N>-<part>.stl`). Slice the files of one bed together. Every part stays
≥ 25 mm from the bed edges.

| Bed | Parts |
|---|---|
| 1 | base + shelf 1 + shelf 2 (turned) |
| 2 | right side wall + shelf 3 |
| 3 | left side wall |
| 4 | partitions 1 and 2 |
| 5 | partition 3 + partition 0 (turned) |
| 6 | partition 4 (back) |

**2026-12-11: printed one part per bed instead.** The side plates of S warped when they
shared a bed, so each large flat part goes on its own, centred, with brim 8, fan 30 % and
gyroid (see slicer-profiles `filaments/tinmorry-petg-metallic.md`). The side walls go first:
they are the base the partitions and shelves are glued into.

| # | File on the printer | Part | Time, filament |
|---|---|---|---|
| 0 | `tangbak-0-testplakjes-v1` | test slices | 18 min, 3.0 g, passed |
| 1 | `tangbak-2-zijwand-r` | right side wall | 1 h 19, 14.0 g |
| 2 | `tangbak-3-zijwand-l` | left side wall | 1 h 19, 14.0 g |
| 3 | `tangbak-4-kleine-delen` | shelves 1–3 + partition 0, centred together | 1 h 16, 17.6 g |
| 4 | `tangbak-5-tussenwand-1` | partition 1 | 52 min, 8.1 g |
| 5 | `tangbak-6-tussenwand-2` | partition 2 | 1 h 06, 10.3 g |
| 6 | `tangbak-7-tussenwand-3` | partition 3 | 1 h 18, 11.9 g |
| 7 | `tangbak-8-tussenwand-4` | partition 4 (back) | 1 h 15, 11.2 g |
| 8 | `tangbak-9-voet` | base | 1 h 43, 27.4 g |

The narrow shelves (17 mm) and partition 0 (40 mm) share one bed: they are too small to
warp much, and it saves three bed changes. The other partitions and the base go alone.

Gluing order:
1. Partitions and shelves into one side wall.
2. Put on the second wall.
3. Put the whole frame on the base: the ridges drop into the wall pockets.

## Versions

| Version | Date | Changed parameters | Result |
|---|---|---|---|
| wall v1, floor v1, partition v1 | 2026-12-10 | first version: `SLOT_CL` 0.2, `TAB` 2, ridge 2 × 3.2 in a pocket | **Pass** (Roald, 2026-12-11): dimensions good. No change. |
