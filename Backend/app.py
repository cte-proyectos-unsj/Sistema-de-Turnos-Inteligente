"""
Sistema de Turnos Inteligente - Backend API
FastAPI + SQLite
"""

from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date, time
import uvicorn

from database import engine, get_db, Base
from models import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentResponse,
    ClientCreate,
    ClientResponse,
    ServiceCreate,
    ServiceResponse,
    StatsResponse
)
import crud

# Crear las tablas en la base de datos
Base.metadata.create_all(bind=engine)

# Inicializar FastAPI
app = FastAPI(
    title="Sistema de Turnos API",
    description="API REST para gestión de turnos de comercios pequeños",
    version="1.0.0"
)

# Configurar CORS (permitir peticiones desde el frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ====================================
# ENDPOINTS DE SALUD
# ====================================

@app.get("/")
def read_root():
    """Endpoint raíz - Verificar que la API está funcionando"""
    return {
        "message": "Sistema de Turnos API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# ====================================
# ENDPOINTS DE TURNOS (APPOINTMENTS)
# ====================================

@app.get("/api/appointments", response_model=List[AppointmentResponse])
def get_appointments(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Obtener lista de turnos con filtros opcionales
    - status: pending, completed, cancelled
    - date: formato YYYY-MM-DD
    """
    appointments = crud.get_appointments(
        db, 
        skip=skip, 
        limit=limit, 
        status=status,
        date=date
    )
    return appointments


@app.get("/api/appointments/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Obtener un turno específico por ID"""
    appointment = crud.get_appointment(db, appointment_id)
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Turno con ID {appointment_id} no encontrado"
        )
    return appointment


@app.post("/api/appointments", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(appointment: AppointmentCreate, db: Session = Depends(get_db)):
    """Crear un nuevo turno"""
    # Verificar si ya existe un turno en ese horario
    existing = crud.check_appointment_conflict(
        db, 
        appointment.date, 
        appointment.time
    )
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un turno programado en ese horario"
        )
    
    new_appointment = crud.create_appointment(db, appointment)
    return new_appointment


@app.put("/api/appointments/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(
    appointment_id: int,
    appointment: AppointmentUpdate,
    db: Session = Depends(get_db)
):
    """Actualizar un turno existente"""
    updated = crud.update_appointment(db, appointment_id, appointment)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Turno con ID {appointment_id} no encontrado"
        )
    return updated


@app.patch("/api/appointments/{appointment_id}/status")
def update_appointment_status(
    appointment_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """Actualizar solo el estado de un turno"""
    if status not in ["pending", "completed", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Estado inválido. Debe ser: pending, completed, o cancelled"
        )
    
    updated = crud.update_appointment_status(db, appointment_id, status)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Turno con ID {appointment_id} no encontrado"
        )
    return {"message": "Estado actualizado", "appointment": updated}


@app.delete("/api/appointments/{appointment_id}")
def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Eliminar un turno"""
    deleted = crud.delete_appointment(db, appointment_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Turno con ID {appointment_id} no encontrado"
        )
    return {"message": "Turno eliminado exitosamente"}


@app.get("/api/appointments/pending/all", response_model=List[AppointmentResponse])
def get_pending_appointments(db: Session = Depends(get_db)):
    """Obtener todos los turnos pendientes (para pantalla de display)"""
    appointments = crud.get_appointments(db, status="pending", limit=100)
    return appointments


@app.get("/api/appointments/today/all", response_model=List[AppointmentResponse])
def get_today_appointments(db: Session = Depends(get_db)):
    """Obtener todos los turnos de hoy"""
    today = date.today().isoformat()
    appointments = crud.get_appointments(db, date=today)
    return appointments


# ====================================
# ENDPOINTS DE CLIENTES
# ====================================

@app.get("/api/clients", response_model=List[ClientResponse])
def get_clients(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtener lista de clientes"""
    clients = crud.get_clients(db, skip=skip, limit=limit)
    return clients


@app.get("/api/clients/{client_id}", response_model=ClientResponse)
def get_client(client_id: int, db: Session = Depends(get_db)):
    """Obtener un cliente específico"""
    client = crud.get_client(db, client_id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cliente con ID {client_id} no encontrado"
        )
    return client


@app.post("/api/clients", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(client: ClientCreate, db: Session = Depends(get_db)):
    """Crear un nuevo cliente"""
    # Verificar si el teléfono ya existe
    existing = crud.get_client_by_phone(db, client.phone)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un cliente con ese número de teléfono"
        )
    
    new_client = crud.create_client(db, client)
    return new_client


# ====================================
# ENDPOINTS DE SERVICIOS
# ====================================

@app.get("/api/services", response_model=List[ServiceResponse])
def get_services(db: Session = Depends(get_db)):
    """Obtener lista de servicios disponibles"""
    services = crud.get_services(db)
    return services


@app.post("/api/services", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED)
def create_service(service: ServiceCreate, db: Session = Depends(get_db)):
    """Crear un nuevo servicio"""
    new_service = crud.create_service(db, service)
    return new_service


# ====================================
# ENDPOINTS DE ESTADÍSTICAS
# ====================================

@app.get("/api/stats/today", response_model=StatsResponse)
def get_today_stats(db: Session = Depends(get_db)):
    """Obtener estadísticas del día"""
    stats = crud.get_today_stats(db)
    return stats


@app.get("/api/stats/week")
def get_week_stats(db: Session = Depends(get_db)):
    """Obtener estadísticas de la semana"""
    stats = crud.get_week_stats(db)
    return stats


# ====================================
# MANEJO DE ERRORES
# ====================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": True,
            "message": "Error interno del servidor",
            "detail": str(exc)
        }
    )


# ====================================
# INICIAR SERVIDOR
# ====================================

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload en desarrollo
        log_level="info"
    )