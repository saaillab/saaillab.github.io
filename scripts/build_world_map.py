#!/usr/bin/env python3
"""Build compact SVG geometry for the collaborations world map from Natural Earth (public domain).

Source : Natural Earth 110m admin-0 countries (https://www.naturalearthdata.com, public domain)
Projection : Natural Earth (Savric, Patterson, Jenny 2015 polynomial form)
Output : src/data/world-map-natural-earth.json

Usage: python scripts/build_world_map.py [path/to/ne_110m_admin_0_countries.geojson]
If no local file is given the GeoJSON is downloaded from the natural-earth-vector mirror.
"""
import json
import math
import pathlib
import sys
import urllib.request

URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson"
OUT = pathlib.Path(__file__).resolve().parents[1] / "src" / "data" / "world-map-natural-earth.json"

LAT_TOP = 84.0
LAT_BOTTOM = -58.0
WIDTH = 1000.0

HUBS = {
    "origin": (-6.1659, 39.2026),
    "zstc": (-6.15, 38.65),
    "cphk": (-5.03, 39.75),
    "iitm-wsai": (12.9915, 80.2337),
    "rutag": (11.20, 80.95),
    "penn-state": (40.7982, -77.8599),
    "columbia": (40.8075, -73.9626),
    "oxford": (51.7548, -1.2544),
    "cambridge": (52.2053, 0.1218),
    "deakin": (-37.847, 145.114),
    "nau": (32.029, 118.842),
}


def natural_earth(lon_deg, lat_deg):
    lam = math.radians(lon_deg)
    phi = math.radians(lat_deg)
    p2 = phi * phi
    p4 = p2 * p2
    x = lam * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * p2 * (0.003971 * p2 - 0.001529 * p4)))
    y = phi * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4)))
    return x, y


X_MAX = natural_earth(180, 0)[0]
Y_TOP = natural_earth(0, LAT_TOP)[1]
Y_BOTTOM = natural_earth(0, LAT_BOTTOM)[1]
SCALE = WIDTH / (2 * X_MAX)
HEIGHT = round((Y_TOP - Y_BOTTOM) * SCALE, 1)


def project(lon, lat):
    x, y = natural_earth(lon, lat)
    return round(WIDTH / 2 + x * SCALE, 1), round((Y_TOP - y) * SCALE, 1)


def ring_path(ring, min_extent=1.2):
    pts = []
    for lon, lat in ring:
        lat = max(LAT_BOTTOM, min(LAT_TOP, lat))
        pt = project(lon, lat)
        if not pts or pt != pts[-1]:
            pts.append(pt)
    if len(pts) < 3:
        return ""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if max(xs) - min(xs) < min_extent and max(ys) - min(ys) < min_extent:
        return ""
    head = f"M{pts[0][0]:g} {pts[0][1]:g}"
    rest = " ".join(f"{x:g} {y:g}" for x, y in pts[1:])
    return f"{head}L{rest}Z"


def geometry_path(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    out = []
    for poly in polys:
        # Only exterior rings: 110m land has few holes and they are not needed for this map.
        d = ring_path(poly[0])
        if d:
            out.append(d)
    return "".join(out)


def line_path(points):
    pts = [project(lon, lat) for lon, lat in points]
    return f"M{pts[0][0]:g} {pts[0][1]:g}" + "".join(f"L{x:g} {y:g}" for x, y in pts[1:])


def build_graticule():
    paths = []
    for lon in range(-150, 181, 30):
        if lon in (-180, 180):
            continue
        paths.append(line_path([(lon, lat) for lat in range(int(LAT_BOTTOM), int(LAT_TOP) + 1, 2)]))
    for lat in (-30, 0, 30, 60):
        paths.append(line_path([(lon, lat) for lon in range(-180, 181, 5)]))
    return paths


def build_outline():
    left = [(-180, lat) for lat in range(int(LAT_BOTTOM), int(LAT_TOP) + 1, 2)]
    right = [(180, lat) for lat in range(int(LAT_TOP), int(LAT_BOTTOM) - 1, -2)]
    pts = [project(lon, lat) for lon, lat in left + right]
    return f"M{pts[0][0]:g} {pts[0][1]:g}" + "".join(f"L{x:g} {y:g}" for x, y in pts[1:]) + "Z"


def load_geojson():
    if len(sys.argv) > 1:
        return json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    req = urllib.request.Request(URL, headers={"User-Agent": "saail-map-builder/1.0"})
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))


def main():
    data = load_geojson()
    countries = []
    for feat in data["features"]:
        props = feat["properties"]
        iso = props.get("ADM0_A3") or props.get("ISO_A3") or ""
        if iso == "ATA":
            continue
        d = geometry_path(feat["geometry"])
        if not d:
            continue
        countries.append({"iso": iso, "name": props.get("NAME") or props.get("ADMIN") or iso, "d": d})
    countries.sort(key=lambda c: c["iso"])

    points = {}
    for key, (lat, lon) in HUBS.items():
        x, y = project(lon, lat)
        points[key] = [x, y]

    result = {
        "source": "Natural Earth 110m admin-0 countries (public domain), Natural Earth projection",
        "width": WIDTH,
        "height": HEIGHT,
        "outline": build_outline(),
        "graticule": build_graticule(),
        "countries": countries,
        "points": points,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {OUT} | countries={len(countries)} | size={OUT.stat().st_size / 1024:.1f} KB | viewBox=0 0 {WIDTH:g} {HEIGHT:g}")
    for key, (x, y) in points.items():
        print(f"  {key:11s} -> ({x:7.1f}, {y:6.1f})")


if __name__ == "__main__":
    main()
