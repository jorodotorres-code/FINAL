import aio_pika
import json
import asyncio
import httpx
from database import SessionLocal
from models.factura import FacturaDB
from datetime import datetime
import uuid
import os

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost/")
PEDIDO_SERVICE_URL = os.getenv("PEDIDO_SERVICE_URL", "http://localhost:8010/pedidos")

async def generar_factura(pedido_id: str):
    """Obtiene los detalles del pedido y genera la factura"""
    async with httpx.AsyncClient() as client:
        try:
            # Obtener datos del pedido desde el pedido-service
            response = await client.get(f"{PEDIDO_SERVICE_URL}/{pedido_id}")
            response.raise_for_status()
            pedido_data = response.json()
            
            # Guardar la factura en la base de datos
            db = SessionLocal()
            nueva_factura = FacturaDB(
                id=str(uuid.uuid4()),
                pedido_id=pedido_id,
                cliente_id=pedido_data.get("cliente_id", "Desconocido"),
                total=pedido_data.get("total", 0.0),
                fecha_emision=datetime.now(),
                detalles=pedido_data.get("items", [])
            )
            db.add(nueva_factura)
            db.commit()
            db.refresh(nueva_factura)
            db.close()
            
            print(f" [$$] Factura generada con éxito para el pedido {pedido_id}. Total: ${nueva_factura.total}")
        except httpx.HTTPStatusError as e:
            print(f" [!] Error al obtener detalles del pedido {pedido_id}: {e}")
        except Exception as e:
            print(f" [!] Error inesperado al generar factura: {e}")

async def iniciar_consumidor():
    """
    Se conecta a RabbitMQ y escucha el exchange 'pedidos_broadcast'.
    Solo procesa eventos cuando un pedido cambia a estado 'Entregado'.
    """
    try:
        connection = await aio_pika.connect_robust(RABBITMQ_URL)
        async with connection:
            channel = await connection.channel()
            exchange = await channel.declare_exchange(
                "pedidos_broadcast", 
                aio_pika.ExchangeType.FANOUT
            )
            
            # Cola exclusiva para facturas
            queue = await channel.declare_queue(exclusive=True)
            await queue.bind(exchange)
            
            print(" [*] Servicio de Facturación esperando eventos en RabbitMQ... Para salir presiona CTRL+C")
            
            async with queue.iterator() as queue_iter:
                async for message in queue_iter:
                    async with message.process():
                        payload = json.loads(message.body.decode())
                        
                        evento = payload.get("evento")
                        nuevo_estado = payload.get("nuevo_estado")
                        
                        # Solo generamos factura si el pedido ha sido entregado
                        if evento == "pedido.estado_cambiado" and nuevo_estado == "Entregado":
                            pedido_id = payload.get("pedido_id")
                            print(f" [v] Pedido {pedido_id} marcado como 'Entregado'. Iniciando facturación...")
                            await generar_factura(pedido_id)
                            
    except Exception as e:
        print(f" [!] Error en el consumidor de RabbitMQ (Facturas): {e}")
        # Reintentar conexión después de un tiempo
        await asyncio.sleep(5)
        await iniciar_consumidor()
