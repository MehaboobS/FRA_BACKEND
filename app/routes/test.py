# test.py
import geopandas as gpd
from fastapi import HTTPException

def get_district_polygon(district_name: str, geojson_path: str = "FRA/app/routes/ODISHA_DISTRICTS.geojson"):
    """
    Returns shapely geometry (Polygon or MultiPolygon) for a district.
    Raises HTTPException if not found or file missing.
    """
    try:
        gdf = gpd.read_file(geojson_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not read GeoJSON at {geojson_path}: {str(e)}")

    # Try common column names for the district name, fallback to first text column
    possible_name_cols = ['dtname', 'DISTRICT', 'District', 'district', 'name']
    found_col = None
    for col in possible_name_cols:
        if col in gdf.columns:
            found_col = col
            break

    if found_col is None:
        # try to find a text column
        for col in gdf.columns:
            if gdf[col].dtype == object:
                found_col = col
                break

    if found_col is None:
        raise HTTPException(status_code=500, detail="Could not determine district name column in GeoJSON.")

    # Case-insensitive match
    mask = gdf[found_col].astype(str).str.lower() == district_name.strip().lower()
    matched = gdf[mask]
    if matched.empty:
        raise HTTPException(status_code=404, detail=f"District '{district_name}' not found in GeoJSON (checked column '{found_col}').")

    geom = matched.iloc[0].geometry
    return geom
