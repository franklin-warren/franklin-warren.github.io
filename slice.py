"""Slice an STL, a STEP assembly or a GLB into layer outlines, inner walls and infill lines
for the website's slicer animation.

Usage:
    python slice.py model.stl                 # writes layers.json next to index.html
    python slice.py assembly.stp              # a whole Fusion assembly, every body sliced separately then merged
    python slice.py assembly.stp --min-part 5 # skip bodies smaller than 5 mm (screws, SMD parts)
    python slice.py model.stl --layers 120    # more layers = finer, bigger file
    python slice.py model.stl --up y          # if the model was exported Y-up
    python slice.py model.stl --pattern lines # straight-line infill instead of gyroid

Needs: pip install trimesh shapely networkx scipy rtree contourpy cascadio   (cascadio only for STEP)
"""
import argparse
import json
import math
import os
import tempfile

import numpy as np
import trimesh
from contourpy import contour_generator
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.ops import unary_union


def flat(coords, origin):
    """Loop of (x, y) -> flat list rounded to 0.1 mm, shifted so the part sits at 0,0."""
    out = []
    for x, y in coords:
        out += [round(x - origin[0], 1), round(y - origin[1], 1)]
    return out


def polys_of(geom):
    if geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)
    return [g for g in getattr(geom, "geoms", []) if isinstance(g, Polygon)]


def hatch(region, spacing, angle):
    """Straight infill lines at `angle` degrees, clipped to `region`, in zigzag order."""
    if region.is_empty:
        return []
    c = region.centroid
    r = math.hypot(region.bounds[2] - region.bounds[0], region.bounds[3] - region.bounds[1])
    segs = []
    for k, off in enumerate(np.arange(-r, r, spacing)):
        line = LineString([(c.x - r, c.y + off), (c.x + r, c.y + off)])
        line = affinity.rotate(line, angle, origin=c)
        cut = line.intersection(region)
        parts = [cut] if cut.geom_type == "LineString" else list(getattr(cut, "geoms", []))
        for p in parts:
            if p.geom_type != "LineString" or p.length < spacing * 0.5:
                continue
            pts = list(p.coords)
            if k % 2:  # alternate direction so the "nozzle" zigzags
                pts.reverse()
            segs.append(pts)
    return segs


def fill_open(segments, gap):
    """Outlines of a section whose loops do not close: thicken the raw cut segments by `gap` so
    small breaks join up, fill each joined loop solid, then shrink it back by the same amount."""
    lines = [LineString(seg) for seg in segments if np.ptp(seg, axis=0).max() > 1e-6]
    if not lines:
        return []
    joined = unary_union([l.buffer(gap) for l in lines])
    out = []
    for p in polys_of(joined):
        solid = Polygon(p.exterior).buffer(-gap)
        hull = p.convex_hull.buffer(-gap)
        if solid.area < 0.5 * hull.area:  # whole faces missing, so the loop never closed: use its hull (fine for servo-like boxes)
            solid = hull
        out += [q for q in polys_of(solid) if q.area > (4 * gap) ** 2]
    return out


def load_bodies(path, up, min_part):
    """Every body of the file as a separate mesh, in mm, Z up."""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".stp", ".step"):
        import cascadio  # STEP -> GLB through OpenCascade
        glb = os.path.join(tempfile.mkdtemp(), "model.glb")
        cascadio.step_to_glb(path, glb, tol_linear=0.2, tol_angular=0.8)  # 0.2 mm is far finer than the canvas shows, and keeps big assemblies in memory
        path, ext = glb, ".glb"
    loaded = trimesh.load(path)
    bodies = loaded.dump() if isinstance(loaded, trimesh.Scene) else [loaded]
    if ext in (".glb", ".gltf"):  # glTF is in metres
        for b in bodies:
            b.apply_scale(1000)
    if up == "y":
        for b in bodies:
            b.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
    return [b for b in bodies if len(b.faces) and (b.bounds[1] - b.bounds[0]).max() >= min_part]


def gyroid(region, cell, z):
    """Gyroid infill at height z: the curves where sin x cos y + sin y cos z + sin z cos x = 0,
    with one period every `cell` mm, clipped to `region`. The pattern shifts with z, like a real slicer's."""
    if region.is_empty:
        return []
    x0, y0, x1, y1 = region.bounds
    k = 2 * math.pi / cell
    n = max(8, int((max(x1 - x0, y1 - y0) / cell) * 24))  # grid fine enough for smooth curves
    xs, ys = np.linspace(x0, x1, n), np.linspace(y0, y1, n)
    X, Y = np.meshgrid(xs * k, ys * k)
    Z = z * k
    F = np.sin(X) * np.cos(Y) + np.sin(Y) * np.cos(Z) + np.sin(Z) * np.cos(X)
    segs = []
    for j, line in enumerate(contour_generator(xs, ys, F).lines(0.0)):
        cut = LineString(line).intersection(region)
        parts = [cut] if cut.geom_type == "LineString" else list(getattr(cut, "geoms", []))
        for p in parts:
            if p.geom_type != "LineString" or p.length < cell * 0.15:
                continue
            pts = list(p.simplify(cell / 60).coords)
            if j % 2:
                pts.reverse()
            segs.append(pts)
    return segs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl", help="an .stl, .stp/.step or .glb file")
    ap.add_argument("-o", "--out", default="layers.json")
    ap.add_argument("--layers", type=int, default=90, help="number of layers to show")
    ap.add_argument("--wall", type=float, default=0.0, help="wall line width in mm (default: auto)")
    ap.add_argument("--infill", type=float, default=0.0, help="infill line spacing in mm (default: auto)")
    ap.add_argument("--up", choices=["z", "y"], default="z")
    ap.add_argument("--pattern", choices=["gyroid", "lines"], default="gyroid")
    ap.add_argument("--min-part", type=float, default=0.0, help="skip bodies smaller than this, in mm")
    ap.add_argument("--simplify", type=float, default=0.0, help="outline simplification in mm (default: auto)")
    a = ap.parse_args()

    bodies = load_bodies(a.stl, a.up, a.min_part)
    lo = np.min([b.bounds[0] for b in bodies], axis=0)
    hi = np.max([b.bounds[1] for b in bodies], axis=0)
    size = max(hi[0] - lo[0], hi[1] - lo[1])
    wall = a.wall or size / 80
    spacing = a.infill or size / 22
    tol = a.simplify or size / 600

    height = hi[2] - lo[2]
    step = height / a.layers
    zs = lo[2] + step * (np.arange(a.layers) + 0.5)  # slice mid-layer, never exactly on a face
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2

    # slice each body on its own, so one part's outline is never mistaken for a hole in another
    per_layer = [[] for _ in zs]
    for b in bodies:
        blo, bhi = b.bounds[:, 2]
        idx = [i for i, z in enumerate(zs) if blo < z < bhi]
        if not idx:
            continue
        heights = [zs[i] for i in idx]
        secs = b.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=heights)
        # an open, non-watertight body (bought parts like servos often are) gives broken outlines: rebuild them from the raw cut segments
        raw = None if b.is_watertight else trimesh.intersections.mesh_multiplane(b, [0, 0, 0], [0, 0, 1], heights)[0]
        for k, (i, sec) in enumerate(zip(idx, secs)):
            polys = []
            if sec is not None:
                try:
                    polys = [p.simplify(tol) for p in sec.polygons_full if p is not None and p.is_valid and p.area > 0]  # simplify now: big assemblies run out of memory otherwise
                except Exception:
                    polys = []
            if raw is not None:
                polys += [p.simplify(tol) for p in fill_open(raw[k], gap=1.5)]
            per_layer[i] += polys

    layers = []
    for i, polys in enumerate(per_layer):
        if not polys:
            layers.append({"o": [], "w": [], "f": []})
            continue
        shape = unary_union(polys).simplify(tol)
        outline, walls, fill = [], [], []
        for poly in polys_of(shape.buffer(0)):  # buffer(0) cleans up degenerate edges left by simplify
            if poly.area < wall * wall:
                continue
            for ring in [poly.exterior, *poly.interiors]:
                outline.append(flat(ring.coords, (cx, cy)))
            try:  # an inset of a tiny or sliver shape can blow up: skip its walls and infill if it does
                for inner in polys_of(poly.buffer(-wall, join_style="mitre", mitre_limit=2)):
                    for ring in [inner.exterior, *inner.interiors]:
                        walls.append(flat(ring.coords, (cx, cy)))
                core = poly.buffer(-wall * 2, join_style="mitre", mitre_limit=2)
                pattern = (gyroid(core, spacing * 2, zs[i] - lo[2]) if a.pattern == "gyroid"
                           else hatch(core, spacing, 45 if i % 2 else -45))
            except Exception:
                continue
            for seg in pattern:
                fill.append(flat(seg, (cx, cy)))
        layers.append({"o": outline, "w": walls, "f": fill})

    out = {
        "size": [round(hi[0] - lo[0], 1), round(hi[1] - lo[1], 1), round(height, 1)],
        "step": round(step, 3),
        "layers": layers,
    }
    with open(a.out, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    pts = sum(len(l) // 2 for L in layers for k in ("o", "w", "f") for l in L[k])
    print(f"{a.layers} layers, {pts} points -> {a.out}")


if __name__ == "__main__":
    main()
