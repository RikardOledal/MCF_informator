import httpx, math, time


HEADERS = {
    "User-Agent": "EDA-skyddsrum/0.1 ((https://github.com/RikardOledal/MCF_informator)"
}
GEO_URL = "https://nominatim.openstreetmap.org"


"""
Function for user input: address -> lat & lon
"""

# took help form LLM with function
_last_call = 0.0
def _wait_for_nominatim():
    global _last_call
    wait = 1.1 - (time.monotonic() - _last_call)
    if wait > 0:
        time.sleep(wait)
    _last_call = time.monotonic()


"""
Function for user input: address -> lat & lon
"""


# connection to API
def search_address(address):
    _wait_for_nominatim()
    response = httpx.get(
        f"{GEO_URL}/search",
        params={"q": address, "format": "json", "limit": 1},
        headers=HEADERS,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


# use address from user and get lat, lon for MCF API
def input_address(address):
    data = search_address(address)

    if not data:  # empty list
        return None, None

    lat = data[0]["lat"]
    lon = data[0]["lon"]
    return float(lat), float(lon)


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
        "https://inspire.mcf.se/geoserver/skyddsrum/ogc/features/v1/collections/US_civilProtectionSite/items",  # use /items to get the data
        params={
            "f": "json",
            "bbox": ",".join(
                map(str, bbox)
            ),  # [a,b,c,d] -> "a,b,c,d" (to give a str til the API)
        },
    )
    data = bbox_get.json()

    # only include skyddsrum
    data["features"] = [
        f
        for f in data.get("features", [])
        if f["properties"].get("statustype") == "Skyddsrum"
    ]
    bbox_get.raise_for_status()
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

    
    # return closest skyddsrum from input coordinates
    result.sort(key=lambda x: x["distance_m"])
    closest = result[:1]

    # If no skyddsrum in search area
    if not closest:
        return None, None, None
    
    closest_lat = closest[0]["lat"]
    closest_lon = closest[0]["lon"]
    closest_add = closest[0]["address"]

    return closest_lat, closest_lon, closest_add


"""
Function for getting the skyddsrum address: lat & lon -> address
Get address from MCF function above
"""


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


# use lat and lon to get address, later take in MCF function result
def skyddsrum_address(lat, lon):
    data_reverse = search_coords(lat, lon)

    addr = data_reverse["address"]
    city = (
        addr.get("suburb")
        or addr.get("city")
        or addr.get("town")
        or addr.get("municipality", "")
    )

    return city
