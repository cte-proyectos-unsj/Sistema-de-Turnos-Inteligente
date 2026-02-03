// ====================================
// SISTEMA DE TURNOS - LÓGICA PRINCIPAL
// ====================================

// Estado Global de la Aplicación
let appointments = [];
let currentView = 'dashboard';
let currentDate = new Date();

// ====================================
// DATOS DE EJEMPLO (Mock Data)
// ====================================
function loadMockData() {
    const today = new Date().toISOString().split('T')[0];
    
    appointments = [
        {
            id: 1,
            client: 'Juan Pérez',
            phone: '+54 9 11 1234-5678',
            service: 'Corte de Pelo',
            time: '09:00',
            date: today,
            status: 'completed',
            notes: ''
        },
        {
            id: 2,
            client: 'María González',
            phone: '+54 9 11 2345-6789',
            service: 'Tinte',
            time: '10:00',
            date: today,
            status: 'completed',
            notes: 'Color rubio ceniza'
        },
        {
            id: 3,
            client: 'Carlos Rodríguez',
            phone: '+54 9 11 3456-7890',
            service: 'Corte + Barba',
            time: '11:30',
            date: today,
            status: 'pending',
            notes: ''
        },
        {
            id: 4,
            client: 'Ana Martínez',
            phone: '+54 9 11 4567-8901',
            service: 'Corte de Pelo',
            time: '13:00',
            date: today,
            status: 'pending',
            notes: ''
        },
        {
            id: 5,
            client: 'Luis Fernández',
            phone: '+54 9 11 5678-9012',
            service: 'Arreglo de Barba',
            time: '14:30',
            date: today,
            status: 'pending',
            notes: ''
        },
        {
            id: 6,
            client: 'Laura Sánchez',
            phone: '+54 9 11 6789-0123',
            service: 'Corte de Pelo',
            time: '15:30',
            date: today,
            status: 'pending',
            notes: 'Primera vez - Cliente nuevo'
        },
        {
            id: 7,
            client: 'Diego López',
            phone: '+54 9 11 7890-1234',
            service: 'Completo',
            time: '16:30',
            date: today,
            status: 'pending',
            notes: ''
        }
    ];
}

// ====================================
// INICIALIZACIÓN
// ====================================
document.addEventListener('DOMContentLoaded', function() {
    loadMockData();
    setDefaultDateTime();
    renderDashboard();
    renderCalendar();
    setupFormHandler();
});

// ====================================
// NAVEGACIÓN ENTRE VISTAS
// ====================================
function showView(viewName) {
    // Ocultar todas las vistas
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    
    // Desactivar todos los botones
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    
    // Mostrar vista seleccionada
    document.getElementById(viewName).classList.add('active');
    
    // Activar botón correspondiente
    event.target.classList.add('active');
    
    currentView = viewName;

    // Renderizar contenido según la vista
    if (viewName === 'dashboard') {
        renderDashboard();
    } else if (viewName === 'calendar') {
        renderCalendar();
    } else if (viewName === 'turnos') {
        renderAllAppointments();
    }
}

// ====================================
// DASHBOARD
// ====================================
function renderDashboard() {
    const today = new Date().toISOString().split('T')[0];
    const todayAppointments = appointments.filter(a => a.date === today);
    const pending = todayAppointments.filter(a => a.status === 'pending');
    const completed = todayAppointments.filter(a => a.status === 'completed');

    // Actualizar estadísticas
    document.getElementById('turnosHoy').textContent = todayAppointments.length;
    document.getElementById('turnosEspera').textContent = pending.length;
    document.getElementById('turnosCompletados').textContent = completed.length;
    
    // Próximo turno
    if (pending.length > 0) {
        document.getElementById('proximoTurno').textContent = pending[0].time;
    } else {
        document.getElementById('proximoTurno').textContent = '--:--';
    }

    renderTodayAppointments();
}

function renderTodayAppointments() {
    const container = document.getElementById('todayAppointments');
    const today = new Date().toISOString().split('T')[0];
    const todayAppts = appointments.filter(a => a.date === today);
    
    if (todayAppts.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #9ca3af; padding: 40px;">No hay turnos programados para hoy</p>';
        return;
    }

    container.innerHTML = todayAppts.map(apt => `
        <div class="turno-item">
            <div class="turno-info">
                <h3>${apt.time} - ${apt.client}</h3>
                <p>📞 ${apt.phone}</p>
                <p>✂️ ${apt.service}</p>
                ${apt.notes ? `<p>📝 ${apt.notes}</p>` : ''}
                <p><strong>Estado:</strong> ${getStatusBadge(apt.status)}</p>
            </div>
            <div class="turno-actions">
                ${apt.status === 'pending' ? `
                    <button class="btn btn-success" onclick="completeAppointment(${apt.id})" title="Completar">✓</button>
                    <button class="btn btn-danger" onclick="cancelAppointment(${apt.id})" title="Cancelar">✕</button>
                ` : ''}
                <button class="btn btn-primary" onclick="sendWhatsAppReminder('${apt.phone}', '${apt.client}', '${apt.time}')" title="Enviar WhatsApp">
                    📱
                </button>
            </div>
        </div>
    `).join('');
}

// ====================================
// CALENDARIO
// ====================================
function renderCalendar() {
    updateCalendarHeader();
    const container = document.getElementById('calendarGrid');
    const hours = Array.from({length: 10}, (_, i) => i + 9); // 9am a 6pm
    
    const dateStr = currentDate.toISOString().split('T')[0];
    
    container.innerHTML = hours.map(hour => {
        const timeStr = `${hour.toString().padStart(2, '0')}:00`;
        const aptsAtTime = appointments.filter(a => 
            a.date === dateStr && a.time.startsWith(hour.toString().padStart(2, '0'))
        );
        
        return `
            <div class="time-slot">
                <div class="time-label">${timeStr}</div>
                <div class="appointments">
                    ${aptsAtTime.length > 0 ? aptsAtTime.map(apt => `
                        <div class="appointment-card ${apt.status}">
                            <h4>${apt.client}</h4>
                            <p>${apt.service} - ${apt.time}</p>
                        </div>
                    `).join('') : '<p style="color: #9ca3af; font-size: 14px;">Sin turnos</p>'}
                </div>
            </div>
        `;
    }).join('');
}

function updateCalendarHeader() {
    const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
    const dateString = currentDate.toLocaleDateString('es-ES', options);
    document.getElementById('currentDate').textContent = dateString.charAt(0).toUpperCase() + dateString.slice(1);
}

function changeDay(days) {
    currentDate.setDate(currentDate.getDate() + days);
    renderCalendar();
}

function goToToday() {
    currentDate = new Date();
    renderCalendar();
}

// ====================================
// LISTA DE TODOS LOS TURNOS
// ====================================
function renderAllAppointments() {
    const container = document.getElementById('allAppointments');
    const filterStatus = document.getElementById('filterStatus').value;
    
    let filteredAppts = appointments;
    if (filterStatus !== 'all') {
        filteredAppts = appointments.filter(a => a.status === filterStatus);
    }
    
    // Ordenar por fecha y hora
    filteredAppts.sort((a, b) => {
        const dateTimeA = new Date(`${a.date}T${a.time}`);
        const dateTimeB = new Date(`${b.date}T${b.time}`);
        return dateTimeB - dateTimeA; // Más recientes primero
    });
    
    if (filteredAppts.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #9ca3af; padding: 40px;">No hay turnos con este filtro</p>';
        return;
    }

    container.innerHTML = filteredAppts.map(apt => `
        <div class="turno-item">
            <div class="turno-info">
                <h3>${formatDate(apt.date)} ${apt.time} - ${apt.client}</h3>
                <p>📞 ${apt.phone}</p>
                <p>✂️ ${apt.service}</p>
                ${apt.notes ? `<p>📝 ${apt.notes}</p>` : ''}
                <p><strong>Estado:</strong> ${getStatusBadge(apt.status)}</p>
            </div>
            <div class="turno-actions">
                ${apt.status === 'pending' ? `
                    <button class="btn btn-success" onclick="completeAppointment(${apt.id})">✓</button>
                    <button class="btn btn-danger" onclick="cancelAppointment(${apt.id})">✕</button>
                ` : ''}
                ${apt.status === 'cancelled' ? `
                    <button class="btn btn-primary" onclick="reactivateAppointment(${apt.id})" style="font-size: 12px; padding: 8px 16px;">
                        Reactivar
                    </button>
                ` : ''}
            </div>
        </div>
    `).join('');
}

// ====================================
// FORMULARIO DE NUEVO TURNO
// ====================================
function setupFormHandler() {
    document.getElementById('quickAddForm').addEventListener('submit', function(e) {
        e.preventDefault();
        
        const formData = {
            id: appointments.length > 0 ? Math.max(...appointments.map(a => a.id)) + 1 : 1,
            client: document.getElementById('clientName').value.trim(),
            phone: document.getElementById('clientPhone').value.trim(),
            service: document.getElementById('serviceType').options[document.getElementById('serviceType').selectedIndex].text,
            time: document.getElementById('appointmentTime').value.split('T')[1].substring(0, 5),
            date: document.getElementById('appointmentTime').value.split('T')[0],
            status: 'pending',
            notes: document.getElementById('notes').value.trim()
        };
        
        // Validar que no haya conflictos de horario
        const conflict = appointments.find(a => 
            a.date === formData.date && 
            a.time === formData.time && 
            a.status !== 'cancelled'
        );
        
        if (conflict) {
            showToast('Ya existe un turno en ese horario', 'error');
            return;
        }
        
        appointments.push(formData);
        
        // Ordenar por fecha y hora
        appointments.sort((a, b) => {
            const dateTimeA = new Date(`${a.date}T${a.time}`);
            const dateTimeB = new Date(`${b.date}T${b.time}`);
            return dateTimeA - dateTimeB;
        });
        
        // Limpiar formulario
        this.reset();
        setDefaultDateTime();
        
        // Actualizar vistas
        renderDashboard();
        
        showToast('✅ Turno agregado exitosamente!', 'success');
    });
}

// ====================================
// ACCIONES DE TURNOS
// ====================================
function completeAppointment(id) {
    const apt = appointments.find(a => a.id === id);
    if (apt) {
        apt.status = 'completed';
        renderDashboard();
        renderAllAppointments();
        showToast('Turno completado', 'success');
    }
}

function cancelAppointment(id) {
    if (confirm('¿Estás seguro de que quieres cancelar este turno?')) {
        const apt = appointments.find(a => a.id === id);
        if (apt) {
            apt.status = 'cancelled';
            renderDashboard();
            renderAllAppointments();
            showToast('Turno cancelado', 'error');
        }
    }
}

function reactivateAppointment(id) {
    const apt = appointments.find(a => a.id === id);
    if (apt) {
        apt.status = 'pending';
        renderAllAppointments();
        showToast('Turno reactivado', 'success');
    }
}

// ====================================
// WHATSAPP INTEGRATION
// ====================================
function sendWhatsAppReminder(phone, clientName, time) {
    // Limpiar número de teléfono (remover espacios, guiones, etc)
    const cleanPhone = phone.replace(/[\s\-\(\)]/g, '');
    
    // Mensaje predefinido
    const message = `Hola ${clientName}! Te recordamos tu turno para hoy a las ${time}. ¡Te esperamos! 😊`;
    
    // Crear URL de WhatsApp
    const whatsappURL = `https://wa.me/${cleanPhone}?text=${encodeURIComponent(message)}`;
    
    // Abrir en nueva ventana
    window.open(whatsappURL, '_blank');
    
    showToast('Abriendo WhatsApp...', 'success');
}

// ====================================
// MODO PANTALLA (DISPLAY MODE)
// ====================================
function openDisplayMode() {
    const pendingAppts = appointments.filter(a => a.status === 'pending');
    
    if (pendingAppts.length === 0) {
        showToast('No hay turnos pendientes para mostrar', 'error');
        return;
    }
    
    const currentTurno = pendingAppts[0];
    const nextTurnos = pendingAppts.slice(1, 5);
    
    const displayWindow = window.open('', 'DisplayMode', 'width=1920,height=1080');
    
    displayWindow.document.write(`
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Pantalla de Turnos</title>
            <style>
                * { margin: 0; padding: 0; box-sizing: border-box; }
                body {
                    font-family: 'Segoe UI', sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    padding: 40px;
                    color: white;
                }
                .display-container {
                    max-width: 1400px;
                    margin: 0 auto;
                }
                .clock {
                    position: absolute;
                    top: 40px;
                    right: 40px;
                    font-size: 36px;
                    font-weight: bold;
                    background: rgba(255, 255, 255, 0.1);
                    padding: 15px 30px;
                    border-radius: 15px;
                    backdrop-filter: blur(10px);
                }
                .current-turno {
                    background: rgba(255, 255, 255, 0.15);
                    backdrop-filter: blur(10px);
                    padding: 80px;
                    border-radius: 30px;
                    text-align: center;
                    margin-bottom: 40px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    animation: pulse 2s infinite;
                }
                @keyframes pulse {
                    0%, 100% { transform: scale(1); }
                    50% { transform: scale(1.02); }
                }
                .current-turno h2 {
                    font-size: 32px;
                    margin-bottom: 30px;
                    opacity: 0.9;
                    text-transform: uppercase;
                    letter-spacing: 2px;
                }
                .turno-number {
                    font-size: 180px;
                    font-weight: bold;
                    text-shadow: 0 8px 20px rgba(0,0,0,0.3);
                    margin: 20px 0;
                    animation: glow 2s infinite;
                }
                @keyframes glow {
                    0%, 100% { text-shadow: 0 8px 20px rgba(0,0,0,0.3); }
                    50% { text-shadow: 0 8px 40px rgba(255,255,255,0.5); }
                }
                .client-name {
                    font-size: 48px;
                    margin-top: 30px;
                    font-weight: 600;
                }
                .service-info {
                    font-size: 28px;
                    margin-top: 20px;
                    opacity: 0.8;
                }
                .next-turnos {
                    background: rgba(255, 255, 255, 0.1);
                    backdrop-filter: blur(10px);
                    padding: 40px;
                    border-radius: 20px;
                }
                .next-turnos h3 {
                    font-size: 32px;
                    margin-bottom: 30px;
                    text-align: center;
                    text-transform: uppercase;
                    letter-spacing: 2px;
                }
                .next-list {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 20px;
                }
                .next-item {
                    background: rgba(255, 255, 255, 0.2);
                    padding: 30px;
                    border-radius: 15px;
                    text-align: center;
                    transition: transform 0.3s;
                }
                .next-item:hover {
                    transform: translateY(-5px);
                    background: rgba(255, 255, 255, 0.25);
                }
                .next-item .number {
                    font-size: 48px;
                    font-weight: bold;
                    margin-bottom: 15px;
                }
                .next-item .name {
                    font-size: 20px;
                    margin-bottom: 10px;
                }
                .next-item .time {
                    font-size: 18px;
                    opacity: 0.8;
                }
            </style>
        </head>
        <body>
            <div class="clock" id="clock"></div>
            <div class="display-container">
                <div class="current-turno">
                    <h2>🎯 Turno Actual</h2>
                    <div class="turno-number">#${currentTurno.id}</div>
                    <div class="client-name">${currentTurno.client}</div>
                    <div class="service-info">✂️ ${currentTurno.service}</div>
                </div>
                
                ${nextTurnos.length > 0 ? `
                <div class="next-turnos">
                    <h3>⏰ Próximos Turnos</h3>
                    <div class="next-list">
                        ${nextTurnos.map(apt => `
                            <div class="next-item">
                                <div class="number">#${apt.id}</div>
                                <div class="name">${apt.client}</div>
                                <div class="time">${apt.time}</div>
                            </div>
                        `).join('')}
                    </div>
                </div>
                ` : ''}
            </div>
            
            <script>
                function updateClock() {
                    const now = new Date();
                    const hours = String(now.getHours()).padStart(2, '0');
                    const minutes = String(now.getMinutes()).padStart(2, '0');
                    const seconds = String(now.getSeconds()).padStart(2, '0');
                    document.getElementById('clock').textContent = hours + ':' + minutes + ':' + seconds;
                }
                
                updateClock();
                setInterval(updateClock, 1000);
                
                // Auto-refresh cada 30 segundos
                setTimeout(() => {
                    window.location.reload();
                }, 30000);
            </script>
        </body>
        </html>
    `);
    
    displayWindow.document.close();
}

// ====================================
// UTILIDADES
// ====================================
function setDefaultDateTime() {
    const now = new Date();
    // Redondear a la próxima media hora
    now.setMinutes(Math.ceil(now.getMinutes() / 30) * 30);
    now.setSeconds(0);
    const formatted = now.toISOString().slice(0, 16);
    document.getElementById('appointmentTime').value = formatted;
}

function formatDate(dateStr) {
    const date = new Date(dateStr + 'T00:00:00');
    const options = { day: '2-digit', month: '2-digit', year: 'numeric' };
    return date.toLocaleDateString('es-ES', options);
}

function getStatusBadge(status) {
    const badges = {
        'pending': '⏳ Pendiente',
        'completed': '✅ Completado',
        'cancelled': '❌ Cancelado'
    };
    return badges[status] || status;
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// ====================================
// PERSISTENCIA LOCAL (LocalStorage)
// ====================================
function saveToLocalStorage() {
    localStorage.setItem('appointments', JSON.stringify(appointments));
}

function loadFromLocalStorage() {
    const saved = localStorage.getItem('appointments');
    if (saved) {
        appointments = JSON.parse(saved);
        renderDashboard();
    }
}

// Auto-guardar cada vez que se modifica appointments
// (Puedes llamar a saveToLocalStorage() después de cada operación)

// ====================================
// EXPORTAR FUNCIONES GLOBALES
// ====================================
window.showView = showView;
window.completeAppointment = completeAppointment;
window.cancelAppointment = cancelAppointment;
window.reactivateAppointment = reactivateAppointment;
window.sendWhatsAppReminder = sendWhatsAppReminder;
window.openDisplayMode = openDisplayMode;
window.changeDay = changeDay;
window.goToToday = goToToday;
window.renderAllAppointments = renderAllAppointments;