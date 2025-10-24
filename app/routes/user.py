from fastapi import FastAPI, File, UploadFile, Depends, Form,HTTPException, status,APIRouter
from pdf2image import convert_from_bytes
import pytesseract
import shutil

import os
from geoalchemy2.shape import to_shape
import json
from starlette.responses import JSONResponse
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from shapely.geometry import mapping
from shapely import wkt  # NEW: to convert shapely geometry to WKT

from .. import utils, database, models,schemas,auth

router=APIRouter()







@router.get("/sample_data")
def get_sample_data():
    sample = {
        "village_name": "Dimiripatana",
        "taluk_name": "Nayagarh",
        "district_name": "Nayagarh",
        "state_name": "Odisha",
        "file_info": "Upload a PDF file containing beneficiary details."
    }
    return sample






# ✅ Register User
@router.post("/register", response_model=schemas.UserOut)
def register_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    if user.password != user.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    print("Registering user:", user.email)
    # Check if email already exists
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
   
    new_user = models.User(
        full_name=user.full_name,
        email=user.email,
        mobile_number=user.mobile_number,
        role=user.role,
        district=user.district,
        hashed_password=auth.hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# ✅ Login User
@router.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user or not auth.verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token = auth.create_access_token({"sub": db_user.email})
    return {"access_token": access_token, "token_type": "bearer"}