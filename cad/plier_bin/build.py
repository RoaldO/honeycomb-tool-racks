"""CLI: export the plier bin parts per bed, its test slices, or the 3D preview.

    uv run python -m cad.plier_bin.build            -> build/plier-bin-bed<N>-<parts>.stl
    uv run python -m cad.plier_bin.build --slices   -> build/plier-bin-slice-<name>-v<N>.stl
    uv run python -m cad.plier_bin.build --viewer   -> build/plier-bin-viewer.html
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

from build123d import Part, Rot, export_step, export_stl

from cad.plier_bin import model as m
from cad.plier_bin import params as p

OUT = Path("build")
TEMPLATE = Path("docs/viewer/part-viewer.html")


def _export(part, stem, step=True):
    OUT.mkdir(exist_ok=True)
    if step:
        export_step(part, str(OUT / f"{stem}.step"))
    export_stl(part, str(OUT / f"{stem}.stl"))
    bb = part.bounding_box()
    print(f"wrote build/{stem}.stl  ({bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm)")


def parts():
    """One STL per part, in print orientation (turned on the bed where BEDS says "(r)").
    Slice each bed's files together: slicer-profiles lays them out."""
    a = m.assembly()
    for n, bed in enumerate(p.BEDS, 1):
        for entry in bed:
            key = entry.removesuffix("(r)")
            flat = m.print_orientation(key, a[key])
            if entry.endswith("(r)"):
                flat = Rot(0, 0, 90) * flat
            _export(flat, f"plier-bin-bed{n}-{key.replace('_', '-')}")


def slices():
    v = p.SLICE_VERSION
    _export(m.slice_wall(), f"plier-bin-slice-wall-v{v['wall']}")
    _export(m.slice_floor(), f"plier-bin-slice-floor-v{v['floor']}")
    _export(m.slice_partition(), f"plier-bin-slice-partition-v{v['partition']}")


def _b64(shape):
    OUT.mkdir(exist_ok=True)
    tmp = OUT / "_viewer.stl"
    export_stl(shape, str(tmp))
    data = base64.b64encode(tmp.read_bytes()).decode()
    tmp.unlink()
    return data


def viewer():
    a = m.assembly()
    groups = {"base": a["base"], "sides": a["side_l"] + a["side_r"],
              "parts": sum((a[f"part_{j}"] for j in range(p.N + 1)), Part()),
              "shelves": sum((a[f"shelf_{i}"] for i in range(1, p.N)), Part()),
              "pliers": m.pliers()}
    layers = [dict(key="base", label="Voet", color="--c-base", on=True),
              dict(key="sides", label="Zijwanden", color="--c-side", on=True),
              dict(key="parts", label="Schotten", color="--c-front", on=True),
              dict(key="shelves", label="Vloertreden", color="--c-back", on=True),
              dict(key="pliers", label="Tangen (indicatie)", color="--c-tool", on=True, opacity=0.35)]
    for layer in layers:
        layer["b64"] = _b64(groups[layer["key"]])
    specs = [["Footprint", f"Gridfinity {p.NX}×{p.NY}"], ["Vakken", f"{p.N} × {p.CELL_D:g} mm diep"],
             ["Trede", f"{p.STEP:g} mm per vak"], ["Zijwanden", f"{p.WALL_T:g} mm (rek: 6)"],
             ["Schotten", f"{p.PART_T:g} mm, honingraat {p.CELL:g} mm"],
             ["Tangen", " / ".join(f"{l:g}" for l in p.PLIER_L) + " mm (voor → achter)"],
             ["Binnenbreedte", f"{2 * m.XIN:.1f} mm (handvatten 65–75)"]]
    data = {"title": "Tangenbak", "sub": "Gridfinity 2×2 · platte delen, gelijmd · build123d",
            "layers": layers, "specs": specs}
    html = TEMPLATE.read_text().replace('"__DATA__"', json.dumps(data))
    out = OUT / "plier-bin-viewer.html"
    out.write_text(html)
    print(f"wrote {out}  ({len(html.encode()) / 1e6:.1f} MB)")


LISTING = Path("docs/printables/plier-bin.md")
FRIENDLY = {"side_l": "side-wall-left", "side_r": "side-wall-right", "shelf_1": "shelf"}
SHOTS = {"1-iso": "", "2-front": "&theta=-90&phi=75", "3-back-side": "&theta=30&phi=65"}


def printables():
    """Upload package: one STL per part in print orientation, with plain names, plus the
    listing text -> build/printables/plier-bin/ (docs/printables/plier-bin.md)."""
    out = OUT / "printables" / "plier-bin"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.stl"):
        f.unlink()
    a = m.assembly()
    # the shelves are one and the same plate: ship it once, print it N-1 times
    a = {k: v for k, v in a.items() if not k.startswith("shelf_") or k == "shelf_1"}
    for key, part in a.items():
        name = FRIENDLY.get(key, key.replace("_", "-").replace("part-", "partition-"))
        export_stl(m.print_orientation(key, part), str(out / f"{name}.stl"))
    (out / "listing.md").write_text(LISTING.read_text())
    print(f"wrote {out}/: {len(a)} STLs + listing.md")
    # pictures: the 3D preview in render mode, through headless Chrome (WebGL in software)
    viewer()
    page = (OUT / "plier-bin-viewer.html").resolve().as_uri() + "?shot&hide=pliers,grid&zoom=1.2"
    for name, view in SHOTS.items():
        png = (out / f"{name}.png").resolve()
        subprocess.run(["google-chrome", "--headless=new", "--use-angle=swiftshader",
                        "--enable-unsafe-swiftshader", "--hide-scrollbars", "--window-size=1600,1200",
                        "--virtual-time-budget=4000", f"--screenshot={png}", page + view],
                       check=True, capture_output=True)
        print(f"wrote {png.relative_to(Path.cwd())}")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    {(): parts, ("--slices",): slices, ("--viewer",): viewer, ("--printables",): printables}.get(
        tuple(argv), lambda: (_ for _ in ()).throw(SystemExit(f"unknown args: {argv}")))()


if __name__ == "__main__":
    main()
