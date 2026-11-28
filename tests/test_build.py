"""Check source ring assembly and destination-selection invariants without network."""
import unittest

from inspector.build import join_rings, resolve_address, route_case
from inspector.graph import NoPath


class BuildTests(unittest.TestCase):
    """Source gaps and policy ambiguity must be visible rather than fabricated."""

    def test_rings_join_by_identity_and_fail_on_gap(self):
        """Reversed member ways work, but near coordinates cannot close missing IDs."""
        self.assertEqual(join_rings([[1, 2], [1, 3], [2, 3]]), [[1, 2, 3, 1]])
        with self.assertRaises(ValueError):
            join_rings([[1, 2], [2, 3]])

    def test_primary_address_does_not_silently_choose_an_entrance(self):
        """Case resolution requires one unique primary source coordinate."""
        def feature(point):
            return {"properties": {"Full_Addr": "10 Example St", "Entry": "Primary"}, "geometry": {"coordinates": point}}
        self.assertEqual(resolve_address(" 10 EXAMPLE St ", [feature([1, 2])]), [1, 2])
        with self.assertRaises(ValueError):
            resolve_address("10 Example St", [feature([1, 2]), feature([2, 3])])

    def test_evening_park_destination_is_held_before_search(self):
        """A walk-through exception does not establish a destination visit's access."""
        with self.assertRaisesRegex(NoPath, "walk-through"):
            route_case(None, None, {"id": "central-esplanade"}, "evening")


if __name__ == "__main__":
    unittest.main()
