"""Reproducible source acquisition and bounded extraction from real OSM PBF.

Run with ``python -m inspector.acquire``. Existing nonempty snapshots are reused
unless --refresh is explicit. Downloads are atomic, and a failed response never
silently becomes an empty valid source. Large/raw/private data lives in .local.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys
import time
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / ".local" / "raw"
BBOX = [-71.135, 42.345, -71.060, 42.380]
CAMBRIDGE_BASE = "https://raw.githubusercontent.com/cambridgegis/cambridgegis_data/main/"
SOURCES = {
    "police-areas": "Public_Safety/Police_Response_Districts/PUBLICSAFETY_PoliceResponseDistricts.geojson",
    "city-lights": "Infra/Street_Lights/INFRA_StreetLights.geojson",
    "park-lights": "Infra/Park_Lights/INFRA_ParkLights.geojson",
    "noncity-lights": "Infra/Street_Lights_Not_City_Owned/INFRA_StreetLightsNotCityOwned.geojson",
    "sidewalk-centerlines": "Trans/Sidewalk_Centerlines/TRANS_SidewalkCenterlines.geojson",
    "sidewalk-polygons": "Basemap/Sidewalks/BASEMAP_Sidewalks.geojson",
    "address-points": "Address/Address_Points/ADDRESS_AddressPoints.geojson",
}
DCR = "https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/DCR/Streetlights_NoEdits_Public/FeatureServer/0/query"
OSM_URL = "https://download.geofabrik.de/north-america/us/massachusetts-latest.osm.pbf"
USER_AGENT = "NavigationInspector/0.1 (local source verification prototype)"


def digest(path):
    """Hash a file in bounded-memory chunks for the source manifest."""
    checksum = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            checksum.update(chunk)
    return checksum.hexdigest()


def save_json(path, data, indent=None):
    """Atomically write UTF-8 JSON, optionally formatted for public inspection."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, separators=None if indent else (",", ":"), indent=indent), encoding="utf-8")
    temporary.replace(path)


def download(url, path, refresh=False):
    """Download or reuse a source, preserving a valid old file on HTTP failure."""
    path = Path(path)
    if path.exists() and path.stat().st_size and not refresh:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    temporary = path.with_suffix(path.suffix + ".download")
    try:
        with urllib.request.urlopen(request, timeout=240) as response, temporary.open("wb") as handle:
            while chunk := response.read(1024 * 1024):
                handle.write(chunk)
        if not temporary.stat().st_size:
            raise ValueError("Empty source response")
        if path.suffix in {".json", ".geojson"}:
            json.loads(temporary.read_text(encoding="utf-8-sig"))
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()
    return path


def get_json(url):
    """Read a small public API response and reject malformed JSON."""
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=90) as response:
        return json.load(response)


def acquire_dcr(refresh=False):
    """Use ID-anchored pages, explicit WGS84 and count checks for DCR assets."""
    path = RAW / "dcr-lights-bounded.geojson"
    if path.exists() and not refresh:
        return path
    parameters = {"f": "json", "where": "1=1", "geometry": ",".join(map(str, BBOX)), "geometryType": "esriGeometryEnvelope", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects", "returnIdsOnly": "true"}
    identity = get_json(DCR + "?" + urllib.parse.urlencode(parameters))
    if "objectIds" not in identity:
        raise ValueError("DCR did not supply a complete object-ID list")
    ids, features = sorted(identity["objectIds"]), []
    for start in range(0, len(ids), 500):
        page = get_json(DCR + "?" + urllib.parse.urlencode({"f": "geojson", "objectIds": ",".join(map(str, ids[start:start + 500])), "outFields": "*", "outSR": 4326, "returnGeometry": "true"}))
        if "features" not in page or page.get("exceededTransferLimit"):
            raise ValueError("DCR page is missing or truncated")
        features.extend(page["features"])
    field = identity["objectIdFieldName"]
    actual = [f["properties"][field] for f in features]
    if len(actual) != len(set(actual)) or set(actual) != set(ids):
        raise ValueError("DCR ID completeness check failed")
    save_json(path, {"type": "FeatureCollection", "features": features})
    return path


def extract_osm(pbf_path, output):
    """Clip real OSM nodes/ways without a worldwide location cache.

    pyosmium reads binary PBF. Python retains only in-box nodes, accepted source
    ways and a few POIs. Missing outside nodes remain clipping boundaries, never
    synthetic connections. Foot-specific restrictions are preserved for filtering.
    """
    tools = ROOT / ".local" / "python-tools"
    if tools.exists():
        sys.path.insert(0, str(tools))
    try:
        import osmium
    except ImportError as error:
        raise SystemExit("Install the import-only requirements-data.txt before extracting PBF") from error

    class Clip(osmium.SimpleHandler):
        """Stream a sorted OSM snapshot, retaining only this inspector's source area."""

        def __init__(self):
            """Keep bounded coordinate/tag dictionaries and source element identities."""
            super().__init__()
            self.nodes, self.ways, self.relations, self.pois = {}, {}, [], set()

        def node(self, node):
            """Retain actual in-box coordinates and tags, including barriers and POIs."""
            lon, lat = node.location.lon, node.location.lat
            if BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]:
                tags = dict(node.tags)
                self.nodes[node.id] = {"type": "node", "id": node.id, "lon": lon, "lat": lat, "tags": tags}
                if tags.get("amenity") == "pub" or tags.get("name") in {"Central", "Central Square"}:
                    self.pois.add(node.id)

        def way(self, way):
            """Preserve highway, park/multipolygon support ways and pub footprints."""
            tags = dict(way.tags)
            if not (tags.get("highway") or tags.get("leisure") == "park" or tags.get("amenity") == "pub" or not tags):
                return
            refs = [node.ref for node in way.nodes]
            if any(ref in self.nodes for ref in refs):
                self.ways[way.id] = {"type": "way", "id": way.id, "nodes": refs, "tags": tags}

        def relation(self, relation):
            """Retain Esplanade boundaries and relevant explicit foot restrictions."""
            tags = dict(relation.tags)
            if "Esplanade" in tags.get("name", "") or tags.get("restriction:foot"):
                members = [{"type": {"w": "way", "n": "node", "r": "relation"}[m.type], "ref": m.ref, "role": m.role} for m in relation.members]
                if any(m["ref"] in self.ways for m in members if m["type"] == "way"):
                    self.relations.append({"type": "relation", "id": relation.id, "tags": tags, "members": members})

    started = time.perf_counter()
    handler = Clip()
    handler.apply_file(str(pbf_path), locations=False)
    used = handler.pois | {ref for way in handler.ways.values() for ref in way["nodes"]}
    reader = osmium.io.Reader(str(pbf_path))
    header = reader.header()
    stamp = header.get("osmosis_replication_timestamp")
    reader.close()
    data = {"version": 0.6, "generator": "navigation-inspector bounded pyosmium extraction", "bbox": BBOX, "source_timestamp": stamp, "pbf_sha256": digest(pbf_path), "parser_version": importlib.metadata.version("osmium"), "elements": [node for key, node in handler.nodes.items() if key in used] + list(handler.ways.values()) + handler.relations}
    save_json(output, data)
    print(json.dumps({"osm_elements": len(data["elements"]), "source_timestamp": stamp, "extract_seconds": round(time.perf_counter() - started, 2)}), flush=True)
    return output


def main():
    """Acquire actual snapshots, optionally refresh, then extract the bounded graph input."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--pbf", type=Path, help="Use an existing real Massachusetts PBF snapshot")
    args = parser.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    # The official adapter URL is corrected against actual source research if renamed.
    for name, relative in SOURCES.items():
        download(CAMBRIDGE_BASE + relative, RAW / f"{name}.geojson", args.refresh)
    where = "date_of_report >= '2024-01-01T00:00:00'"
    crime_url = "https://data.cambridgema.gov/resource/xuad-73uj.json?" + urllib.parse.urlencode({"$select": "file_number,date_of_report,crime,reporting_area,location", "$where": where, "$limit": 50000, "$order": "date_of_report"})
    crime_path = download(crime_url, RAW / "cambridge-crime.json", args.refresh)
    if len(json.loads(crime_path.read_text(encoding="utf-8"))) >= 50000:
        raise ValueError("Crime response may be truncated. Add pagination before using it.")
    acquire_dcr(args.refresh)
    pbf = args.pbf or download(OSM_URL, RAW / "massachusetts.osm.pbf", args.refresh)
    output = RAW / "osm-network.json"
    if not output.exists() or args.refresh:
        extract_osm(pbf, output)
    print(f"Source cache ready: {RAW}", flush=True)


if __name__ == "__main__":
    main()
