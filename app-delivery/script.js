const API_PEDIDOS = 'http://127.0.0.1:8010/pedidos';
const IO_TRACKING = 'http://127.0.0.1:8040';

// Coordenadas Iniciales (Loja, Ecuador)
let currentLat = -3.99313;
let currentLng = -79.20422;

let currentPedidoId = null;
let isSimulating = false;
let simulationInterval = null;
let marker = null;

// --- CONFIGURACIÓN DEL MAPA ---
const map = L.map('map').setView([currentLat, currentLng], 14);

L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; OpenStreetMap',
    subdomains: 'abcd',
    maxZoom: 20
}).addTo(map);

const deliveryIcon = L.divIcon({
    html: '🏍️',
    className: '',
    iconSize: [30, 30],
    iconAnchor: [15, 15]
});

// Colocar marcador inicial
marker = L.marker([currentLat, currentLng], {icon: deliveryIcon}).addTo(map);

// --- CONEXIÓN SOCKET.IO ---
const socket = io(IO_TRACKING);

// --- FUNCIONES PRINCIPALES ---

function enlazarPedido() {
    const inputId = document.getElementById('pedidoIdInput').value.trim();
    if (!inputId) {
        alert("Por favor ingresa un ID de Pedido.");
        return;
    }

    currentPedidoId = inputId;
    
    // Unirse a la sala de Socket.io
    socket.emit('join_pedido', currentPedidoId);
    
    // Actualizar UI
    document.getElementById('statusText').innerText = `Enlazado al Pedido: ${currentPedidoId}`;
    document.getElementById('btnSimulate').disabled = false;
    document.getElementById('btnEnCurso').disabled = false;
    document.getElementById('btnEntregado').disabled = false;
    
    // Enviar ubicación inicial
    sendLocationUpdate();
}

async function cambiarEstado(nuevoEstado) {
    if (!currentPedidoId) return;

    try {
        const response = await fetch(`${API_PEDIDOS}/${currentPedidoId}/estado`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ estado: nuevoEstado })
        });

        if (response.ok) {
            document.getElementById('statusText').innerText = `Estado: ${nuevoEstado} (Pedido: ${currentPedidoId})`;
            
            // Si está entregado, parar la simulación automáticamente
            if (nuevoEstado === 'Entregado') {
                stopSimulation();
                document.getElementById('btnSimulate').disabled = true;
            }
        } else {
            const err = await response.json();
            alert("Error al cambiar estado: " + err.detail);
        }
    } catch (error) {
        console.error("Error:", error);
        alert("Error de conexión con pedido-service");
    }
}

function toggleSimulation() {
    if (isSimulating) {
        stopSimulation();
    } else {
        startSimulation();
    }
}

function startSimulation() {
    isSimulating = true;
    document.getElementById('btnSimulate').innerText = 'Detener Simulación';
    document.getElementById('btnSimulate').classList.replace('btn-secondary', 'btn-success');
    
    // Mover aleatoriamente cada 2 segundos
    simulationInterval = setInterval(() => {
        // Incremento aleatorio entre -0.0005 y 0.0005 (Aprox 50 metros)
        const latChange = (Math.random() - 0.5) * 0.001;
        const lngChange = (Math.random() - 0.5) * 0.001;
        
        currentLat += latChange;
        currentLng += lngChange;
        
        // Actualizar marcador y mapa
        marker.setLatLng([currentLat, currentLng]);
        map.panTo([currentLat, currentLng]);
        
        // Enviar vía socket
        sendLocationUpdate();
    }, 2000);
}

function stopSimulation() {
    isSimulating = false;
    clearInterval(simulationInterval);
    document.getElementById('btnSimulate').innerText = 'Iniciar Simulación de Movimiento';
    document.getElementById('btnSimulate').classList.replace('btn-success', 'btn-secondary');
}

function sendLocationUpdate() {
    if (currentPedidoId && socket.connected) {
        socket.emit('update_location', {
            pedidoId: currentPedidoId,
            lat: currentLat,
            lng: currentLng
        });
    }
}
