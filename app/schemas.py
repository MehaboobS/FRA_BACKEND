from pydantic import BaseModel, EmailStr, constr,Field
from enum import Enum
from uuid import UUID
# schemas.py

from typing import Optional

class DSSInput(BaseModel):
    district_name: str = Field(..., description="Name of district (e.g., Ganjam)")
    state_name: str = Field(..., description="Name of state (e.g., Odisha)")
    # Optional date: if not provided, default to a Sep-2025 date as requested
    date: Optional[str] = Field(None, description="End date YYYY-MM-DD for 30-day window. Defaults to 2025-09-15")

class RoleEnum(str, Enum):
    FRAOfficer = "FRAOfficer"
    DistrictOfficer = "DistrictOfficer"
    StateOfficer = "StateOfficer"

class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    mobile_number: str
    role: RoleEnum
    district: str
    password: constr(min_length=6)
    confirm_password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):

    full_name: str
    email: EmailStr
    mobile_number: str
    role: RoleEnum
    district: str

    class Config:
        orm_mode = True

class DSSInput(BaseModel):
    district_name: str = Field(..., description="Name of district (e.g., Ganjam)")
    
    # Optional date: if not provided, default to a Sep-2025 date as requested
  



class BeneficiarySchema(BaseModel):
    id:UUID
    name: str
    district: str
    village: str
    plot_id: str
    area_allocated: str

    # Add other fields as needed

    class Config:
        orm_mode = True