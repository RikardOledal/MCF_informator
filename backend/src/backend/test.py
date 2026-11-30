from backend.tools_functions import input_address, closest_skyddsrum, skyddsrum_address


def test_get_address(address):
    lat_a, lon_a = input_address(address)
    if lat_a is None:
        return f"Can't find address: {address}"

    lat_c, lon_c, address = closest_skyddsrum(lat_a, lon_a, d_meter=5000)
    return f"{address}, {skyddsrum_address(lat_c, lon_c)}"


if __name__ == "__main__":
    result = test_get_address("Voxnavägen 8, Bollnäs")
    print(result)