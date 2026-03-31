import rasterio
import requests
from pyproj import Transformer

def extract_geo_info(image_path):
    with rasterio.open(image_path) as src:

        # ✅ get center pixel
        row = src.height // 2
        col = src.width // 2

        x, y = src.xy(row, col)

        # ✅ convert to lat/lon if needed
        if src.crs and src.crs.to_string() != "EPSG:4326":
            transformer = Transformer.from_crs(src.crs, "EPSG:4326", always_xy=True)
            lon, lat = transformer.transform(x, y)
        else:
            lon, lat = x, y

    # ✅ reverse geocoding
    url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
    headers = {"User-Agent": "satellite-app"}

    try:
        response = requests.get(url, headers=headers)
        data = response.json()
        location = data.get("display_name", "Unknown location")
    except:
        location = "Location not found"

    return lat, lon, location

def get_bounds(path):
    import rasterio

    with rasterio.open(path) as src:
        bounds = src.bounds

    return bounds