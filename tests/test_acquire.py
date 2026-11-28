"""Source failures must not replace a valid cached snapshot with bad responses."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from inspector.acquire import acquire_dcr, acquire_source, acquisition_records, download, main, validate_features, verify_sources


class AcquisitionTests(unittest.TestCase):
    """Exercise atomic replacement with real file I/O and controlled HTTP responses."""

    def test_failed_or_empty_refresh_preserves_the_previous_source(self):
        """Both transport errors and syntactically invalid data leave the cache intact."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.json"
            original = '{"valid":"previous snapshot"}'
            path.write_text(original, encoding="utf-8")
            for response in (HTTPError("https://example.test", 503, "offline", {}, None), io.BytesIO(b""), io.BytesIO(b"not JSON")):
                with patch("inspector.acquire.urllib.request.urlopen") as request:
                    if isinstance(response, Exception):
                        request.side_effect = response
                    else:
                        request.return_value = response
                    with self.assertRaises((ValueError, HTTPError)):
                        download("https://example.test/source.json", path, refresh=True)
                self.assertEqual(path.read_text(encoding="utf-8"), original)
                self.assertFalse(path.with_suffix(".json.download").exists())

    def test_empty_feature_refresh_is_rejected_before_replacing_old_bytes(self):
        """A syntactically valid empty source is still a failed source for this region."""
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory)
            path = raw / "police-areas.geojson"
            previous = b'{"type":"FeatureCollection","features":[{"id":"old"}]}'
            path.write_bytes(previous)
            response = io.BytesIO(b'{"type":"FeatureCollection","features":[]}')
            with patch("inspector.acquire.RAW", raw), patch("inspector.acquire.SOURCES", {"police-areas": "fixture.geojson"}), patch("sys.argv", ["acquire", "--refresh"]), patch("inspector.acquire.urllib.request.urlopen", return_value=response):
                with self.assertRaises((ValueError, KeyError)):
                    main()
            self.assertEqual(path.read_bytes(), previous)

    def test_crime_cap_is_rejected_before_replacing_old_bytes(self):
        """The cap must be validated before promotion, not after losing the old cache."""
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory)
            path = raw / "cambridge-crime.json"
            previous = b'[{"previous":"valid source"}]'
            path.write_bytes(previous)
            rows = [{"file_number": "a", "crime": "Street Robbery", "date_of_report": "2026-01-01T00:00:00", "reporting_area": "1"}] * 50000
            with patch("inspector.acquire.RAW", raw), patch("inspector.acquire.SOURCES", {}), patch("sys.argv", ["acquire", "--refresh"]), patch("inspector.acquire.get_json", return_value=[{"count": "49999"}]), patch("inspector.acquire.urllib.request.urlopen", return_value=io.BytesIO(json.dumps(rows).encode())):
                with self.assertRaises(ValueError):
                    main()
            self.assertEqual(path.read_bytes(), previous)

    def test_bad_pbf_refresh_preserves_the_old_file(self):
        """A parser rejection must occur before the PBF's atomic promotion."""
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory)
            path = raw / "massachusetts.osm.pbf"
            previous = b"previous accepted PBF fixture bytes"
            path.write_bytes(previous)
            crime = [{"file_number": "a", "crime": "Street Robbery", "date_of_report": "2026-01-01T00:00:00", "reporting_area": "1"}]
            def response(request, **kwargs):
                """Return shaped crime data, then a deliberately invalid binary source."""
                return io.BytesIO(json.dumps(crime).encode() if "cambridgema.gov/resource" in request.full_url else b"invalid PBF")
            with patch("inspector.acquire.RAW", raw), patch("inspector.acquire.SOURCES", {}), patch("sys.argv", ["acquire", "--refresh"]), patch("inspector.acquire.acquire_dcr"), patch("inspector.acquire.get_json", return_value=[{"count": "1"}]), patch("inspector.acquire.urllib.request.urlopen", side_effect=response), patch("inspector.acquire.extract_osm", side_effect=ValueError("invalid PBF")), patch("inspector.acquire.validate_pbf", side_effect=ValueError("invalid PBF"), create=True):
                with self.assertRaises(ValueError):
                    main()
            self.assertEqual(path.read_bytes(), previous)

    def test_empty_dcr_identity_response_preserves_the_old_inventory(self):
        """A zero-ID response is not accepted as a complete inventory for this region."""
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory)
            path = raw / "dcr-lights-bounded.geojson"
            previous = b'{"type":"FeatureCollection","features":[{"id":"previous"}]}'
            path.write_bytes(previous)
            with patch("inspector.acquire.RAW", raw), patch("inspector.acquire.get_json", return_value={"objectIds": [], "objectIdFieldName": "OBJECTID"}):
                with self.assertRaises(ValueError):
                    acquire_dcr(refresh=True)
            self.assertEqual(path.read_bytes(), previous)

    def test_accepted_receipt_detects_tampering_and_preserves_original_query(self):
        """Cached validation must not rewrite which query originally produced the bytes."""
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory)
            path = raw / "police-areas.geojson"
            data = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"CADRA": 1}, "geometry": {"type": "Point", "coordinates": [-71.1, 42.36]}}]}
            with patch("inspector.acquire.RAW", raw), patch("inspector.acquire.urllib.request.urlopen", return_value=io.BytesIO(json.dumps(data).encode())):
                acquire_source("police-areas", "https://example.test/original-query", path, validate_features, refresh=True)
                acquire_source("police-areas", "https://example.test/new-query", path, validate_features)
                self.assertEqual(acquisition_records()["sources"]["police-areas"]["url"], "https://example.test/original-query")
                path.write_text("changed source", encoding="utf-8")
                with self.assertRaises(ValueError):
                    verify_sources(["police-areas"])

    def test_empty_crime_is_unavailable_not_zero_history(self):
        """Even syntactically valid empty historical responses are rejected."""
        from inspector.acquire import validate_crime
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.json"
            path.write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError):
                validate_crime(path)


if __name__ == "__main__":
    unittest.main()
