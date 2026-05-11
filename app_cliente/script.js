// --- CONFIGURACIÓN DE URLS ---
const API_PEDIDOS = 'http://127.0.0.1:8010/pedidos';
const API_FACTURAS = 'http://127.0.0.1:8030/facturas';
const WS_NOTIFICACIONES = 'ws://127.0.0.1:8020/ws/cliente_html';
const IO_TRACKING = 'http://127.0.0.1:8040';

let pedidoIdActual = null;

// --- 1. CONFIGURACIÓN DEL MAPA (Leaflet) ---

const map = L.map('map').setView([-3.99313, -79.20422], 14);

// Estilo oscuro para el mapa
L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
    subdomains: 'abcd',
    maxZoom: 20
}).addTo(map);

// Icono personalizado para el repartidor
const deliveryIcon = L.divIcon({
    html: '🏍️',
    className: '',
    iconSize: [30, 30],
    iconAnchor: [15, 15]
});

let marker = null;

// --- 2. WEBSOCKET NOTIFICACIONES ---
const ws = new WebSocket(WS_NOTIFICACIONES);

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    agregarNotificacion(`Evento: ${data.evento} | Estado: ${data.nuevo_estado || data.estado}`);
};

function agregarNotificacion(texto) {
    const container = document.getElementById('notifications');
    // Eliminar el mensaje de "esperando" si existe
    if (container.children.length === 1 && container.children[0].innerText.includes('Esperando')) {
        container.innerHTML = '';
    }

    const div = document.createElement('div');
    div.className = 'notification-item';
    div.innerText = texto;
    container.prepend(div);
}

// --- 3. SOCKET.IO TRACKING ---
const socket = io(IO_TRACKING);

socket.on('location_updated', (data) => {
    const lat = data.lat;
    const lng = data.lng;

    if (!marker) {
        marker = L.marker([lat, lng], { icon: deliveryIcon }).addTo(map);
    } else {
        marker.setLatLng([lat, lng]);
    }

    // Centrar mapa suavemente
    map.flyTo([lat, lng], 16, { animate: true, duration: 1.5 });
});

// --- 4. FUNCIONES DE LA API ---
async function crearPedido() {
    try {
        const response = await fetch(`${API_PEDIDOS}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                cliente_id: "cliente_html",
                items: [
                    { nombre: "Pizza Margarita", cantidad: 1, precio: 15.0 },
                    { nombre: "Coca Cola", cantidad: 2, precio: 2.5 }
                ]
            })
        });

        if (response.ok) {
            const data = await response.json();
            pedidoIdActual = data.id;

            // Mostrar tarjeta de pedido activo
            document.getElementById('statusCard').classList.add('active');
            document.getElementById('pedidoIdText').innerText = `ID: ${pedidoIdActual}`;

            // Unirse a la sala de Socket.io para recibir tracking
            socket.emit('join_pedido', pedidoIdActual);

            agregarNotificacion(`Pedido Creado Correctamente!`);
        }
    } catch (error) {
        console.error("Error al crear pedido:", error);
        alert("Error al conectar con pedido-service");
    }
}

async function verFacturas() {
    try {
        const response = await fetch(API_FACTURAS);
        if (response.ok) {
            const facturas = await response.json();
            const listContainer = document.getElementById('facturasList');
            listContainer.innerHTML = '';

            if (facturas.length === 0) {
                listContainer.innerHTML = '<p style="color: var(--text-muted);">No hay facturas aún. El pedido debe ser entregado.</p>';
            } else {
                facturas.forEach(f => {
                    listContainer.innerHTML += `
                        <div class="factura-item">
                            <div style="font-size: 0.8rem; color: var(--text-muted);">ID: ${f.id}</div>
                            <div style="font-size: 1.2rem; font-weight: bold; color: var(--accent-color); margin: 0.5rem 0;">Total: $${f.total}</div>
                        </div>
                    `;
                });
            }

            document.getElementById('facturasModal').classList.add('active');
        }
    } catch (error) {
        console.error("Error al ver facturas:", error);
        alert("Error al conectar con factura-service");
    }
}

function cerrarModal() {
    document.getElementById('facturasModal').classList.remove('active');
}
