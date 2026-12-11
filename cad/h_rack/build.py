"""CLI: export the H-rack parts (print orientation) or the 3D preview.

    uv run python -m cad.h_rack.build             -> build/h-rack-<S|M|L>-<part>.step + .stl
    uv run python -m cad.h_rack.build --viewer    -> build/h-rack-viewer.html (open in a browser)
    uv run python -m cad.h_rack.build --slices    -> build/h-rack-slice-<slot|tab>-v<N>.step + .stl
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

from build123d import Part, Pos, export_step, export_stl

from cad.h_rack import model as m
from cad.h_rack import params as p

OUT = Path("build")
TEMPLATE = Path("docs/viewer/h-rack-viewer.html")


def _export(part, stem):
    OUT.mkdir(exist_ok=True)
    export_step(part, str(OUT / f"{stem}.step"))
    export_stl(part, str(OUT / f"{stem}.stl"))
    bb = part.bounding_box()
    print(f"wrote build/{stem}.stl  ({bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm,"
          f" {part.volume / 1000:.1f} cm3)")


def parts():
    for name in p.VARIANTS:
        for key, part in m.assembly(name).items():
            _export(m.print_orientation(key, part), f"h-rack-{name}-{key.replace('_', '-')}")


def slices():
    v = p.SLICE_VERSION
    _export(m.slice_slot(), f"h-rack-slice-slot-v{v['slot']}")
    _export(m.slice_tab(), f"h-rack-slice-tab-v{v['tab']}")


def _b64(shape):
    OUT.mkdir(exist_ok=True)
    tmp = OUT / "_viewer.stl"
    export_stl(shape, str(tmp))
    data = base64.b64encode(tmp.read_bytes()).decode()
    tmp.unlink()
    return data


def viewer():
    """S, M, L side by side, assembled; plus all M parts as they lie on the bed (layer)."""
    groups = {"base": Part(), "sides": Part(), "front": Part(), "back": Part(), "bed": Part()}
    x = 0.0
    specs = []
    for name in ("S", "M", "L"):
        L = m.layout(name)
        a = m.assembly(name)
        at = Pos(x + L.W / 2, 0, 0)
        groups["base"] += at * a["base"]
        groups["sides"] += at * (a["side_l"] + a["side_r"])
        groups["front"] += at * (a["front_mid"] + a["front_top"])
        groups["back"] += at * (a["back_mid"] + a["back_top"])
        specs.append([f"{name} · {L.nx}×2", f"{len(L.cells)} cellen van {L.hex:g} mm"
                      + (" (gedraaid)" if L.rot else "")])
        if name == "M":
            m_parts, m_x = a, x
        x += L.W + 25
    # M on the bed, behind the racks: base, 2 side plates, 4 bars
    y, bx = 130.0, m_x
    for key in ("base", "side_r", "side_l", "front_mid", "front_top", "back_mid", "back_top"):
        flat = m.print_orientation(key, m_parts[key])
        bb = flat.bounding_box()
        groups["bed"] += Pos(bx + bb.size.X / 2, y, 0) * flat
        bx += bb.size.X + 8
    layers = [
        dict(key="base", label="Voet", color="--c-base", on=True),
        dict(key="sides", label="Zijplaten", color="--c-side", on=True),
        dict(key="front", label="Balken voor", color="--c-front", on=True),
        dict(key="back", label="Balken achter", color="--c-back", on=True),
        dict(key="bed", label="M plat op het bed", color="--c-bed", on=False),
    ]
    for layer in layers:
        layer["b64"] = _b64(groups[layer["key"]])
    specs += [["Materiaal", "PETG Space Grey"], ["Vloer", f"z = {m.Z0:g} mm"],
              ["Voorste H", f"{p.FRONT_H:g} mm boven de vloer"],
              ["Achterste H", f"{p.BACK_H:g} mm boven de vloer"],
              ["Balken", f"{p.BAR_T:g} mm, in sleuven (speling {p.SLOT_CL:g})"]]
    data = {"layers": layers, "specs": specs}
    html = TEMPLATE.read_text().replace('"__DATA__"', json.dumps(data))
    out = OUT / "h-rack-viewer.html"
    out.write_text(html)
    print(f"wrote {out}  ({len(html.encode()) / 1e6:.1f} MB)")


LISTING = Path("docs/printables/h-rack.md")
# middle and top bar are the same part, so ship each once; left/right plates are mirror images
SHIP = {"side_l": "side-plate-left", "side_r": "side-plate-right",
        "front_mid": "front-bar", "back_mid": "back-bar"}
SHOTS = {"1-iso": "", "2-front": "&theta=-90&phi=70", "3-back-side": "&theta=30&phi=60"}


def printables():
    """Upload package: a folder per rack with STLs named <rack>-<part>, plus the listing text and
    pictures -> build/printables/h-rack/ (docs/printables/h-rack.md)."""
    out = OUT / "printables" / "h-rack"
    for f in out.rglob("*.stl"):
        f.unlink()
    for name in p.VARIANTS:
        d = out / name               # one folder per rack, complete with its base (as on Printables)
        d.mkdir(parents=True, exist_ok=True)
        a = m.assembly(name)
        for key, stem in SHIP.items():
            export_stl(m.print_orientation(key, a[key]), str(d / f"{name}-{stem}.stl"))
        # the base is named by its footprint: S and L have the same 2x2 base
        export_stl(m.print_orientation("base", a["base"]), str(d / f"base-{m.layout(name).nx}x{p.NY}.stl"))
    (out / "listing.md").write_text(LISTING.read_text())
    print(f"wrote {out}/: {len(list(out.rglob('*.stl')))} STLs in {len(p.VARIANTS)} folders + listing.md")
    viewer()
    page = (OUT / "h-rack-viewer.html").resolve().as_uri() + "?shot&hide=grid&zoom=1.15"
    for name, view in SHOTS.items():
        png = (out / f"{name}.png").resolve()
        subprocess.run(["google-chrome", "--headless=new", "--use-angle=swiftshader",
                        "--enable-unsafe-swiftshader", "--hide-scrollbars", "--window-size=1600,1200",
                        "--virtual-time-budget=4000", f"--screenshot={png}", page + view],
                       check=True, capture_output=True)
        print(f"wrote {png.relative_to(Path.cwd())}")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    {(): parts, ("--viewer",): viewer, ("--slices",): slices, ("--printables",): printables}.get(
        tuple(argv), lambda: (_ for _ in ()).throw(SystemExit(f"unknown args: {argv}")))()


if __name__ == "__main__":
    main()
