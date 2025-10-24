

import requests

# response = requests.get("https://raw.githubusercontent.com/datameet/indian_village_boundaries/master/or/or1.geojson")

# print(response.text.json())

# print(response.status_code )
# print(type(response.text))
# # print(response.text.json())
# extracted_data = response.text[0]
# print(type(extracted_data))
# print(response.text)
# print(extracted_data)
# import geopandas as gpd

# def get_village_polygon(file_path, village_name, taluk_name, district_name, state_name):
#     gdf = gpd.read_file(file_path)

#     filtered = gdf[
#         (gdf["NAME"].str.lower() == village_name.lower()) &
#         (gdf["SUB_DIST"].str.lower() == taluk_name.lower()) &
#         (gdf["DISTRICT"].str.lower() == district_name.lower()) &
#         (gdf["STATE"].str.lower() == state_name.lower())
#     ]

#     if not filtered.empty:
#         return filtered.iloc[0]["geometry"].__geo_interface__  # full GeoJSON geometry
#     else:
#         return {"error": "No match found"}

# # ---- Test case ----
# file_path = "odisha.geojson"
# village = "Dimiripatana"
# taluk = "Nayagarh"
# district = "Nayagarh"
# state = "Odisha"

# polygon_data = get_village_polygon(file_path, village, taluk, district, state)
# print(polygon_data)


import geopandas as gpd
import json
import time
import ee
from google.oauth2 import service_account

def get_land_indices(district_name: str, max_retries=3):
    
    # Authenticate and initialize Earth Engine
    credentials = service_account.Credentials.from_service_account_file(
        r"C:\Users\Mehaboob\OneDrive\Desktop\FRA_PROJECT\FRA\ee-sameernaseema175-de44c6cc4282.json",
        scopes=["https://www.googleapis.com/auth/earthengine"]
    )
    
    # Try to initialize with retries
    for attempt in range(max_retries):
        try:
            ee.Initialize(credentials)
            break
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"Connection attempt {attempt + 1} failed. Retrying in 5 seconds...")
                time.sleep(5)
            else:
                raise ConnectionError(f"Failed to connect to Earth Engine after {max_retries} attempts") from e

    # Load district polygon
    gdf = gpd.read_file(r"C:\Users\Mehaboob\OneDrive\Desktop\FRA_PROJECT\testing\app\ODISHA_DISTRICTS.geojson")
    district = gdf[gdf['dtname'].str.lower() == district_name.lower()]
    if district.empty:
        raise ValueError(f"District '{district_name}' not found in GeoJSON.")
    
    polygon_geojson = json.loads(district.to_json())['features'][0]['geometry']
    polygon = ee.Geometry.Polygon(polygon_geojson['coordinates'])
    polygon = ee.Geometry(polygon, None, False).simplify(500)
    print(polygon_geojson)



get_land_indices("Debagarh")
get_land_indices("Nayagarh")