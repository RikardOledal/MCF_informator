from backend.tools_functions import (
    closest_skyddsrum,
    input_address,
    search_address,
    skyddsrum_address,
)


def test_get_address(address, d_meter=1000):
    start = input_address(address)
    if start is None:
        return f"Can't find address: {address}"

    lat_a, lon_a, searched_from, exact = start
    note = "" if exact else " (only the street was found, not the exact address)"

    shelter = closest_skyddsrum(lat_a, lon_a, d_meter)
    if shelter is None:
        return f"Can't find skyddsrum within {d_meter} m of {searched_from}, expand search area"

    lat_c, lon_c, description, distance_m = shelter
    return (
        f"Searched from: {searched_from}{note}\n"
        f"Closest skyddsrum: {skyddsrum_address(lat_c, lon_c)} ({description}), {distance_m} m away"
    )


if __name__ == "__main__":
    for _ in range(2):  # second run should come from the cache
        print(test_get_address("Sveavägen 44, Stockholm"))
    print(search_address.cache_info())
