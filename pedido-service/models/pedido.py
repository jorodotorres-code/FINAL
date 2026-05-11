from sqlalchemy import Column, String, Float, DateTime, JSON, Enum as SQLEnum
from database import Base
from pydantic import BaseModel
from enum import Enum
from typing import List, Optional
from datetime import datetime
import uuid

class EstadoPedido(str, Enum):
    GENERADO = "Generado"
    EN_CURSO = "En curso"
    ENTREGADO = "Entregado"

# Modelo de Base de Datos (SQLAlchemy)
class PedidoDB(Base):
    __tablename__ = "pedidos"

    id = Column(String, primary_key=True, index=True)
    cliente_id = Column(String, index=True)
    total = Column(Float)
    estado = Column(SQLEnum(EstadoPedido), default=EstadoPedido.GENERADO)
    fecha_creacion = Column(DateTime, default=datetime.now)
    items = Column(JSON)

# Modelos de Pydantic para API
class ItemPedido(BaseModel):
    nombre: str
    cantidad: int
    precio: float

class Pedido(BaseModel):
    id: str
    cliente_id: str
    items: List[ItemPedido]
    total: float
    estado: EstadoPedido
    fecha_creacion: datetime

    class Config:
        orm_mode = True

class PedidoCreate(BaseModel):
    cliente_id: str
    items: List[ItemPedido]

class PedidoUpdateEstado(BaseModel):
    estado: EstadoPedido
