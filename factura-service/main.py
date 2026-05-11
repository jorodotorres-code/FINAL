from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from rabbitmq.consumidor import iniciar_consumidor
from database import get_db, engine, Base
from models.factura import FacturaDB, Factura
from sqlalchemy.orm import Session
from typing import List
import asyncio
import uvicorn

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Facturación", description="API para consultar facturas generadas")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    # Iniciar el consumidor de RabbitMQ como tarea de fondo
    asyncio.create_task(iniciar_consumidor())

@app.get("/")
async def root():
    return {"mensaje": "Servicio de Facturación activo"}

@app.get("/facturas", response_model=List[Factura])
async def listar_facturas(db: Session = Depends(get_db)):
    """Obtiene el listado de todas las facturas generadas"""
    return db.query(FacturaDB).all()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8030)
