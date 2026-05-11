from sqlalchemy import Column, String, Float, DateTime, JSON
from database import Base
from pydantic import BaseModel
from datetime import datetime

class FacturaDB(Base):
    __tablename__ = "facturas"

    id = Column(String, primary_key=True, index=True)
    pedido_id = Column(String, index=True)
    cliente_id = Column(String, index=True)
    total = Column(Float)
    fecha_emision = Column(DateTime, default=datetime.now)
    detalles = Column(JSON)

class Factura(BaseModel):
    id: str
    pedido_id: str
    cliente_id: str
    total: float
    fecha_emision: datetime

    class Config:
        orm_mode = True
