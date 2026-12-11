# honeycomb-tool-racks

Parametric Gridfinity tool racks, modelled in [build123d](https://github.com/gumyr/build123d)
(Python). Every part is a flat plate that prints without supports. The plates are glued
together through tabs in blind slots.

> **Tracking:** [GitHub Issues](https://github.com/RoaldO/honeycomb-tool-racks/issues)

| Design | What | Printables |
|---|---|---|
| `cad/h_rack/` | **H-racks S/M/L**: tweezers, scribers, screwdrivers and pens stand upright through two honeycomb grids (a low "H" in front, a high one at the back). | [model 1952515](https://www.printables.com/model/1952515) |
| `cad/plier_bin/` | **Plier bin 2×2**: four spring-loaded pliers stand jaws up on floors that step up 15 mm per compartment. | [model 1952451](https://www.printables.com/model/1952451) |

`cad/gridfinity.py` holds the shared Gridfinity foot and base tile (42 mm grid, magnet holes
Ø6.5 × 2.4).

## Setup

Needs [uv](https://docs.astral.sh/uv/). It installs build123d into a local `.venv`.

```sh
make test              # checks: no collisions, tabs reach the slots, prints flat, ...
make h-rack            # build/h-rack-<S|M|L>-<part>.stl/.step, in print orientation
make h-rack-viewer     # build/h-rack-viewer.html: 3D preview, open it in a browser
make plier-bin         # build/plier-bin-bed<N>-<part>.stl
make plier-bin-viewer
```

`make h-rack-slices` / `make plier-bin-slices` make thin test slices of the fits (slot and
tab) with an engraved version number. Print those first when you change a clearance. The
`*-printables` targets build the upload packages, with renders from headless Google
Chrome.

## Your own size

All dimensions live in `params.py` of each design. The rest is derived from them.

- **H-rack:** `VARIANTS` in `cad/h_rack/params.py`. Each variant sets the number of tiles
  wide (`nx`), the cell size across flats (`hex`), whether the cells are turned (`rot`),
  how many cell rows belong to the front grid, and the wall to the side plate. Add a
  variant, for example `"XL": dict(nx=3, hex=25.0, ...)`, and run `make h-rack`. Grid heights
  are `FRONT_TOP` / `BACK_TOP`, and the slot clearance is `SLOT_CL` (0.2 mm).
- **Plier bin:** `cad/plier_bin/params.py`. It sets the plier lengths and handle size, the
  number of compartments, their depth (`CELL_D`), the step per compartment (`STEP`) and
  the plate thickness.

Run `make test` after a change. The tests catch most mistakes, such as parts that collide,
tabs that miss their slot, or edges too thin to print.

## Docs

- [`docs/tool-rack-requirements.md`](docs/tool-rack-requirements.md): requirements and
  design decisions, including what was tried and rejected. It also covers an earlier
  leaning V-rack, whose code is not in this repo.
- [`docs/h-rack-testprints.md`](docs/h-rack-testprints.md),
  [`docs/plier-bin-testprints.md`](docs/plier-bin-testprints.md): the test-slice plans and
  print history.
- [`docs/printables/`](docs/printables/): the Printables descriptions.

## License

[CC BY-NC-SA 4.0](LICENSE): share and adapt, with attribution, non-commercially, under the
same license.
