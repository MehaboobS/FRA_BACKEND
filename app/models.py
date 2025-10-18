from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import UUID
from geoalchemy2 import Geometry
import uuid

from .database import Base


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
