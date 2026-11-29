"""Prepare real source evidence and an explicitly experimental route objective.

Crime is area-level reported-event context. Lighting is inventory support, not
illuminance. Surface cues are OSM tags, not a current sidewalk condition survey.
The fixed coefficients were declared before either case was evaluated.
"""
from collections import Counter, defaultdict
from datetime import date, datetime
import math

from .geo import SpatialIndex, area_m2, contains, coordinate_bounds, distance

COEFFICIENTS = {"historical": 0.40, "lighting": 0.15, "surface": 0.25, "familiarity": 0.20}
SELECTED_CRIMES = {"Street Robbery", "Aggravated Assault", "Larceny from Person"}
MODEL = {
    "version": "experimental-0.2",
    "coefficients": COEFFICIENTS,
    "crime_half_life_days": 180,
    "crime_density_scale": 200,
    "unknown_historical_prior": 0.5,
    "lighting_support_radius_m": 120,
    "unknown_surface_prior": 0.25,
    "night_crime_multiplier": 2.0,
    "temporal_policy": "Strongest predicted twilight/night factor applies to the whole route. Manual contexts are test overrides.",
    "warning": "Preference cost, not a probability of harm or measured safety score.",
}
SOURCE_DATES = {"city-lights": "inventory edits through 2024; catalog modified 2025", "park-lights": "inventory edits 2014; catalog modified 2018", "noncity-lights": "2010 imagery, not field verified", "dcr-lights-bounded": "item modified 2023; current operation unknown"}


def collection(features):
    """Return a GeoJSON FeatureCollection without a misleading default CRS override."""
    return {"type": "FeatureCollection", "features": features}


def area_code(value):
    """Normalize numeric source area identifiers without changing their meaning."""
    try:
        return str(int(float(value)))
    except (ValueError, TypeError):
        return ""


class Evidence:
    """Shared immutable-in-use evidence with lightweight request-specific weights."""

    def __init__(self, sources, crimes, as_of):
        """Index real features and aggregate selected dated reports to actual areas."""
        self.as_of = date.fromisoformat(as_of)
        if sources["police-areas"]["features"] and not crimes:
            raise ValueError("Historical report source is unavailable, not zero observed history")
        self.records, self.layers, self.audit = {}, {}, {}
        counts, weighted, categories, seen = Counter(), defaultdict(float), defaultdict(Counter), set()
        excluded, matched = Counter(), set()
        first_day = date(self.as_of.year - 2, self.as_of.month, self.as_of.day)
        for row in crimes:
            if row.get("crime") not in SELECTED_CRIMES:
                excluded["other_category"] += 1
                continue
            try:
                day = datetime.fromisoformat(row["date_of_report"].replace("Z", "+00:00")).date()
            except (ValueError, KeyError):
                excluded["invalid_report_date"] += 1
                continue
            if not first_day <= day <= self.as_of:
                excluded["outside_window"] += 1
                continue
            key = (row.get("file_number"), row.get("crime"), row.get("date_of_report"), row.get("reporting_area"))
            if key in seen:
                excluded["duplicate_report_category"] += 1
                continue
            seen.add(key)
            code = area_code(row.get("reporting_area"))
            if not code:
                excluded["missing_area"] += 1
                continue
            counts[code] += 1
            weighted[code] += 2 ** (-(self.as_of - day).days / 180)
            categories[code][row["crime"]] += 1
        areas = []
        for feature in sources["police-areas"]["features"]:
            if feature["geometry"]["type"] not in {"Polygon", "MultiPolygon"}:
                continue
            code = area_code(feature["properties"].get("CADRA"))
            if code in matched:
                raise ValueError("Duplicate Cambridge reporting-area polygon")
            matched.add(code)
            square_km = area_m2(feature["geometry"]) / 1_000_000
            density = weighted[code] / max(square_km, 0.000001)
            properties = {"id": f"crime:{code}", "area": code, "selected_reports": counts[code], "weighted_reports": round(weighted[code], 3), "area_km2": round(square_km, 5), "weighted_reports_per_km2": round(density, 2), "value": min(1, density / 200), "categories": dict(categories[code]), "window_start": first_day.isoformat(), "as_of": as_of, "resolution": "Cambridge reporting area, not incident locations", "source": "https://data.cambridgema.gov/Public-Safety/Crime-Reports/xuad-73uj"}
            areas.append({"type": "Feature", "properties": properties, "geometry": feature["geometry"]})
        if set(counts) - matched:
            raise ValueError("Selected incident area codes have no authoritative polygons")
        self.layers["crime"] = collection(areas)
        self.area_index = SpatialIndex(areas, lambda f: coordinate_bounds(f["geometry"]["coordinates"]))
        lights = []
        for source in ("city-lights", "park-lights", "noncity-lights", "dcr-lights-bounded"):
            for index, feature in enumerate(sources.get(source, collection([]))["features"]):
                if not feature.get("geometry") or feature["geometry"]["type"] != "Point":
                    continue
                properties = feature.get("properties", {})
                asset = properties.get("PoleID") or properties.get("POLE_ID") or properties.get("OBJECTID") or index
                lights.append({"type": "Feature", "geometry": feature["geometry"], "properties": {"id": f"{source}:{asset}:{index}", "asset_id": str(asset), "source_id": source, "source_age": SOURCE_DATES[source], "operating_status": "unknown", "raw": properties}})
        self.layers["lights"] = collection(lights)
        self.light_index = SpatialIndex(lights, lambda f: (*f["geometry"]["coordinates"][:2], *f["geometry"]["coordinates"][:2]), cell_m=100)
        sidewalks, rejected = [], Counter()
        for index, feature in enumerate(sources.get("sidewalk-polygons", collection([]))["features"]):
            if not feature.get("geometry") or feature["geometry"]["type"] not in {"Polygon", "MultiPolygon"}:
                rejected[feature.get("geometry", {}).get("type", "missing")] += 1
                continue
            sidewalks.append({"type": "Feature", "geometry": feature["geometry"], "properties": {"id": f"sidewalk:{index}", "source_id": "sidewalk-polygons", "raw": feature["properties"], "condition": "unknown; GRADE is not a documented condition scale", "observation": "2018 aerial origins; source subsequently edited"}})
        self.layers["sidewalks"] = collection(sidewalks)
        self.sidewalk_index = SpatialIndex(sidewalks, lambda f: coordinate_bounds(f["geometry"]["coordinates"]))
        self.audit = {"crime_input_rows": len(crimes), "selected_reports": sum(counts.values()), "reporting_areas": len(areas), "crime_exclusions": dict(excluded), "light_records": len(lights), "sidewalk_polygons": len(sidewalks), "sidewalk_rejected_geometries": dict(rejected), "crime_latest_report": max((r.get("date_of_report", "") for r in crimes), default=None)}

    def attach(self, edges, nodes):
        """Associate frozen midpoint evidence to each physical segment using indexes.

        Midpoint sampling is an inspectable approximation. A long segment crossing
        an evidence boundary needs finer integration before claiming fine accuracy.
        Opposite directions on the same physical segment share source evidence.
        """
        matched = {}
        for edge in edges.values():
            physical = (edge.way_id, *sorted((edge.u, edge.v)))
            if physical in matched:
                self.records[edge.id] = matched[physical]
                continue
            point = [(nodes[edge.u][i] + nodes[edge.v][i]) / 2 for i in (0, 1)]
            area = next((f for f in self.area_index.candidates(point) if contains(point, f["geometry"])), None)
            nearby = [(distance(point, f["geometry"]["coordinates"]), f["properties"]) for f in self.light_index.candidates(point, 200)]
            nearest = min(nearby, default=None, key=lambda row: (row[0], row[1]["id"]))
            if nearest and nearest[0] > 200:
                nearest = None
            sidewalk = next((f for f in self.sidewalk_index.candidates(point) if contains(point, f["geometry"])), None)
            historical = {"value": area["properties"]["value"], "status": "area-level reported history", "area": area["properties"]["area"], "selected_reports": area["properties"]["selected_reports"], "density": area["properties"]["weighted_reports_per_km2"]} if area else {"value": 0.5, "status": "outside Cambridge coverage", "area": None, "selected_reports": None, "density": None}
            # This is explicitly weak inventory support, not a claim that a lamp works.
            gap = nearest[0] if nearest else None
            light_value = 0.5 + 0.5 * min(gap / 120, 1) if gap is not None else 1.0
            surface = edge.tags.get("surface", "unknown")
            surface_value = {"asphalt": 0, "concrete": 0, "paved": 0.05, "paving_stones": 0.1, "wood": 0.2, "compacted": 0.3, "sett": 0.4, "cobblestone": 0.5, "gravel": 0.5, "unpaved": 0.6, "dirt": 0.7, "ground": 0.7, "sand": 0.8}.get(surface, 0.25)
            record = {"historical": historical, "lighting": {"value": light_value, "nearest_m": round(gap, 1) if gap is not None else None, "asset": nearest[1] if nearest else None, "operating_status": "unknown", "interpretation": "inventory-support proxy; no verified illumination"}, "surface": {"value": surface_value, "osm_surface": surface, "current_condition": "unknown", "sidewalk_match": sidewalk["properties"] if sidewalk else None}, "topology": {"kind": "explicit pedestrian way" if edge.tags.get("highway") in {"footway", "pedestrian", "path", "steps", "living_street"} else "shared-road or cycleway representation", "level": edge.tags.get("level"), "bridge": edge.tags.get("bridge"), "source": f"https://www.openstreetmap.org/way/{edge.way_id}"}}
            self.records[edge.id] = matched[physical] = record

    def breakdown(self, edge, scenario="evening", known_edges=frozenset(), *, night_factor=None):
        """Scale night preferences uniformly, keeping source history/ETA unchanged.

        A daylight context never receives a lighting cost. Full night doubles
        the historical preference, not an asserted rate of crime. Twilight
        interpolates between the two. Familiarity and surface retain their costs.
        """
        if scenario not in {"day", "evening"}:
            raise ValueError("Scenario must be day or evening")
        if night_factor is None:
            night_factor = 0 if scenario == "day" else 1
        if isinstance(night_factor, bool) or not isinstance(night_factor, (int, float)) or not math.isfinite(night_factor) or not 0 <= night_factor <= 1:
            raise ValueError("Night factor must be a finite number from 0 to 1")
        if scenario == "day" and night_factor != 0:
            raise ValueError("Daylight cannot have a positive night factor")
        record = self.records[edge.source_id]
        factors = {"historical": record["historical"]["value"], "lighting": record["lighting"]["value"] * night_factor, "surface": record["surface"]["value"], "familiarity": 0 if not known_edges or edge.source_id in known_edges else 1}
        parts = {key: edge.seconds * COEFFICIENTS[key] * value for key, value in factors.items()}
        parts["historical"] *= 1 + (MODEL["night_crime_multiplier"] - 1) * night_factor
        factors["night_factor"] = night_factor
        return {"walking": edge.seconds, **parts, "total": edge.seconds + sum(parts.values()), "factors": factors}

    def cost(self, edge, scenario="evening", known_edges=frozenset(), *, night_factor=None):
        """Expose the model's scalar to the shortest-path engine."""
        return self.breakdown(edge, scenario, known_edges, night_factor=night_factor)["total"]

    def to_dict(self):
        """Persist each physical record once instead of duplicating reverse edges."""
        unique, identifiers, references = [], {}, {}
        for edge_id, record in self.records.items():
            identity = id(record)
            if identity not in identifiers:
                identifiers[identity] = len(unique)
                unique.append(record)
            references[edge_id] = identifiers[identity]
        return {"as_of": self.as_of.isoformat(), "records": unique, "references": references,
                "layers": self.layers, "audit": self.audit, "model": MODEL}

    @classmethod
    def from_dict(cls, data):
        """Restore prepared evidence without recomputing source associations per request."""
        instance = cls.__new__(cls)
        instance.as_of = date.fromisoformat(data["as_of"])
        instance.records = {key: data["records"][index] for key, index in data["references"].items()}
        instance.layers, instance.audit = data["layers"], data["audit"]
        return instance
