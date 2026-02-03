# 📅 Sistema de Turnos Inteligente

Sistema completo de gestión de turnos para comercios pequeños (barberías, peluquerías, consultorios, etc.)

## 🚀 Características

- ✅ Panel de administración web moderno
- ✅ Pantalla de espera para TV/monitor
- ✅ API REST con FastAPI
- ✅ Base de datos SQLite local (sin nube)
- ✅ Notificaciones por WhatsApp
- ✅ Estadísticas en tiempo real
- ✅ 100% offline (funciona sin internet)

---

## 📁 Estructura del Proyecto

```
sistema-turnos/
├── frontend/
│   ├── index.html              # Panel de administración
│   ├── display.html            # Pantalla de espera
│   ├── css/
│   │   ├── styles.css          # Estilos admin
│   │   └── display.css         # Estilos display
│   └── js/
│       ├── app.js              # Lógica principal
│       └── display.js          # Lógica display
│
└── backend/
    ├── app.py                  # Servidor FastAPI
    ├── database.py             # Configuración SQLite
    ├── models.py               # Modelos Pydantic
    ├── crud.py                 # Operaciones DB
    ├── init_data.py            # Datos iniciales
    ├── requirements.txt        # Dependencias
    └── turnos.db              # Base de datos (se crea automáticamente)
```

---

## 🔧 Instalación

### Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Navegador web moderno

### Paso 1: Clonar o Descargar el Proyecto

```bash
# Si usas git
git clone https://github.com/tu-usuario/sistema-turnos.git
cd sistema-turnos

# O simplemente descarga y descomprime el ZIP
```

### Paso 2: Instalar Dependencias de Python

```bash
cd backend
pip install -r requirements.txt
```

### Paso 3: Inicializar la Base de Datos

```bash
# Crear las tablas
python database.py init

# Cargar datos de ejemplo (opcional)
python init_data.py
```

### Paso 4: Iniciar el Servidor

```bash
python app.py
```

El servidor estará disponible en: **http://localhost:8000**

---

## 📱 Uso del Sistema

### Panel de Administración

1. Abrir en el navegador: `frontend/index.html`
2. Crear turnos desde el formulario rápido
3. Ver calendario y gestionar turnos
4. Completar o cancelar turnos

### Pantalla de Espera (Display Mode)

1. Abrir en el navegador: `frontend/display.html`
2. Presionar **F11** para pantalla completa
3. Conectar a TV/monitor externo
4. Se actualiza automáticamente cada 10 segundos

**Controles de teclado:**
- `N` - Siguiente turno
- `R` - Recargar datos
- `F11` - Fullscreen
- `ESC` - Salir de fullscreen

---

## 🔌 API Endpoints

### Documentación Interactiva

Una vez iniciado el servidor, visita:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Endpoints Principales

#### Turnos

```
GET    /api/appointments              # Listar turnos
POST   /api/appointments              # Crear turno
GET    /api/appointments/{id}         # Obtener turno
PUT    /api/appointments/{id}         # Actualizar turno
DELETE /api/appointments/{id}         # Eliminar turno
PATCH  /api/appointments/{id}/status  # Cambiar estado
GET    /api/appointments/pending/all  # Turnos pendientes
GET    /api/appointments/today/all    # Turnos de hoy
```

#### Clientes

```
GET    /api/clients                   # Listar clientes
POST   /api/clients                   # Crear cliente
GET    /api/clients/{id}              # Obtener cliente
```

#### Servicios

```
GET    /api/services                  # Listar servicios
POST   /api/services                  # Crear servicio
```

#### Estadísticas

```
GET    /api/stats/today               # Estadísticas del día
GET    /api/stats/week                # Estadísticas semanales
```

---

## 📊 Ejemplo de Uso de API

### Crear un Turno

```bash
curl -X POST "http://localhost:8000/api/appointments" \
  -H "Content-Type: application/json" \
  -d '{
    "client_name": "Juan Pérez",
    "client_phone": "+54 9 11 1234-5678",
    "service_name": "Corte de Pelo",
    "date": "2025-10-23",
    "time": "14:30:00",
    "notes": "Cliente regular"
  }'
```

### Obtener Turnos del Día

```bash
curl "http://localhost:8000/api/appointments/today/all"
```

### Actualizar Estado de Turno

```bash
curl -X PATCH "http://localhost:8000/api/appointments/1/status?status=completed"
```

---

## 🎨 Personalización

### Agregar Nuevos Servicios

Edita `backend/init_data.py` o crea servicios desde la API:

```python
{
    "name": "Nuevo Servicio",
    "duration": 45,  # minutos
    "price": 5000.0,
    "description": "Descripción del servicio"
}
```

### Modificar Colores y Estilos

Edita las variables CSS en `frontend/css/styles.css`:

```css
:root {
    --primary: #6366f1;        /* Color principal */
    --secondary: #8b5cf6;      /* Color secundario */
    --success: #10b981;        /* Verde */
    --danger: #ef4444;         /* Rojo */
}
```

---

## 🔒 Seguridad y Producción

### Para Uso en Producción

1. **Cambiar configuración CORS en `app.py`:**
   ```python
   allow_origins=["https://tu-dominio.com"]
   ```

2. **Usar variables de entorno:**
   ```bash
   # Crear archivo .env
   DATABASE_URL=sqlite:///./turnos.db
   SECRET_KEY=tu-clave-secreta-aqui
   ```

3. **Desactivar modo debug:**
   ```python
   # En database.py
   echo=False  # Desactivar logs SQL
   
   # En app.py
   uvicorn.run(..., reload=False)
   ```

4. **Usar HTTPS con certificado SSL**

---

## 🐛 Solución de Problemas

### El servidor no inicia

```bash
# Verificar que las dependencias estén instaladas
pip list | grep fastapi

# Reinstalar dependencias
pip install -r requirements.txt --force-reinstall
```

### Error de base de datos

```bash
# Reiniciar la base de datos
python database.py reset

# Cargar datos nuevamente
python init_data.py
```

### El frontend no se conecta al backend

- Verificar que el servidor esté corriendo en `http://localhost:8000`
- Verificar CORS en `app.py`
- Abrir consola del navegador (F12) para ver errores

---

## 📈 Próximas Mejoras

- [ ] Módulo de impresión de tickets
- [ ] Integración con Arduino/LED display
- [ ] Sistema de recordatorios automáticos por SMS
- [ ] Reportes en PDF
- [ ] Multi-usuario con roles
- [ ] Versión móvil nativa
- [ ] Sincronización en la nube (modo premium)

---

## 📝 Licencia

Este proyecto es de código abierto para uso comercial y educativo.

---

## 👥 Soporte

¿Tienes preguntas o necesitas ayuda?

- 📧 Email: soporte@sistema-turnos.com
- 📱 WhatsApp: +54 9 11 XXXX-XXXX
- 🌐 Web: www.sistema-turnos.com

---

## 🙏 Créditos

Desarrollado con ❤️ usando:
- FastAPI
- SQLAlchemy
- Vanilla JavaScript
- CSS3

**¡Gracias por usar Sistema de Turnos Inteligente!** ⭐