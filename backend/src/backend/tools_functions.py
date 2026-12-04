import math
import os
import threading
import time
from functools import lru_cache

import httpx

# Nominatim requires a custom User-Agent that identifies the app
HEADERS = {
    "User-Agent": "MCF-informator/0.1 (https://github.com/RikardOledal/MCF_informator)"
}
GEO_URL = "https://nominatim.openstreetmap.org"
GEOCODE_CACHE_SIZE = 1024  # Nominatim usage policy asks us to cache results
MCF_URL = "https://inspire.mcf.se/geoserver/skyddsrum/ogc/features/v1/collections/US_civilProtectionSite/items"


OSM_ATTRIBUTION = "© OpenStreetMap contributors"


def nominatim_enabled() -> bool:
    """
    Kill switch required by the Nominatim usage policy: the service must be possible to turn off
    without a code change. Set NOMINATIM_ENABLED=false in .env and restart to turn it off.
    """
    return os.getenv("NOMINATIM_ENABLED", "true").lower() != "false"


"""
Timeout function to avoid going over rate limit
Max 1 request per second in total for all users (Nominatim usage policy)
"""

# took help form LLM with function
_last_call = 0.0
_rate_lock = threading.Lock()  # tools run in threads, the lock makes concurrent users wait their turn


def _wait_for_nominatim():
    global _last_call
    with _rate_lock:
        wait = 1.1 - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()


"""
Function for user input: address -> lat & lon
"""


# connection to API, only searches in Sweden
# cached so the same address is only looked up once (cache hits skip the rate limit wait)
@lru_cache(maxsize=GEOCODE_CACHE_SIZE)
def search_address(address):
    _wait_for_nominatim()
    response = httpx.get(
        f"{GEO_URL}/search",
        params={
            "q": address,
            "format": "json",
            "limit": 1,
            "countrycodes": "se",
            "addressdetails": 1,
        },
        headers=HEADERS,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


# use address from user and get lat, lon for MCF API
def input_address(address):
    """
    Returns (lat, lon, display_name, exact) or None if the address can't be found.
    exact is False when Nominatim only matched the street (class 'highway'),
    which means the point can be anywhere along the street.
    """
    # normalize so "Sveavägen 44" and " sveavägen 44 " share the same cache entry
    data = search_address(" ".join(address.lower().split()))

    if not data:  # empty list
        return None

    hit = data[0]
    exact = hit.get("class") != "highway"
    return float(hit["lat"]), float(hit["lon"]), hit.get("display_name", address), exact


"""
Function for finding closest skyddsrum: lat & lon -> bbox coordinates -> 
address closest to input lat & lon
Using MCF (Myndigheten för Civilt Försvar) API
"""


# calculate the bbox coords using lat & lon input
def calculate_bbox(lon: float, lat: float, d_meter=5000):
    d_lat = d_meter / 111320
    d_lon = d_meter / (111320 * math.cos(math.radians(lat)))
    return [lon - d_lon, lat - d_lat, lon + d_lon, lat + d_lat]


# connect to MCF input
def get_mcf_data(bbox):
    bbox_get = httpx.get(
        MCF_URL,
        params={
            "f": "json",
            "bbox": ",".join(map(str, bbox)),  # [a,b,c,d] -> "a,b,c,d" (to give a str til the API)
        },
        timeout=10,
    )
    bbox_get.raise_for_status()  # check status before reading json
    data = bbox_get.json()

    # only include skyddsrum
    data["features"] = [
        f
        for f in data.get("features", [])
        if f["properties"].get("statustype") == "Skyddsrum"
    ]
    return data


# haversine: calculate the great-circle distance between two points on a sphere from their latitudes and longitudes
# with regard to the globe beeing slimmer in towards the poles


# help from LLM to understand haversine and how to calculate it
def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def closest_skyddsrum(lat_c, lon_c, d_meter=5000):
    """
    Returns (lat, lon, description, distance_m) for the closest skyddsrum,
    or None if there is no skyddsrum within d_meter.
    """
    bbox = calculate_bbox(lon=lon_c, lat=lat_c, d_meter=d_meter)
    data = get_mcf_data(bbox)

    # get features from API, empty list if empty
    features = data.get("features", [])

    result = []
    # read lon and lat for skyddsrum in bbox area
    for f in features:
        coords = f["geometry"]["coordinates"]
        lon_s, lat_s = coords[0][0], coords[0][1]

        # calculate distance to skyddsrum from input coordinates
        distance = haversine(lat_c, lon_c, lat_s, lon_s)
        result.append(
            {
                "address": f["properties"].get("additionallocationdescription"),
                "lon": lon_s,
                "lat": lat_s,
                "distance_m": round(distance),
            }
        )

    # If no skyddsrum in search area
    if not result:
        return None

    # return closest skyddsrum from input coordinates
    closest = min(result, key=lambda x: x["distance_m"])
    return closest["lat"], closest["lon"], closest["address"], closest["distance_m"]


"""
Function for getting the skyddsrum address: lat & lon -> address
Get address from MCF function above
"""


@lru_cache(maxsize=GEOCODE_CACHE_SIZE)
def search_coords(lat, lon):
    _wait_for_nominatim()
    response = httpx.get(
        f"{GEO_URL}/reverse",
        params={"lat": lat, "lon": lon, "format": "json"},
        headers=HEADERS,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


# use lat and lon to get street address and area for the skyddsrum
def skyddsrum_address(lat, lon):
    data_reverse = search_coords(lat, lon)
    addr = data_reverse.get("address", {})

    street = " ".join(
        part for part in [addr.get("road"), addr.get("house_number")] if part
    )
    area = (
        addr.get("suburb")
        or addr.get("city")
        or addr.get("town")
        or addr.get("municipality", "")
    )

    return ", ".join(part for part in [street, area] if part)