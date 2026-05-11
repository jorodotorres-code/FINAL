from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db, engine, Base
from models.pedido import PedidoDB, Pedido, PedidoCreate, PedidoUpdateEstado, EstadoPedido
from rabbitmq.publicador import publicar_evento
from typing import List
import uuid
from datetime import datetime

# Crear tablas en el inicio (para SQLite es simple)
Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/pedidos", tags=["pedidos"])

@router.post("/", response_model=Pedido)
async def crear_pedido(pedido_data: PedidoCreate, db: Session = Depends(get_db)):
    total = sum(item.cantidad * item.precio for item in pedido_data.items)
    
    # Convertir items a formato dict para JSON de SQLAlchemy
    items_dict = [item.dict() for item in pedido_data.items]
    
    nuevo_pedido = PedidoDB(
        id=str(uuid.uuid4()),
        cliente_id=pedido_data.cliente_id,
        items=items_dict,
        total=total,
        estado=EstadoPedido.GENERADO,
        fecha_creacion=datetime.now()
    )
    
    db.add(nuevo_pedido)
    db.commit()
    db.refresh(nuevo_pedido)
    
    # Publicar evento de creación
    await publicar_evento({
        "evento": "pedido.creado",
        "pedido_id": nuevo_pedido.id,
        "cliente_id": nuevo_pedido.cliente_id,
        "total": nuevo_pedido.total,
        "estado": nuevo_pedido.estado,
        "items": items_dict,
        "fecha": nuevo_pedido.fecha_creacion.isoformat()
    })
    
    return nuevo_pedido

@router.get("/", response_model=List[Pedido])
async def listar_pedidos(db: Session = Depends(get_db)):
    return db.query(PedidoDB).all()

@router.get("/{pedido_id}", response_model=Pedido)
async def obtener_pedido(pedido_id: str, db: Session = Depends(get_db)):
    pedido = db.query(PedidoDB).filter(PedidoDB.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return pedido

@router.patch("/{pedido_id}/estado", response_model=Pedido)
async def cambiar_estado(pedido_id: str, update_data: PedidoUpdateEstado, db: Session = Depends(get_db)):
    pedido = db.query(PedidoDB).filter(PedidoDB.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    
    pedido.estado = update_data.estado
    db.commit()
    db.refresh(pedido)
    
    # Publicar evento de cambio de estado
    await publicar_evento({
        "evento": "pedido.estado_cambiado",
        "pedido_id": pedido.id,
        "nuevo_estado": pedido.estado,
        "fecha": datetime.now().isoformat()
    })
    
    return pedido
