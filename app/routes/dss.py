# main.py
from operator import ge
from fastapi import Depends, FastAPI, HTTPException, APIRouter, Query
from pydantic import BaseModel
from typing import Optional, Any, Dict,List
import ee
import json
from dotenv import load_dotenv
from requests import Session
from shapely.geometry import shape, mapping
from datetime import datetime, timedelta

from .. import gee_utils,schemas,models,database
import test
from . import model_prediction
import traceback
import os
from dotenv import load_dotenv

router = APIRouter()






@router.get("/dss")
def get_dss(district_name: str = Query(..., description="Name of the district")):
    """
    DSS data endpoint that retrieves recommended schemes and indices for a district.
    Accepts GET request with query parameter ?district_name=<name>
    """
    try:
        response = gee_utils.get_land_indices(district_name)

        # If Recommended_Schemes key is missing, add defaults
        if "Recommended_Schemes" not in response:
            response["Recommended_Schemes"] = [
                "PM-KISAN",
                "Jal Jeevan Mission",
                "MGNREGA"
            ]

        return response

    except Exception as e:
        import traceback
        traceback.print_exc()
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail="Error retrieving DSS data")

@router.get('/get_beneficiaries_by_district', response_model=List[schemas.BeneficiarySchema])
def get_beneficiaries_by_district(district_name: str, db: Session = Depends(database.get_db)):
    """
    Retrieve beneficiaries by district name.
    """
    try:
        beneficiaries = db.query(models.Beneficiary).filter(models.Beneficiary.district == district_name).all()
        return beneficiaries
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Error retrieving beneficiaries")