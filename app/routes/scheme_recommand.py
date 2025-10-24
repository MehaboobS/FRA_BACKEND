def recommend_multiple_schemes(prediction, indices):
    ndvi = indices.get("NDVI", 0)
    ndwi = indices.get("NDWI", 0)
    savi = indices.get("SAVI", 0)
    bsi = indices.get("BSI", 0)
    land_class = prediction['class']

    schemes = []

    # Water scarcity
    if ndwi < 0 or land_class == 6:
        schemes += [
            "Jal Jeevan Mission",
            "Jal Shakti Abhiyan",
            "Watershed Development Programme"
        ]

    # Agricultural productivity
    if ndvi > 0.5:
        schemes += [
            "PM-KISAN",
            "PM Fasal Bima Yojana"
        ]

    # Degraded or barren lands
    if ndvi < 0.2 and bsi > 0.3:
        schemes += [
            "MGNREGA (Land Development)",
            "Soil Health Card Mission",
            "Integrated Watershed Management Programme"
        ]

    # Tribal or semi-arid areas
    if savi < 0.3 and ndwi < 0:
        schemes += [
            "DAJGUA Tribal Livelihood Scheme",
            "Van Dhan Yojana",
            "TRIFED Market Linkage"
        ]

    # Forest zones
    if land_class == 3:
        schemes += [
            "CAMPA Reforestation Fund",
            "Forest Rights Implementation",
            "Eco-Restoration Programme"
        ]

    # Coastal zones
    if land_class == 7:
        schemes += [
            "Matsya Sampada Yojana",
            "Blue Economy Mission"
        ]

    # Flood-prone areas
    if land_class == 5:
        schemes += [
            "Flood Control Programme",
            "Disaster Relief and NDMA Resilience Plan"
        ]

    # Urban or semi-urban zones
    if land_class == 4:
        schemes += [
            "PM Awas Yojana (Urban)",
            "Smart City Mission"
        ]

    # Moderate vegetation (transitional)
    if 0.3 <= ndvi <= 0.5:
        schemes += [
            "Integrated Rural Development Programme",
            "PM Gramin Sadak Yojana"
        ]

    # Remove duplicates
    schemes = list(set(schemes))

    return {
        "Recommended_Schemes": schemes,
        "NDVI": ndvi,
        "NDWI": ndwi,
        "BSI": bsi,
        "Predicted_Class": land_class,
        "Probabilities": prediction['probability_class']
    }
