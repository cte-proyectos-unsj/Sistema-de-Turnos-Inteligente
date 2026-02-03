"""
Modelos Pydantic para Validación de Datos
Request/Response schemas
"""

from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import date, time, datetime


# ====================================
# MODELOS DE CLIENTES
# ====================================

class ClientBase(BaseModel):
    """Base para Cliente"""
    name: str = Field(..., min_length=2, max_length=100, description="Nombre del cliente")
    phone: str = Field(..., min_length=8, max_length=20, description="Teléfono del cliente")
    email: Optional[str] = Field(None, max_length=100, description="Email (opcional)")


class ClientCreate(ClientBase):
    """Crear nuevo cliente"""
    pass


class ClientResponse(ClientBase):
    """Respuesta de cliente"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ====================================
# MODELOS DE SERVICIOS
# ====================================

class ServiceBase(BaseModel):
    """Base para Servicio"""
    name: str = Field(..., min_length=2, max_length=100, description="Nombre del servicio")
    duration: int = Field(..., gt=0, description="Duración en minutos")
    price: Optional[float] = Field(None, ge=0, description="Precio (opcional)")
    description: Optional[str] = Field(None, max_length=500, description="Descripción")


class ServiceCreate(ServiceBase):
    """Crear nuevo servicio"""
    pass


class ServiceResponse(ServiceBase):
    """Respuesta de servicio"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ====================================
# MODELOS DE TURNOS
# ====================================

class AppointmentBase(BaseModel):
    """Base para Turno"""
    client_name: str = Field(..., min_length=2, max_length=100, description="Nombre del cliente")
    client_phone: str = Field(..., min_length=8, max_length=20, description="Teléfono")
    service_name: str = Field(..., min_length=2, max_length=100, description="Nombre del servicio")
    date: date = Field(..., description="Fecha del turno (YYYY-MM-DD)")
    time: time = Field(..., description="Hora del turno (HH:MM)")
    notes: Optional[str] = Field(None, max_length=500, description="Notas adicionales")
    
    @validator('date')
    def validate_date(cls, v):
        """Validar que la fecha no sea en el pasado"""
        today = date.today()
        if v < today:
            raise ValueError('La fecha no puede ser en el pasado')
        return v


class AppointmentCreate(AppointmentBase):
    """Crear nuevo turno"""
    client_id: Optional[int] = Field(None, description="ID del cliente (si existe)")
    service_id: Optional[int] = Field(None, description="ID del servicio (si existe)")


class AppointmentUpdate(BaseModel):
    """Actualizar turno (todos los campos opcionales)"""
    client_name: Optional[str] = Field(None, min_length=2, max_length=100)
    client_phone: Optional[str] = Field(None, min_length=8, max_length=20)
    service_name: Optional[str] = Field(None, min_length=2, max_length=100)
    date: Optional[date] = None
    time: Optional[time] = None
    status: Optional[str] = Field(None, pattern="^(pending|completed|cancelled)$")
    notes: Optional[str] = Field(None, max_length=500)


class AppointmentResponse(AppointmentBase):
    """Respuesta de turno"""
    id: int
    client_id: int
    service_id: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ====================================
# MODELOS DE ESTADÍSTICAS
# ====================================

class StatsResponse(BaseModel):
    """Estadísticas del día"""
    total_appointments: int = Field(..., description="Total de turnos")
    pending: int = Field(..., description="Turnos pendientes")
    completed: int = Field(..., description="Turnos completados")
    cancelled: int = Field(..., description="Turnos cancelados")
    next_appointment_time: Optional[str] = Field(None, description="Próximo turno")


class WeekStatsResponse(BaseModel):
    """Estadísticas semanales"""
    total_week: int
    by_day: dict
    most_popular_service: Optional[str] = None
    

# ====================================
# MODELOS DE RESPUESTA GENÉRICOS
# ====================================

class MessageResponse(BaseModel):
    """Respuesta genérica con mensaje"""
    message: str
    success: bool = True


class ErrorResponse(BaseModel):
    """Respuesta de error"""
    error: bool = True
    message: str
    detail: Optional[str] = None