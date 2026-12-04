"""Offline solar context for a timed walk, independent of server-local time.

NOAA's Meeus-based solar-position equations provide the geometric sun-centre
elevation. Conventional apparent sunset is -0.833 degrees and civil dusk is
-6 degrees. Twilight preferences interpolate between those boundaries. This
astronomical estimate does not measure clouds, street shade or illumination.

References:
https://gml.noaa.gov/grad/solcalc/calcdetails.html
https://gml.noaa.gov/grad/solcalc/main.js
https://www.weather.gov/fsd/twilight
"""
from datetime import datetime, timedelta, timezone
import math
import re

SUNSET_ELEVATION = -0.833
CIVIL_DUSK_ELEVATION = -6.0


def _utc_instant(value):
    """Normalize strict calendar ISO input without constraining derived arrivals."""
    if value is None:
        return datetime.now(timezone.utc)
    if isinstance(value, str):
        match = re.fullmatch(r"\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:[Zz]|[+-](?P<hours>\d{2}):(?P<minutes>\d{2}))", value, flags=re.ASCII)
        if not match or match["hours"] is not None and (int(match["hours"]) > 23 or int(match["minutes"]) > 59):
            raise ValueError("Departure must be an ISO calendar timestamp with Z or a valid +/-HH:MM offset")
        if value[-1].upper() == "Z":
            value = value[:-1] + "+00:00"
        try:
            value = datetime.fromisoformat(value)
        except ValueError as error:
            raise ValueError("Departure must be an ISO timestamp with a UTC offset") from error
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Departure must include a UTC offset")
    try:
        result = value.astimezone(timezone.utc)
    except OverflowError as error:
        raise ValueError("Departure is outside supported solar years") from error
    return result


def parse_departure(value):
    """Validate departure years and normalize an explicit offset-aware instant.

    A naive timestamp cannot identify an unambiguous instant across time zones
    and DST transitions. Supported departures may finish in the following year.
    """
    result = _utc_instant(value)
    if not 1900 <= result.year <= 2100:
        raise ValueError("Solar context supports departure years 1900 through 2100")
    return result


def solar_elevation(point, instant):
    """Return geometric solar-centre elevation in degrees at actual lon/lat.

    Julian centuries, orbital corrections, obliquity, declination and equation
    of time follow NOAA's published Meeus calculation. Work in UTC throughout.
    Atmospheric refraction is represented by the separate sunset convention,
    never applied twice to this geometric elevation.
    """
    if (not isinstance(point, (list, tuple)) or len(point) != 2
            or any(isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) for value in point)
            or not -180 <= point[0] <= 180 or not -90 <= point[1] <= 90):
        raise ValueError("Solar position requires finite longitude and latitude")
    instant = _utc_instant(instant)
    century = (instant.timestamp() / 86400 + 2440587.5 - 2451545.0) / 36525
    longitude = (280.46646 + century * (36000.76983 + century * 0.0003032)) % 360
    anomaly = math.radians(357.52911 + century * (35999.05029 - 0.0001537 * century))
    eccentricity = 0.016708634 - century * (0.000042037 + 0.0000001267 * century)
    centre = (math.sin(anomaly) * (1.914602 - century * (0.004817 + 0.000014 * century))
              + math.sin(2 * anomaly) * (0.019993 - 0.000101 * century) + math.sin(3 * anomaly) * 0.000289)
    omega = math.radians(125.04 - 1934.136 * century)
    apparent_longitude = math.radians(longitude + centre - 0.00569 - 0.00478 * math.sin(omega))
    obliquity = math.radians(23 + (26 + (21.448 - century * (46.815 + century * (0.00059 - century * 0.001813))) / 60) / 60
                            + 0.00256 * math.cos(omega))
    declination = math.asin(math.sin(obliquity) * math.sin(apparent_longitude))
    y = math.tan(obliquity / 2) ** 2
    mean_longitude = math.radians(longitude)
    equation = 4 * math.degrees(y * math.sin(2 * mean_longitude) - 2 * eccentricity * math.sin(anomaly)
                                + 4 * eccentricity * y * math.sin(anomaly) * math.cos(2 * mean_longitude)
                                - 0.5 * y * y * math.sin(4 * mean_longitude) - 1.25 * eccentricity ** 2 * math.sin(2 * anomaly))
    minutes = instant.hour * 60 + instant.minute + (instant.second + instant.microsecond / 1_000_000) / 60
    hour_angle = math.radians((minutes + equation + 4 * point[0]) % 1440 / 4 - 180)
    latitude = math.radians(point[1])
    cosine = math.sin(latitude) * math.sin(declination) + math.cos(latitude) * math.cos(declination) * math.cos(hour_angle)
    return math.degrees(math.asin(max(-1, min(1, cosine))))


def route_daylight(route, departure):
    """Return the strongest sampled twilight/night factor over a physical walk.

    Every source vertex uses cumulative physical seconds, not preference cost.
    Samples are never interpreted as a measured street-light reading. Existing
    graph subdivision bounds normal sample intervals, reported in the result.
    The caller applies this one factor uniformly to the complete route.
    """
    departure = parse_departure(departure)
    geometry, parts = route["geometry"], route["parts"]
    if not geometry or len(geometry) != len(parts) + 1:
        raise ValueError("Timed route needs one more coordinate than physical parts")
    elapsed, maximum, first, max_step = 0.0, 0.0, None, 0.0
    for index, point in enumerate(geometry):
        if index:
            step = parts[index - 1]["seconds"]
            if isinstance(step, bool) or not isinstance(step, (float, int)) or not math.isfinite(step) or step < 0:
                raise ValueError("Route duration must be finite and nonnegative")
            elapsed += step
            max_step = max(max_step, step)
        instant = departure + timedelta(seconds=elapsed)
        elevation = solar_elevation(point, instant)
        factor = max(0, min(1, (SUNSET_ELEVATION - elevation) / (SUNSET_ELEVATION - CIVIL_DUSK_ELEVATION)))
        maximum = max(maximum, factor)
        if factor > 0 and first is None:
            first = {"utc": instant.isoformat(), "point": point, "sun_elevation_degrees": elevation}
    return {"departure_utc": departure.isoformat(), "arrival_utc": (departure + timedelta(seconds=elapsed)).isoformat(),
            "night_factor": maximum, "phase": {0: "day", 1: "night"}.get(maximum, "twilight"),
            "scope": "whole route", "first_twilight_or_night_sample": first,
            "maximum_sample_interval_seconds": max_step,
            "sunset_elevation_degrees": SUNSET_ELEVATION, "civil_dusk_elevation_degrees": CIVIL_DUSK_ELEVATION,
            "method": "NOAA/Meeus solar position at timed graph vertices; weather, shade and illumination unmeasured"}
