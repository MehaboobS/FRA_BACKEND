from fastapi import FastAPI, File, UploadFile, Depends, Form,HTTPException, status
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
from .routes import fra,user,dss
from shapely import wkt  # NEW: to convert shapely geometry to WKT

from . import utils, database, models,schemas,auth

database.Base.metadata.create_all(bind=database.engine)

app = FastAPI()
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# allowing CORS for all origins (for testing purposes)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allows requests from any domain
    allow_credentials=True,
    allow_methods=["*"],  # allows all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # allows all headers
)

app.include_router(fra.router, tags=["FRA"])
app.include_router(user.router, tags=["User"])
app.include_router(dss.router, tags=["DSS"])

