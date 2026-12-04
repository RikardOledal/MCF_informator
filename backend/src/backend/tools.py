from functools import cache

import lancedb

from backend.constants import TABLE_NAME, VECTOR_DATABASE_PATH
from backend.tools_functions import (
    OSM_ATTRIBUTION,
    closest_skyddsrum,
    input_address,
    nominatim_enabled,
    skyddsrum_address,
)

SHELTER_INFO_URL = "https://www.mcf.se/sv/rad-till-privatpersoner/skyddsrum-utrymning-och-varningssystem/bra-att-veta-om-skyddsrum/"
SHELTER_MAP_URL = "https://gisapp.msb.se/apps/kartportal/enkel-karta_skyddsrum/"


def _map_link(lat: float, lon: float) -> str:
    return f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=18/{lat}/{lon}"


@cache
def _get_table():
    """Opens the LanceDB table once and reuses it on later calls."""
    return lancedb.connect(uri=VECTOR_DATABASE_PATH).open_table(TABLE_NAME)


def retrieve_mcf_documents(query: str, k: int = 4) -> str:
    """
    Search MCF's advice for private individuals in Sweden.
    Use this for every question about crisis preparedness, home preparedness (water, food, heat),
    fire safety, warnings (VMA, Hesa Fredrik), shelters in general, Nato and total defence.
    Returns the most relevant text passages with title and source URL.
    """
    results = _get_table().search(query).limit(k).to_list()
    if not results:
        return "No relevant MCF documents found."

    return "\n\n---\n\n".join(
        f"Title: {r['title']}\nURL: {r['url']}\nContent:\n{r['content']}" for r in results
    )


def retrieve_closest_skyddsrum(in_address: str, d_meter: int = 1000) -> str:
    """
    Find the closest public shelter (skyddsrum) to an address in Sweden.
    Use this when the user asks where the nearest shelter is and gives an address or place.
    d_meter is the search radius in meters. If nothing is found, try again with a larger radius.
    Returns the location searched from, the shelter, distance, map links and source URLs.
    Always tell the user which location the search was made from.
    """
    if not nominatim_enabled():
        return (
            "Address search is turned off right now. "
            "Tell the user to use MCF's shelter map instead: "
            f"{SHELTER_MAP_URL}"
        )

    start = input_address(in_address)
    if start is None:
        return f"Can't find address: {in_address}. Ask the user to check the spelling."

    lat_a, lon_a, searched_from, exact = start

    shelter = closest_skyddsrum(lat_a, lon_a, d_meter=d_meter)
    if shelter is None:
        return (
            f"Can't find any skyddsrum within {d_meter} m of {searched_from}. "
            f"Try a larger search radius."
        )

    lat_c, lon_c, description, distance_m = shelter
    street_address = skyddsrum_address(lat_c, lon_c)

    lines = [
        f"Searched from: {searched_from} ({_map_link(lat_a, lon_a)})",
        f"Closest skyddsrum: {street_address} (property: {description}), about {distance_m} m away",
        f"Map link to the shelter: {_map_link(lat_c, lon_c)}",
        f"Sources (add to sources): {SHELTER_INFO_URL} , {SHELTER_MAP_URL}",
        f"Addresses and maps come from OpenStreetMap. End the answer with: "
        f"Adressdata {OSM_ATTRIBUTION}",
    ]
    if not exact:
        lines.insert(
            0,
            "WARNING: The exact address was not found, only the street. The start point may be "
            "far from the user's address."
            "Tell the user this and ask for a nearby address or landmark.",
        )
    return "\n".join(lines)
