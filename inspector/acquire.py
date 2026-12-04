"""Reproducible source acquisition and bounded extraction from real OSM PBF.

Run with ``python -m inspector.acquire``. Existing nonempty snapshots are reused
unless --refresh is explicit. Downloads are atomic, and a failed response never
silently becomes an empty valid source. Large/raw/private data lives in .local.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import math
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
    temporary.write_text(json.dumps(data, ensure_ascii=False, separators=None if indent else (",", ":"), indent=indent), encoding="utf-8", newline="\n")
    temporary.replace(path)


def download(url, path, refresh=False, validator=None):
    """Download or reuse a source, preserving a valid old file on HTTP failure."""
    path = Path(path)
    if path.exists() and path.stat().st_size and not refresh:
        if validator:
            validator(path)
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
        if validator:
            validator(temporary)
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()
    return path


def get_json(url):
    """Read a small public API response and reject malformed JSON."""
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=90) as response:
        return json.load(response)


def validate_features(path):
    """Reject empty/wrong-shaped source inventories before replacing a valid cache."""
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or data.get("type") != "FeatureCollection" or not isinstance(data.get("features"), list) or not data["features"]:
        raise ValueError("Expected a nonempty source FeatureCollection")
    for feature in data["features"]:
        if feature.get("type") != "Feature" or not isinstance(feature.get("properties"), dict) or not feature.get("geometry"):
            raise ValueError("Malformed source feature")
        coordinates = feature["geometry"].get("coordinates")
        def valid_coordinates(value):
            """Check finite WGS84 positions while retaining optional altitude values."""
            if not isinstance(value, list) or not value:
                return False
            if isinstance(value[0], (int, float)):
                return len(value) >= 2 and all(isinstance(v, (int, float)) and math.isfinite(v) for v in value) and -180 <= value[0] <= 180 and -90 <= value[1] <= 90
            return all(valid_coordinates(child) for child in value)
        if not valid_coordinates(coordinates):
            raise ValueError("Source geometry has invalid or empty WGS84 coordinates")
    return len(data["features"])


def validate_crime(path, expected_count=None):
    """Reject empty, capped, malformed or count-mismatched historical report responses."""
    rows = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list) or not rows or len(rows) >= 50000:
        raise ValueError("Crime response is empty or may be truncated")
    if any(not isinstance(row, dict) or not isinstance(row.get("crime"), str) or not isinstance(row.get("date_of_report"), str) for row in rows):
        raise ValueError("Crime response has an unexpected schema")
    if expected_count is not None and len(rows) != expected_count:
        raise ValueError("Crime count query and downloaded response disagree")
    return len(rows)


def load_osmium():
    """Load the pinned import-only parser from the local tools directory if present."""
    tools = ROOT / ".local" / "python-tools"
    if tools.exists() and str(tools) not in sys.path:
        sys.path.insert(0, str(tools))
    try:
        import osmium
    except ImportError as error:
        raise SystemExit("Install requirements-data.txt before validating/extracting PBF") from error
    return osmium


def validate_pbf(path):
    """Parse every staged PBF buffer before promotion, including truncated-tail errors."""
    osmium = load_osmium()
    # The C++ filter rejects all entities after parsing. Python receives none,
    # but every input buffer is consumed so a corrupt/truncated tail still fails.
    for _ in osmium.FileProcessor(osmium.io.File(str(path), "pbf")).with_filter(osmium.filter.IdFilter([])):
        pass


def acquisition_records():
    """Read accepted-source receipts, or an empty registry before first acquisition."""
    path = RAW / "acquisition-manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"sources": {}}


def cached_receipt(name, path, adopt=False):
    """Verify existing bytes against their receipt rather than blessing a changed cache."""
    receipt = acquisition_records()["sources"].get(name)
    if receipt and receipt["sha256"] != digest(path):
        raise ValueError(f"Cached source {name} differs from its acquisition receipt. Investigate or explicitly refresh.")
    if not receipt and not adopt:
        raise ValueError(f"Cached source {name} lacks a receipt. Use --adopt-cache only for a reviewed legacy snapshot.")
    return receipt


def record_source(name, path, url, cached=False, prior=None, details=None):
    """Persist actual acceptance/query/hash metadata without inventing retrieval dates."""
    now = datetime.now(timezone.utc).isoformat()
    data = json.loads(Path(path).read_text(encoding="utf-8-sig")) if Path(path).suffix in {".json", ".geojson"} else None
    count = len(data["features"]) if isinstance(data, dict) and "features" in data else len(data["elements"]) if isinstance(data, dict) and "elements" in data else len(data) if isinstance(data, list) else None
    receipt = dict(prior) if prior else {"retrieved_utc": None if cached else now, "origin": "reviewed legacy cache, original transport receipt unavailable" if cached else "accepted acquisition"}
    legacy_path = RAW / "cambridge-source-manifest.json"
    if cached and not prior and legacy_path.exists():
        legacy = json.loads(legacy_path.read_text(encoding="utf-8"))
        matching = next((row for row in legacy["datasets"] if row["id"] == name and row["sha256"].lower() == digest(path)), None)
        if matching and matching.get("retrievedUtc"):
            receipt.update({"retrieved_utc": matching["retrievedUtc"], "origin": "legacy snapshot matched to original research receipt by SHA-256"})
    receipt.update({"id": name, "sha256": digest(path), "bytes": Path(path).stat().st_size, "record_count": count, "accepted_utc": now})
    if not prior:
        receipt["url"] = url
    if details:
        for key, value in details.items():
            if not prior or key not in receipt:
                receipt[key] = value
    registry = acquisition_records()
    registry["sources"][name] = receipt
    save_json(RAW / "acquisition-manifest.json", registry, indent=2)
    return receipt


def acquire_source(name, url, path, validator, refresh=False, adopt=False, details=None):
    """Validate staged content, promote it, then record the accepted source identity."""
    cached = Path(path).exists() and not refresh
    prior = cached_receipt(name, path, adopt) if cached else None
    result = download(url, path, refresh, validator)
    record_source(name, result, url, cached, prior, details)
    return result


def verify_sources(names):
    """Require accepted receipts and matching hashes before a cached build consumes them."""
    receipts = acquisition_records()["sources"]
    for name in names:
        path = RAW / (name + (".geojson" if name in SOURCES or name == "dcr-lights-bounded" else ".json"))
        if name not in receipts or receipts[name]["sha256"] != digest(path):
            raise ValueError(f"Source {name} has no matching acquisition receipt. Acquire/adopt reviewed snapshots first.")
    return {name: receipts[name] for name in names}


def acquire_dcr(refresh=False, adopt=False):
    """Use ID-anchored pages, explicit WGS84 and count checks for DCR assets."""
    path = RAW / "dcr-lights-bounded.geojson"
    cached = path.exists() and not refresh
    prior = cached_receipt("dcr-lights-bounded", path, adopt) if cached else None
    if cached and prior:
        validate_features(path)
        return path
    parameters = {"f": "json", "where": "1=1", "geometry": ",".join(map(str, BBOX)), "geometryType": "esriGeometryEnvelope", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects", "returnIdsOnly": "true"}
    identity = get_json(DCR + "?" + urllib.parse.urlencode(parameters))
    if "objectIds" not in identity:
        raise ValueError("DCR did not supply a complete object-ID list")
    ids, features = sorted(identity["objectIds"]), []
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("DCR identity response is empty or contains duplicates")
    if cached:
        validate_features(path)
        features = json.loads(path.read_text(encoding="utf-8"))["features"]
    for start in ([] if cached else range(0, len(ids), 500)):
        page = get_json(DCR + "?" + urllib.parse.urlencode({"f": "geojson", "objectIds": ",".join(map(str, ids[start:start + 500])), "outFields": "*", "outSR": 4326, "returnGeometry": "true"}))
        if "features" not in page or page.get("exceededTransferLimit"):
            raise ValueError("DCR page is missing or truncated")
        features.extend(page["features"])
    field = identity["objectIdFieldName"]
    actual = [f["properties"][field] for f in features]
    if len(actual) != len(set(actual)) or set(actual) != set(ids):
        raise ValueError("DCR ID completeness check failed")
    if not cached:
        staged = path.with_suffix(".geojson.pending")
        try:
            save_json(staged, {"type": "FeatureCollection", "features": features})
            validate_features(staged)
            staged.replace(path)
        finally:
            if staged.exists():
                staged.unlink()
    record_source("dcr-lights-bounded", path, DCR, cached, prior, {"query": parameters, "id_count": len(ids), "id_completeness_checked_utc": datetime.now(timezone.utc).isoformat()})
    return path


def extract_osm(pbf_path, output):
    """Clip real OSM nodes/ways without a worldwide location cache.

    pyosmium reads binary PBF. Python retains only in-box nodes, accepted source
    ways and a few POIs. Missing outside nodes remain clipping boundaries, never
    synthetic connections. Foot-specific restrictions are preserved for filtering.
    """
    osmium = load_osmium()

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
    parser.add_argument("--adopt-cache", action="store_true", help="Accept reviewed legacy snapshots with unknown original retrieval timestamps")
    parser.add_argument("--pbf", type=Path, help="Use an existing real Massachusetts PBF snapshot")
    args = parser.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    # The official adapter URL is corrected against actual source research if renamed.
    for name, relative in SOURCES.items():
        acquire_source(name, CAMBRIDGE_BASE + relative, RAW / f"{name}.geojson", validate_features, args.refresh, args.adopt_cache)
    where = "date_of_report >= '2024-01-01T00:00:00'"
    crime_url = "https://data.cambridgema.gov/resource/xuad-73uj.json?" + urllib.parse.urlencode({"$select": "file_number,date_of_report,crime,reporting_area,location", "$where": where, "$limit": 50000, "$order": "date_of_report"})
    crime_path = RAW / "cambridge-crime.json"
    cached_crime = crime_path.exists() and not args.refresh
    prior_crime = acquisition_records()["sources"].get("cambridge-crime")
    if cached_crime and prior_crime:
        expected_count = prior_crime["record_count"]
    else:
        count_url = "https://data.cambridgema.gov/resource/xuad-73uj.json?" + urllib.parse.urlencode({"$select": "count(*) as count", "$where": where})
        expected_count = int(get_json(count_url)[0]["count"])
        if not 0 < expected_count < 50000:
            raise ValueError("Crime count is empty or exceeds the supported single-response limit")
    acquire_source("cambridge-crime", crime_url, crime_path, lambda path: validate_crime(path, expected_count), args.refresh, args.adopt_cache, {"query": {"where": where, "limit": 50000, "order": "date_of_report"}, "expected_count": expected_count})
    acquire_dcr(args.refresh, args.adopt_cache)
    pbf_path = args.pbf or RAW / "massachusetts.osm.pbf"
    # A supplied legacy PBF is never refreshed by overwriting an external path.
    pbf = acquire_source("massachusetts-pbf", OSM_URL, pbf_path, validate_pbf, args.refresh and not args.pbf, args.adopt_cache)
    output = RAW / "osm-network.json"
    if not output.exists() or args.refresh:
        extract_osm(pbf, output)
        record_source("osm-network", output, OSM_URL, details={"kind": "derived bounded PBF extract", "bbox": BBOX, "parent_pbf_sha256": digest(pbf)})
    else:
        prior = cached_receipt("osm-network", output, args.adopt_cache)
        data = json.loads(output.read_text(encoding="utf-8"))
        if not data.get("elements") or data.get("pbf_sha256") != digest(pbf):
            raise ValueError("Cached bounded extract is empty or does not match its parent PBF")
        record_source("osm-network", output, OSM_URL, True, prior, {"kind": "derived bounded PBF extract", "bbox": BBOX, "parent_pbf_sha256": digest(pbf)})
    print(f"Source cache ready: {RAW}", flush=True)


if __name__ == "__main__":
    main()
