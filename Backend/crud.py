"""
CRUD Operations - Create, Read, Update, Delete
Funciones para interactuar con la base de datos
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from datetime import date, datetime, timedelta
from typing import List, Optional

from database import Appointment, Client, Service
from models import (
    AppointmentCreate,
    AppointmentUpdate,
    ClientCreate,
    ServiceCreate,
    StatsResponse
)


# ====================================
# OPERACIONES DE TURNOS (APPOINTMENTS)
# ====================================

def get_appointments(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    date: Optional[str] = None
) -> List[Appointment]:
    """Obtener lista de turnos con filtros opcionales"""
    query = db.query(Appointment)
    
    if status:
        query = query.filter(Appointment.status == status)
    
    if date:
        query = query.filter(Appointment.date == date)
    
    # Ordenar por fecha y hora
    query = query.order_by(Appointment.date.desc(), Appointment.time.desc())
    
    return query.offset(skip).limit(limit).all()


def get_appointment(db: Session, appointment_id: int) -> Optional[Appointment]:
    """Obtener un turno por ID"""
    return db.query(Appointment).filter(Appointment.id == appointment_id).first()


def create_appointment(db: Session, appointment: AppointmentCreate) -> Appointment:
    """Crear un nuevo turno"""
    db_appointment = Appointment(
        client_id=appointment.client_id or 0,  # 0 si no tiene cliente registrado
        client_name=appointment.client_name,
        client_phone=appointment.client_phone,
        service_id=appointment.service_id or 0,
        service_name=appointment.service_name,
        date=appointment.date,
        time=appointment.time,
        status="pending",
        notes=appointment.notes or ""
    )
    
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    return db_appointment


def update_appointment(
    db: Session,
    appointment_id: int,
    appointment: AppointmentUpdate
) -> Optional[Appointment]:
    """Actualizar un turno"""
    db_appointment = get_appointment(db, appointment_id)
    
    if not db_appointment:
        return None
    
    # Actualizar solo los campos que vienen en la petición
    update_data = appointment.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_appointment, field, value)
    
    db_appointment.updated_at = datetime.now()
    db.commit()
    db.refresh(db_appointment)
    return db_appointment


def update_appointment_status(
    db: Session,
    appointment_id: int,
    status: str
) -> Optional[Appointment]:
    """Actualizar solo el estado de un turno"""
    db_appointment = get_appointment(db, appointment_id)
    
    if not db_appointment:
        return None
    
    db_appointment.status = status
    db_appointment.updated_at = datetime.now()
    db.commit()
    db.refresh(db_appointment)
    return db_appointment


def delete_appointment(db: Session, appointment_id: int) -> bool:
    """Eliminar un turno"""
    db_appointment = get_appointment(db, appointment_id)
    
    if not db_appointment:
        return False
    
    db.delete(db_appointment)
    db.commit()
    return True


def check_appointment_conflict(db: Session, date: date, time: str) -> Optional[Appointment]:
    """Verificar si ya existe un turno en ese horario"""
    return db.query(Appointment).filter(
        and_(
            Appointment.date == date,
            Appointment.time == time,
            Appointment.status != "cancelled"
        )
    ).first()


# ====================================
# OPERACIONES DE CLIENTES
# ====================================

def get_clients(db: Session, skip: int = 0, limit: int = 100) -> List[Client]:
    """Obtener lista de clientes"""
    return db.query(Client).order_by(Client.name).offset(skip).limit(limit).all()


def get_client(db: Session, client_id: int) -> Optional[Client]:
    """Obtener un cliente por ID"""
    return db.query(Client).filter(Client.id == client_id).first()


def get_client_by_phone(db: Session, phone: str) -> Optional[Client]:
    """Obtener un cliente por teléfono"""
    return db.query(Client).filter(Client.phone == phone).first()


def create_client(db: Session, client: ClientCreate) -> Client:
    """Crear un nuevo cliente"""
    db_client = Client(
        name=client.name,
        phone=client.phone,
        email=client.email
    )
    
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client


# ====================================
# OPERACIONES DE SERVICIOS
# ====================================

def get_services(db: Session) -> List[Service]:
    """Obtener lista de servicios"""
    return db.query(Service).order_by(Service.name).all()


def get_service(db: Session, service_id: int) -> Optional[Service]:
    """Obtener un servicio por ID"""
    return db.query(Service).filter(Service.id == service_id).first()


def create_service(db: Session, service: ServiceCreate) -> Service:
    """Crear un nuevo servicio"""
    db_service = Service(
        name=service.name,
        duration=service.duration,
        price=service.price,
        description=service.description
    )
    
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service


# ====================================
# ESTADÍSTICAS
# ====================================

def get_today_stats(db: Session) -> StatsResponse:
    """Obtener estadísticas del día actual"""
    today = date.today()
    
    # Total de turnos de hoy
    total = db.query(Appointment).filter(Appointment.date == today).count()
    
    # Turnos por estado
    pending = db.query(Appointment).filter(
        and_(Appointment.date == today, Appointment.status == "pending")
    ).count()
    
    completed = db.query(Appointment).filter(
        and_(Appointment.date == today, Appointment.status == "completed")
    ).count()
    
    cancelled = db.query(Appointment).filter(
        and_(Appointment.date == today, Appointment.status == "cancelled")
    ).count()
    
    # Próximo turno pendiente
    next_apt = db.query(Appointment).filter(
        and_(
            Appointment.date == today,
            Appointment.status == "pending"
        )
    ).order_by(Appointment.time).first()
    
    next_time = str(next_apt.time) if next_apt else None
    
    return StatsResponse(
        total_appointments=total,
        pending=pending,
        completed=completed,
        cancelled=cancelled,
        next_appointment_time=next_time
    )


def get_week_stats(db: Session) -> dict:
    """Obtener estadísticas de la semana"""
    today = date.today()
    week_ago = today - timedelta(days=7)
    
    # Total de la semana
    total_week = db.query(Appointment).filter(
        Appointment.date >= week_ago
    ).count()
    
    # Por día
    by_day = {}
    for i in range(7):
        day = today - timedelta(days=i)
        count = db.query(Appointment).filter(Appointment.date == day).count()
        by_day[day.strftime("%Y-%m-%d")] = count
    
    # Servicio más popular
    most_popular = db.query(
        Appointment.service_name,
        func.count(Appointment.id).label('count')
    ).filter(
        Appointment.date >= week_ago
    ).group_by(
        Appointment.service_name
    ).order_by(
        func.count(Appointment.id).desc()
    ).first()
    
    return {
        "total_week": total_week,
        "by_day": by_day,
        "most_popular_service": most_popular[0] if most_popular else None
    }


# ====================================
# FUNCIONES AUXILIARES
# ====================================

def get_appointments_by_date_range(
    db: Session,
    start_date: date,
    end_date: date
) -> List[Appointment]:
    """Obtener turnos en un rango de fechas"""
    return db.query(Appointment).filter(
        and_(
            Appointment.date >= start_date,
            Appointment.date <= end_date
        )
    ).order_by(Appointment.date, Appointment.time).all()


def search_appointments(
    db: Session,
    search_term: str,
    limit: int = 50
) -> List[Appointment]:
    """Buscar turnos por nombre de cliente o teléfono"""
    return db.query(Appointment).filter(
        or_(
            Appointment.client_name.ilike(f"%{search_term}%"),
            Appointment.client_phone.ilike(f"%{search_term}%")
        )
    ).order_by(Appointment.date.desc()).limit(limit).all()


def get_client_history(db: Session, client_phone: str) -> List[Appointment]:
    """Obtener historial de turnos de un cliente por teléfono"""
    return db.query(Appointment).filter(
        Appointment.client_phone == client_phone
    ).order_by(Appointment.date.desc()).all()


def count_appointments_by_status(db: Session, status: str) -> int:
    """Contar turnos por estado"""
    return db.query(Appointment).filter(Appointment.status == status).count()


def get_today_schedule(db: Session) -> List[Appointment]:
    """Obtener agenda completa del día (ordenada por hora)"""
    today = date.today()
    return db.query(Appointment).filter(
        Appointment.date == today
    ).order_by(Appointment.time).all()