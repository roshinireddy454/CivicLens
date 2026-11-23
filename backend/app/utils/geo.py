import math

EARTH_RADIUS_METERS = 6_371_000
METERS_PER_DEGREE_LATITUDE = 111_320


def haversine_distance_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_METERS * c


def bounding_box(lat: float, lon: float, radius_meters: float) -> tuple[float, float, float, float]:
    """Rough lat/long bounding box for a cheap SQL pre-filter before exact haversine scoring."""
    lat_delta = radius_meters / METERS_PER_DEGREE_LATITUDE
    lon_delta = radius_meters / (METERS_PER_DEGREE_LATITUDE * math.cos(math.radians(lat)) or 1e-9)
    return lat - lat_delta, lat + lat_delta, lon - lon_delta, lon + lon_delta
