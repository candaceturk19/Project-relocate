"""Convert the Census 2023 county boundaries (KML) into GeoJSON for the site's map.

Input:  data_raw/cb_2023_us_county_20m_kml_2026-12-08.zip   (never changed)
Output: assets/us_counties_2023_20m.geojson

- One feature per county, with id = 5-digit GEOID (the county FIPS code, kept as
  text) and properties name / state.
- Puerto Rico (state 72) is left out, matching the county table.
- Outer rings are written clockwise and holes counter-clockwise, the order
  Plotly's map engine needs.
- Coordinates are rounded to 3 decimals (about 100 m), plenty for a national map,
  and repeated points created by the rounding are dropped.
Uses only the Python standard library, so the website needs no extra package.
"""
import json
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data_raw" / "cb_2023_us_county_20m_kml_2026-12-08.zip"
OUT = ROOT / "assets" / "us_counties_2023_20m.geojson"
K = "{http://www.opengis.net/kml/2.2}"


def signed_area(pts):
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:])) / 2


def orient(pts, clockwise):
    """Plotly's map engine (d3-geo) needs outer rings clockwise and holes counter-clockwise;
    otherwise a shape is read as 'the whole globe except this county'."""
    is_cw = signed_area(pts) < 0
    return pts if is_cw == clockwise else pts[::-1]


def ring(coord_text):
    pts = []
    for token in coord_text.split():
        lon, lat = token.split(",")[:2]
        p = [round(float(lon), 3), round(float(lat), 3)]
        if not pts or p != pts[-1]:
            pts.append(p)
    if pts[0] != pts[-1]:
        pts.append(pts[0])
    return pts


def main():
    features, skipped = [], 0
    with zipfile.ZipFile(SRC) as z, z.open("cb_2023_us_county_20m.kml") as fh:
        for _, el in ET.iterparse(fh):
            if el.tag != K + "Placemark":
                continue
            attrs = {d.get("name"): d.text for d in el.iter(K + "SimpleData")}
            if attrs["STATEFP"] == "72":
                skipped += 1
                el.clear()
                continue
            polys = []
            for poly in el.iter(K + "Polygon"):
                outer = poly.find(f"{K}outerBoundaryIs/{K}LinearRing/{K}coordinates")
                inners = poly.findall(f"{K}innerBoundaryIs/{K}LinearRing/{K}coordinates")
                rings = [orient(ring(outer.text), True)] + [orient(ring(i.text), False) for i in inners]
                polys.append([r for r in rings if len(r) >= 4])
            features.append({
                "type": "Feature", "id": attrs["GEOID"],
                "properties": {"name": attrs["NAMELSAD"], "state": attrs["STUSPS"]},
                "geometry": {"type": "MultiPolygon", "coordinates": polys},
            })
            el.clear()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")),
                   encoding="utf-8")
    print(f"wrote {OUT.name}: {len(features)} counties, {skipped} Puerto Rico features left out, "
          f"{OUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
