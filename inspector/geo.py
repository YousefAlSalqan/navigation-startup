"""Small geographic primitives and bounded spatial candidate indexing.

Coordinates are always [longitude, latitude] in WGS84. Haversine metres are used
for routing length and its matching heuristic. Local planar metres are only for
candidate indexing, polygon area and segment projection, not surveyed accuracy.
"""
import math

EARTH_M = 6_371_008.8
LATITUDE = 42.36
X_SCALE = math.pi * EARTH_M / 180 * math.cos(math.radians(LATITUDE))
Y_SCALE = math.pi * EARTH_M / 180


def distance(a, b):
    """Return great-circle metres under the same spherical metric as A* uses."""
    lat1, lat2 = math.radians(a[1]), math.radians(b[1])
    dlat, dlon = lat2 - lat1, math.radians(b[0] - a[0])
    value = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_M * math.asin(math.sqrt(min(1, max(0, value))))


def xy(point):
    """Project a local lon/lat pair into approximate metres for spatial queries."""
    return point[0] * X_SCALE, point[1] * Y_SCALE


def project_segment(point, a, b):
    """Return clamped segment fraction, projected lon/lat and exact snap distance."""
    px, py = xy(point)
    ax, ay = xy(a)
    bx, by = xy(b)
    denominator = (bx - ax) ** 2 + (by - ay) ** 2
    fraction = 0 if not denominator else max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / denominator))
    snapped = [a[0] + fraction * (b[0] - a[0]), a[1] + fraction * (b[1] - a[1])]
    return fraction, snapped, distance(point, snapped)


def coordinate_bounds(coordinates):
    """Return a lon/lat bounding box for arbitrarily nested GeoJSON coordinates."""
    points = []
    def visit(value):
        """Collect positions while ignoring optional altitude components."""
        if value and isinstance(value[0], (int, float)):
            points.append(value[:2])
        else:
            for child in value:
                visit(child)
    visit(coordinates)
    if not points:
        raise ValueError("Empty geometry")
    return min(p[0] for p in points), min(p[1] for p in points), max(p[0] for p in points), max(p[1] for p in points)


def ring_contains(point, ring):
    """Use an even/odd ray test, including points on a polygon boundary."""
    x, y = point
    inside = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        cross = (x - a[0]) * (b[1] - a[1]) - (y - a[1]) * (b[0] - a[0])
        if abs(cross) < 1e-13 and min(a[0], b[0]) - 1e-12 <= x <= max(a[0], b[0]) + 1e-12 and min(a[1], b[1]) - 1e-12 <= y <= max(a[1], b[1]) + 1e-12:
            return True
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            inside = not inside
    return inside


def contains(point, geometry):
    """Test Polygon/MultiPolygon containment, respecting interior holes."""
    if geometry["type"] not in ("Polygon", "MultiPolygon"):
        return False
    polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    return any(rings and ring_contains(point, rings[0]) and not any(ring_contains(point, hole) for hole in rings[1:]) for rings in polygons)


def area_m2(geometry):
    """Approximate local polygon area, subtracting holes, for disclosed density units."""
    def ring_area(ring):
        """Compute one ring's absolute shoelace area in local projected metres."""
        points = [xy(p) for p in ring]
        # Shift coordinates to reduce cancellation of large State Plane-like values.
        ox, oy = points[0]
        points = [(x - ox, y - oy) for x, y in points]
        return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))) / 2
    polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    return sum(max(0, ring_area(rings[0]) - sum(ring_area(hole) for hole in rings[1:])) for rings in polygons if rings)


class SpatialIndex:
    """Uniform bounding-box buckets, followed by caller-owned exact predicates.

    This reduces typical local candidate work. Dense overlaps still cost their
    candidate count. It never claims universal logarithmic query complexity.
    """

    def __init__(self, items, bounds, cell_m=200):
        """Index each item in every cell touched by its finite bounding rectangle."""
        self.items, self.cells, self.cell_m = list(items), {}, cell_m
        for index, item in enumerate(self.items):
            west, south, east, north = bounds(item)
            low, high = xy([west, south]), xy([east, north])
            xs = range(math.floor(low[0] / cell_m), math.floor(high[0] / cell_m) + 1)
            ys = range(math.floor(low[1] / cell_m), math.floor(high[1] / cell_m) + 1)
            if len(xs) * len(ys) > 10000:
                raise ValueError("Geometry extent is unsuitable for the bounded local index")
            for x in xs:
                for y in ys:
                    self.cells.setdefault((x, y), []).append(index)

    def candidates(self, point, radius_m=0):
        """Return deduplicated items in all cells touched by a query square."""
        x, y = xy(point)
        seen = set()
        for cx in range(math.floor((x - radius_m) / self.cell_m), math.floor((x + radius_m) / self.cell_m) + 1):
            for cy in range(math.floor((y - radius_m) / self.cell_m), math.floor((y + radius_m) / self.cell_m) + 1):
                for index in self.cells.get((cx, cy), ()):
                    if index not in seen:
                        seen.add(index)
                        yield self.items[index]
