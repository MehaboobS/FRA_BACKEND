from sqlalchemy import Column, String,Integer,Enum
from sqlalchemy.dialects.postgresql import UUID
from geoalchemy2 import Geometry
import uuid
import enum
from .database import Base



class RoleEnum(enum.Enum):
    FRAOfficer = "FRAOfficer"
    DistrictOfficer = "DistrictOfficer"
    StateOfficer = "StateOfficer"


class Beneficiary(Base):
    __tablename__ = "fra_beneficiaries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String)
    plot_id = Column(String)
    area_allocated = Column(String)
    contact = Column(String)
    village = Column(String)
    taluk = Column(String)
    district = Column(String)
    state = Column(String)
    geom = Column(Geometry(geometry_type="POLYGON", srid=4326))


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    mobile_number = Column(String, nullable=False)
    role = Column(Enum(RoleEnum), nullable=False)
    district = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)