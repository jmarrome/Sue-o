from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from database import Base

class SolicitudCreditoDB(Base):
    __tablename__ = "solicitudes_credito"

    id = Column(Integer, primary_key=True, index=True)
    cedula = Column(String, index=True)
    score = Column(Integer)
    resultado = Column(String)
    cupo = Column(Integer, nullable=True)
    fecha_solicitud = Column(DateTime(timezone=True), server_default=func.now())