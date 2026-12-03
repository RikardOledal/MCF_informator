from backend.tools_functions import input_address, calculate_bbox, get_mcf_data, haversine

lat, lon = input_address("Drottninggatan 1, Stockholm")
print("Start:", lat, lon, f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=18/{lat}/{lon}")

data = get_mcf_data(calculate_bbox(lon=lon, lat=lat, d_meter=1000))
print("matched/returned:", data.get("numberMatched"), data.get("numberReturned"))
print("skyddsrum efter filter:", len(data["features"]))

rows = []
for f in data["features"]:
    lon_s, lat_s = f["geometry"]["coordinates"][0][:2]
    rows.append((round(haversine(lat, lon, lat_s, lon_s)), f["properties"].get("additionallocationdescription"), lat_s, lon_s))

for d, name, la, lo in sorted(rows)[:5]:
    print(d, "m", name, f"https://www.openstreetmap.org/?mlat={la}&mlon={lo}#map=18/{la}/{lo}")