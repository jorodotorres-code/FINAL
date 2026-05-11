from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from manager import ConnectionManager
from rabbitmq.consumidor import iniciar_consumidor
import asyncio
import uvicorn

app = FastAPI(title="Servicio de Notificaciones", description="API con WebSockets para notificaciones en tiempo real")

manager = ConnectionManager()

@app.on_event("startup")
async def startup_event():
    # Iniciar el consumidor de RabbitMQ como una tarea de fondo
    asyncio.create_task(iniciar_consumidor(manager))

@app.get("/")
async def root():
    return {"mensaje": "Servicio de Notificaciones activo", "status": "WebSockets listos"}

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket)
    try:
        while True:
            # Mantener la conexión abierta y esperar mensajes del cliente (opcional)
            data = await websocket.receive_text()
            # Si el cliente envía algo, podemos ignorarlo o procesarlo
            print(f" [m] Mensaje de cliente {client_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        print(f" [x] Cliente {client_id} desconectado")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8020)
