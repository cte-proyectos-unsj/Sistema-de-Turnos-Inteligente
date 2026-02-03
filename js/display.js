// ====================================
// DISPLAY MODE - PANTALLA DE ESPERA
// ====================================

let appointments = [];
let currentIndex = 0;

// ====================================
// INICIALIZACIÓN
// ====================================
document.addEventListener('DOMContentLoaded', function() {
    loadAppointments();
    updateClock();
    updateDisplay();
    
    // Actualizar reloj cada segundo
    setInterval(updateClock, 1000);
    
    // Actualizar pantalla cada 10 segundos
    setInterval(updateDisplay, 10000);
    
    // Habilitar/deshabilitar fullscreen con F11
    document.addEventListener('keydown', function(e) {
        if (e.key === 'F11') {
            e.preventDefault();
            toggleFullscreen();
        }
        // ESC para salir
        if (e.key === 'Escape') {
            exitFullscreen();
        }
    });
});

// ====================================
// CARGAR DATOS
// ====================================
function loadAppointments() {
    // Intentar cargar desde localStorage
    const saved = localStorage.getItem('appointments');
    
    if (saved) {
        try {
            appointments = JSON.parse(saved);
        } catch (e) {
            console.error('Error al parsear appointments:', e);
            appointments = getMockData();
        }
    } else {
        appointments = getMockData();
    }
    
    // Filtrar solo turnos pendientes
    appointments = appointments.filter(a => a.status === 'pending');
}

function getMockData() {
    // Datos de ejemplo si no hay localStorage
    return [
        {
            id: 1,
            client: 'Juan Pérez',
            service: 'Corte de Pelo',
            time: '14:30',
            status: 'pending'
        },
        {
            id: 2,
            client: 'María González',
            service: 'Tinte',
            time: '15:00',
            status: 'pending'
        },
        {
            id: 3,
            client: 'Carlos Rodríguez',
            service: 'Corte + Barba',
            time: '15:30',
            status: 'pending'
        },
        {
            id: 4,
            client: 'Ana Martínez',
            service: 'Peinado',
            time: '16:00',
            status: 'pending'
        }
    ];
}

// ====================================
// ACTUALIZAR RELOJ
// ====================================
function updateClock() {
    const now = new Date();
    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');
    const seconds = String(now.getSeconds()).padStart(2, '0');
    
    const clockElement = document.getElementById('clock');
    if (clockElement) {
        clockElement.textContent = hours + ':' + minutes + ':' + seconds;
    }
}

// ====================================
// ACTUALIZAR PANTALLA
// ====================================
function updateDisplay() {
    loadAppointments(); // Recargar datos
    
    if (appointments.length === 0) {
        showEmptyState();
        return;
    }
    
    // Turno actual
    const current = appointments[0];
    const currentNumber = document.getElementById('currentNumber');
    const currentClient = document.getElementById('currentClient');
    const currentService = document.getElementById('currentService');
    
    if (currentNumber) currentNumber.textContent = '#' + current.id;
    if (currentClient) currentClient.textContent = current.client;
    if (currentService) currentService.textContent = '✂️ ' + current.service;
    
    // Próximos turnos
    const nextAppointments = appointments.slice(1, 5); // Mostrar hasta 4 próximos
    const nextListContainer = document.getElementById('nextList');
    
    if (!nextListContainer) return;
    
    if (nextAppointments.length > 0) {
        nextListContainer.innerHTML = nextAppointments.map(function(apt, index) {
            return '<div class="next-item" style="animation-delay: ' + (index * 0.1) + 's">' +
                '<div class="number">#' + apt.id + '</div>' +
                '<div class="name">' + apt.client + '</div>' +
                '<div class="time">⏰ ' + apt.time + '</div>' +
                '</div>';
        }).join('');
    } else {
        nextListContainer.innerHTML = 
            '<div class="empty-state">' +
                '<div class="icon">✅</div>' +
                '<p>No hay más turnos pendientes</p>' +
            '</div>';
    }
}

// ====================================
// ESTADO VACÍO
// ====================================
function showEmptyState() {
    const currentNumber = document.getElementById('currentNumber');
    const currentClient = document.getElementById('currentClient');
    const currentService = document.getElementById('currentService');
    const nextList = document.getElementById('nextList');
    
    if (currentNumber) currentNumber.textContent = '--';
    if (currentClient) currentClient.textContent = 'Sin turnos pendientes';
    if (currentService) currentService.textContent = '';
    
    if (nextList) {
        nextList.innerHTML = 
            '<div class="empty-state">' +
                '<div class="icon">😊</div>' +
                '<p>No hay turnos programados</p>' +
            '</div>';
    }
}

// ====================================
// FULLSCREEN
// ====================================
function toggleFullscreen() {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(function(err) {
            console.log('Error al activar fullscreen:', err);
        });
        document.body.classList.add('fullscreen');
    } else {
        exitFullscreen();
    }
}

function exitFullscreen() {
    if (document.fullscreenElement) {
        document.exitFullscreen();
        document.body.classList.remove('fullscreen');
    }
}

// ====================================
// API SIMULADA (para testing)
// ====================================
function simulateBackendUpdate() {
    // En producción, esto sería una llamada fetch al backend
    // fetch('/api/appointments/pending')
    //     .then(function(response) { return response.json(); })
    //     .then(function(data) {
    //         appointments = data;
    //         updateDisplay();
    //     });
    
    loadAppointments();
    updateDisplay();
}

// Llamar cada 5 segundos para simular sincronización
setInterval(simulateBackendUpdate, 5000);

// ====================================
// CONTROLES DE TECLADO
// ====================================
document.addEventListener('keydown', function(e) {
    switch(e.key) {
        case 'ArrowRight':
        case 'n':
        case 'N':
            // Avanzar al siguiente turno (simular completar)
            nextTurno();
            break;
        case 'ArrowLeft':
        case 'p':
        case 'P':
            // Turno anterior
            previousTurno();
            break;
        case 'r':
        case 'R':
            // Recargar datos
            loadAppointments();
            updateDisplay();
            break;
    }
});

function nextTurno() {
    if (appointments.length > 0) {
        appointments.shift(); // Remover el primero
        updateDisplay();
    }
}

function previousTurno() {
    // Funcionalidad para volver al turno anterior si es necesario
    console.log('Turno anterior (funcionalidad futura)');
}

// ====================================
// EFECTOS VISUALES ADICIONALES
// ====================================
setInterval(function() {
    const currentTurno = document.querySelector('.current-turno');
    if (currentTurno) {
        currentTurno.style.animation = 'none';
        setTimeout(function() {
            currentTurno.style.animation = 'currentPulse 3s infinite ease-in-out';
        }, 10);
    }
}, 5000);

// ====================================
// NOTIFICACIÓN DE SONIDO (opcional)
// ====================================
function playNotificationSound() {
    // Reproducir un sonido cuando cambia el turno
    // const audio = new Audio('/sounds/notification.mp3');
    // audio.play().catch(function(e) { console.log('No se pudo reproducir el sonido'); });
}

// ====================================
// EXPORTAR FUNCIONES GLOBALES
// ====================================
window.updateDisplay = updateDisplay;
window.toggleFullscreen = toggleFullscreen;
window.nextTurno = nextTurno;