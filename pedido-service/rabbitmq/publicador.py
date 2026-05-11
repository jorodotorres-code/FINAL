
import json
import aio_pika 

import os

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost/")


async def publicar_evento(payload: dict):
    # Crea conexión asíncrona robusta
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    # Usa 'async with' para cerrar la conexión automáticamente al terminar
    async with connection:
        # Abre un canal de comunicación
        channel = await connection.channel()
        # Declara el exchange tipo fanout (broadcast)
        exchange = await channel.declare_exchange("pedidos_broadcast", aio_pika.ExchangeType.FANOUT)

        mensaje = aio_pika.Message(body=json.dumps(payload).encode())

        # Publica el mensaje (la routing_key se ignora en fanout)
        await exchange.publish(mensaje, routing_key="")