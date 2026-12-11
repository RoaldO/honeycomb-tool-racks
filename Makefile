.PHONY: test h-rack h-rack-slices h-rack-viewer h-rack-printables plier-bin plier-bin-slices plier-bin-viewer plier-bin-printables clean

test:
	uv run pytest

# H-racks S/M/L: every part in print orientation -> build/h-rack-<S|M|L>-<part>.step/.stl
h-rack:
	uv run python -m cad.h_rack.build

# Test slices: slot (side plate) + tab (bar end), version engraved
# -> build/h-rack-slice-<slot|tab>-v<N>.stl (docs/h-rack-testprints.md)
h-rack-slices:
	uv run python -m cad.h_rack.build --slices

# 3D preview of S, M, L (+ M flat on the bed) -> build/h-rack-viewer.html, open in a browser
h-rack-viewer:
	uv run python -m cad.h_rack.build --viewer

# Plier bin 2x2: parts per bed in print orientation -> build/plier-bin-bed<N>-<part>.stl
plier-bin:
	uv run python -m cad.plier_bin.build

# Its test slices (wall slot + ridge pocket, floor ridge, partition tab), version engraved
# -> build/plier-bin-slice-<name>-v<N>.stl (docs/plier-bin-testprints.md)
plier-bin-slices:
	uv run python -m cad.plier_bin.build --slices

# 3D preview with plier indications -> build/plier-bin-viewer.html
plier-bin-viewer:
	uv run python -m cad.plier_bin.build --viewer

# Printables upload packages (STLs with plain names, listing text, renders) -> build/printables/<name>/
h-rack-printables:
	uv run python -m cad.h_rack.build --printables

# (plier bin)
plier-bin-printables:
	uv run python -m cad.plier_bin.build --printables

clean:
	rm -rf build .pytest_cache
