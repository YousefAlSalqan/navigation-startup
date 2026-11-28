"""Source failures must not replace a valid cached snapshot with bad responses."""
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from inspector.acquire import download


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


if __name__ == "__main__":
    unittest.main()
