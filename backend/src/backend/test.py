from backend.tools_functions import input_address, closest_skyddsrum, skyddsrum_address


def test_get_address(address, d_meter = 5000):
    lat_a, lon_a = input_address(address)
    if lat_a is None:
        return f"Can't find address: {address}"

    lat_c, lon_c, address = closest_skyddsrum(lat_a, lon_a, d_meter)
    if lat_c is None:
                return f"Can't find skyddsrum within {d_meter} m, expand search area"
    return f"{address}, {skyddsrum_address(lat_c, lon_c)}"


if __name__ == "__main__":
    result = test_get_address("Drottninggatan 1, Stockholm", 10)
    print(result)