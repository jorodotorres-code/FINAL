const express = require('express');
const http = require('http');
const { Server } = require('socket.io');
const cors = require('cors');

const app = express();
app.use(cors());

const server = http.createServer(app);
const io = new Server(server, {
  cors: {
    origin: "*",
    methods: ["GET", "POST"]
  }
});

app.get('/', (req, res) => {
  res.json({ mensaje: 'Servicio de Tracking (Node.js) Activo', status: 'WebSockets Listos' });
});

io.on('connection', (socket) => {
  console.log(`[+] Nuevo cliente conectado: ${socket.id}`);

  // 1. Unirse a la sala del pedido
  // Tanto el cliente como el repartidor deben emitir este evento al conectarse
  socket.on('join_pedido', (pedidoId) => {
    socket.join(`pedido_${pedidoId}`);
    console.log(`[*] Socket ${socket.id} se unió al tracking del pedido_${pedidoId}`);
  });

  // 2. Repartidor envía actualización de ubicación
  // El repartidor (Flutter App) emite este evento periódicamente
  socket.on('update_location', (data) => {
    const { pedidoId, lat, lng } = data;

    if (pedidoId && lat !== undefined && lng !== undefined) {
      // Opcional: imprimir en consola para debug
      // console.log(`[Ubicación] Pedido ${pedidoId} -> Lat: ${lat}, Lng: ${lng}`);

      // 3. Reenviar al cliente
      // Emite el evento a todos los sockets unidos a esa sala, excluyendo al emisor
      socket.to(`pedido_${pedidoId}`).emit('location_updated', {
        pedidoId,
        lat,
        lng,
        timestamp: new Date().toISOString()
      });
    }
  });

  socket.on('disconnect', () => {
    console.log(`[-] Cliente desconectado: ${socket.id}`);
  });
});

const PORT = process.env.PORT || 8040;

server.listen(PORT, () => {
  console.log(`🚀 Servicio de Tracking escuchando en el puerto ${PORT}`);
});
