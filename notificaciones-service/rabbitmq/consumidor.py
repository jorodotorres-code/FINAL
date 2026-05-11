import aio_pika
import json
import asyncio
from manager import ConnectionManager
import os

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost/")

async def iniciar_consumidor(manager: ConnectionManager):
    """
    Se conecta a RabbitMQ y escucha el exchange 'pedidos_broadcast'.
    """
    try:
        connection = await aio_pika.connect_robust(RABBITMQ_URL)
        async with connection:
            # Abrir canal
            channel = await connection.channel()
            
            # Declarar el exchange (debe coincidir con el del publicador)
            exchange = await channel.declare_exchange(
                "pedidos_broadcast", 
                aio_pika.ExchangeType.FANOUT
            )
            
            # Declarar una cola temporal exclusiva para este servicio
            queue = await channel.declare_queue(exclusive=True)
            
            # Unir la cola al exchange
            await queue.bind(exchange)
            
            print(" [*] Esperando notificaciones en RabbitMQ... Para salir presiona CTRL+C")
            
            # Empezar a consumir
            async with queue.iterator() as queue_iter:
                async for message in queue_iter:
                    async with message.process():
                        payload = json.loads(message.body.decode())
                        print(f" [v] Recibido de RabbitMQ: {payload.get('evento')}")
                        
                        # Retransmitir a todos los WebSockets conectados
                        await manager.broadcast(payload)
                        
    except Exception as e:
        print(f" [!] Error en el consumidor de RabbitMQ: {e}")
        # Reintentar conexión después de un tiempo
        await asyncio.sleep(5)
        await iniciar_consumidor(manager)
