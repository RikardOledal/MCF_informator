from backend.tools_functions import input_address, closest_skyddsrum, skyddsrum_address


@agent.tool_plain
def retrieve_closest_skyddsrum(in_address: str, d_meter: int = 5000) -> str:
    """Get closest skyddsrum address"""
    lat_a, lon_a = input_address(in_address)
    if lat_a is None:
        return f"Can't find address: {in_address}. Check spelling"
    
    lat_c, lon_c, sky_address = closest_skyddsrum(lat_a, lon_a, d_meter=d_meter)
    if lat_c is None:
            return f"Can't find skyddsrum within {d_meter} m, expand search area"
    return f"{sky_address}, {skyddsrum_address(lat_c, lon_c)}"