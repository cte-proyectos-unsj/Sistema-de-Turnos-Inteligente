"""
Configuración de Base de Datos SQLite
SQLAlchemy ORM
"""

from sqlalchemy import create_engine, Column, Integer, String, Date, Time, DateTime, Float, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

# URL de conexión a SQLite (archivo local)
SQLALCHEMY_DATABASE_URL = "sqlite:///./turnos.db"

# Crear el engine de SQLAlchemy
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},  # Necesario para SQLite
    echo=True  # Log de queries SQL (desactivar en producción)
)

# Crear SessionLocal para transacciones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para los modelos
Base = declarative_base()


# ====================================
# MODELOS DE BASE DE DATOS (TABLAS)
# ====================================

class Client(Base):
    """Modelo de Clientes"""
    __tablename__ = "clients"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    email = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    
    # Relación con turnos
    appointments = relationship("Appointment", back_populates="client")


class Service(Base):
    """Modelo de Servicios"""
    __tablename__ = "services"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    duration = Column(Integer, nullable=False)  # Duración en minutos
    price = Column(Float, nullable=True)  # Precio (opcional)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    
    # Relación con turnos
    appointments = relationship("Appointment", back_populates="service")


class Appointment(Base):
    """Modelo de Turnos"""
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, nullable=False, index=True)
    client_name = Column(String(100), nullable=False)  # Desnormalizado para queries rápidas
    client_phone = Column(String(20), nullable=False)
    service_id = Column(Integer, nullable=True)
    service_name = Column(String(100), nullable=False)  # Desnormalizado
    date = Column(Date, nullable=False, index=True)
    time = Column(Time, nullable=False)
    status = Column(String(20), default="pending", index=True)  # pending, completed, cancelled
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relaciones (si se usan claves foráneas)
    # client = relationship("Client", back_populates="appointments")
    # service = relationship("Service", back_populates="appointments")


# ====================================
# DEPENDENCY INJECTION
# ====================================

def get_db():
    """
    Dependency para obtener sesión de base de datos
    Se usa en los endpoints de FastAPI
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ====================================
# FUNCIONES DE INICIALIZACIÓN
# ====================================

def init_db():
    """Crear todas las tablas"""
    Base.metadata.create_all(bind=engine)
    print("✅ Base de datos inicializada correctamente")


def drop_all_tables():
    """CUIDADO: Elimina todas las tablas (solo para desarrollo)"""
    Base.metadata.drop_all(bind=engine)
    print("⚠️  Todas las tablas han sido eliminadas")


def reset_db():
    """Reiniciar base de datos (eliminar y crear)"""
    drop_all_tables()
    init_db()
    print("🔄 Base de datos reiniciada")


# ====================================
# SCRIPT DE INICIALIZACIÓN
# ====================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "init":
            init_db()
        elif command == "reset":
            confirm = input("⚠️  ¿Estás seguro de reiniciar la base de datos? (s/n): ")
            if confirm.lower() == 's':
                reset_db()
            else:
                print("❌ Operación cancelada")
        elif command == "drop":
            confirm = input("⚠️  ¿Estás seguro de eliminar todas las tablas? (s/n): ")
            if confirm.lower() == 's':
                drop_all_tables()
            else:
                print("❌ Operación cancelada")
        else:
            print("Comandos disponibles: init, reset, drop")
    else:
        print("Uso: python database.py [init|reset|drop]")