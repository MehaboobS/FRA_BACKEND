import geopandas as gpd
import json
import time
import numpy as np
from google.oauth2 import service_account
import ee
from .routes import model_prediction, scheme_recommand
from requests.exceptions import ConnectionError

def get_land_indices(district_name: str, max_retries=3):
    # Authenticate & initialize Earth Engine
    credentials = service_account.Credentials.from_service_account_file(
        r"C:\Users\Mehaboob\OneDrive\Desktop\FRA_PROJECT\FRA\ee-sameernaseema175-de44c6cc4282.json",
        scopes=["https://www.googleapis.com/auth/earthengine"]
    )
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

    # Use harmonized Sentinel-2 collection
    # You can pick TOA or SR depending on your preference
    col = ee.ImageCollection("COPERNICUS/S2_HARMONIZED") \
        .filterDate("2022-01-01", "2022-12-31") \
        .filterBounds(polygon) \
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 10))

    # Cloud mask function (QA60 band)
    def mask_s2_harmonized(image):
        qa = image.select("QA60")
        # bits 10 = opaque clouds, 11 = cirrus
        cloud_bit = 1 << 10
        cirrus_bit = 1 << 11
        mask = qa.bitwiseAnd(cloud_bit).eq(0).And(qa.bitwiseAnd(cirrus_bit).eq(0))
        # scale reflectance if needed: harmonized is in same TOA scale as original, so dividing by 10000
        return image.updateMask(mask).divide(10000)

    col = col.map(mask_s2_harmonized)

    # Create a composite (median)
    image = col.median().clip(polygon)

    # Compute indices as additional bands
    ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")
    ndwi = image.normalizedDifference(["B3", "B8"]).rename("NDWI")
    L = 0.5
    savi = image.expression(
        "((NIR - RED) * (1 + L)) / (NIR + RED + L)",
        {"NIR": image.select("B8"), "RED": image.select("B4"), "L": ee.Number(L)}
    ).rename("SAVI")
    bsi = image.normalizedDifference(["B11", "B4"]).rename("BSI")

    # Combine bands + indices
    image2 = image.addBands([ndvi, ndwi, savi, bsi])

    # Define band list (matching your model feature order)
    band_list = ["B1", "B2", "B3", "B4", "B5", "B6", "B7",
                 "B8", "B8A", "B9", "B11", "B12",
                 "NDVI", "NDWI", "BSI"]  # note: you dropped SAVI from features?

    # Single reduceRegion call to fetch all means
    region_dict = image2.select(band_list).reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=polygon,
        scale=100,
        maxPixels=1e9,
        bestEffort=True
    )

    def get_info_with_retry(computation, max_attempts=3):
        for attempt in range(max_attempts):
            try:
                return computation.getInfo()
            except Exception as e:
                if attempt < max_attempts - 1:
                    print(f"getInfo() failed, retry {attempt + 1}/{max_attempts}")
                    time.sleep(3)
                else:
                    raise

    stats = get_info_with_retry(region_dict)
    # Stats now has e.g. {"B1": 0.1234, ..., "NDVI": 0.5678, ...}

    # Clean up and round values
    scaled = {k: round(v, 4) for k, v in stats.items() if v is not None}
    # Extract separately indices for convenience
    indices = {
        "NDVI": scaled.get("NDVI"),
        "NDWI": scaled.get("NDWI"),
        "BSI": scaled.get("BSI"),
        # you can also include "SAVI" if you added it
    }
    # Bands portion
    bands_only = {k: scaled.get(k) for k in band_list if k in scaled}

    result = {
        "Bands": bands_only,
        "Indices": indices
    }

    # Prepare input for model
    X_new = convert_to_model_input(result)
    model_response = model_prediction.get_prediction_model(X_new)

    response = {
        "class": int(model_response["class"].item() if hasattr(model_response["class"], "item") else model_response["class"]),
        "probability_class": model_response["probability_class"].tolist()
    }

    final_response = scheme_recommand.recommend_multiple_schemes(response, result['Indices'])
    return final_response


def convert_to_model_input(data):
    feature_order = [
        "B1", "B2", "B3", "B4", "B5", "B6", "B7",
        "B8", "B8A", "B9", "B11", "B12",
        "NDVI", "NDWI", "BSI"
    ]
    combined = {**data["Bands"], **data["Indices"]}
    X_values = [combined.get(key, 0.0) for key in feature_order]
    return np.array([X_values])
