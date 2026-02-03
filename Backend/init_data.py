"""
Script para cargar datos iniciales en la base de datos
Servicios predefinidos y turnos de ejemplo
"""

from datetime import date, time, datetime, timedelta
from database import SessionLocal, init_db, Service, Client, Appointment


def create_default_services(db):
    """Crear servicios predefinidos"""
    services = [
        {
            "name": "Corte de Pelo",
            "duration": 30,
            "price": 5000.0,
            "description": "Corte de pelo básico para hombre o mujer"
        },
        {
            "name": "Arreglo de Barba",
            "duration": 20,
            "price": 3000.0,
            "description": "Perfilado y arreglo de barba"
        },
        {
            "name": "Corte + Barba",
            "duration": 45,
            "price": 7000.0,
            "description": "Combo completo: corte de pelo + arreglo de barba"
        },
        {
            "name": "Tinte",
            "duration": 60,
            "price": 8000.0,
            "description": "Aplicación de tinte en todo el cabello"
        },
        {
            "name": "Peinado",
            "duration": 30,
            "price": 4000.0,
            "description": "Peinado para eventos especiales"
        },
        {
            "name": "Tratamiento Capilar",
            "duration": 45,
            "price": 6000.0,
            "description": "Tratamiento hidratante y reparador"
        }
    ]
    
    for service_data in services:
        service = Service(**service_data)
        db.add(service)
    
    db.commit()
    print("✅ Servicios creados exitosamente")


def create_sample_clients(db):
    """Crear clientes de ejemplo"""
    clients = [
        {
            "name": "Juan Pérez",
            "phone": "+54 9 11 1234-5678",
            "email": "juan.perez@email.com"
        },
        {
            "name": "María González",
            "phone": "+54 9 11 2345-6789",
            "email": "maria.gonzalez@email.com"
        },
        {
            "name": "Carlos Rodríguez",
            "phone": "+54 9 11 3456-7890",
            "email": "carlos.rodriguez@email.com"
        },
        {
            "name": "Ana Martínez",
            "phone": "+54 9 11 4567-8901",
            "email": "ana.martinez@email.com"
        },
        {
            "name": "Luis Fernández",
            "phone": "+54 9 11 5678-9012",
            "email": "luis.fernandez@email.com"
        }
    ]
    
    for client_data in clients:
        client = Client(**client_data)
        db.add(client)
    
    db.commit()
    print("✅ Clientes de ejemplo creados")


def create_sample_appointments(db):
    """Crear turnos de ejemplo para hoy"""
    today = date.today()
    
    appointments = [
        {
            "client_id": 1,
            "client_name": "Juan Pérez",
            "client_phone": "+54 9 11 1234-5678",
            "service_id": 1,
            "service_name": "Corte de Pelo",
            "date": today,
            "time": time(9, 0),
            "status": "completed",
            "notes": ""
        },
        {
            "client_id": 2,
            "client_name": "María González",
            "client_phone": "+54 9 11 2345-6789",
            "service_id": 4,
            "service_name": "Tinte",
            "date": today,
            "time": time(10, 0),
            "status": "completed",
            "notes": "Color rubio ceniza"
        },
        {
            "client_id": 3,
            "client_name": "Carlos Rodríguez",
            "client_phone": "+54 9 11 3456-7890",
            "service_id": 3,
            "service_name": "Corte + Barba",
            "date": today,
            "time": time(11, 30),
            "status": "pending",
            "notes": ""
        },
        {
            "client_id": 4,
            "client_name": "Ana Martínez",
            "client_phone": "+54 9 11 4567-8901",
            "service_id": 1,
            "service_name": "Corte de Pelo",
            "date": today,
            "time": time(13, 0),
            "status": "pending",
            "notes": ""
        },
        {
            "client_id": 5,
            "client_name": "Luis Fernández",
            "client_phone": "+54 9 11 5678-9012",
            "service_id": 2,
            "service_name": "Arreglo de Barba",
            "date": today,
            "time": time(14, 30),
            "status": "pending",
            "notes": ""
        },
        {
            "client_id": 1,
            "client_name": "Laura Sánchez",
            "client_phone": "+54 9 11 6789-0123",
            "service_id": 5,
            "service_name": "Peinado",
            "date": today,
            "time": time(15, 30),
            "status": "pending",
            "notes": "Para evento especial"
        },
        {
            "client_id": 0,
            "client_name": "Diego López",
            "client_phone": "+54 9 11 7890-1234",
            "service_id": 3,
            "service_name": "Corte + Barba",
            "date": today,
            "time": time(16, 30),
            "status": "pending",
            "notes": ""
        }
    ]
    
    # Agregar también turnos para mañana
    tomorrow = today + timedelta(days=1)
    appointments.extend([
        {
            "client_id": 2,
            "client_name": "María González",
            "client_phone": "+54 9 11 2345-6789",
            "service_id": 1,
            "service_name": "Corte de Pelo",
            "date": tomorrow,
            "time": time(10, 0),
            "status": "pending",
            "notes": ""
        },
        {
            "client_id": 3,
            "client_name": "Carlos Rodríguez",
            "client_phone": "+54 9 11 3456-7890",
            "service_id": 2,
            "service_name": "Arreglo de Barba",
            "date": tomorrow,
            "time": time(14, 0),
            "status": "pending",
            "notes": ""
        }
    ])
    
    for apt_data in appointments:
        appointment = Appointment(**apt_data)
        db.add(appointment)
    
    db.commit()
    print("✅ Turnos de ejemplo creados")


def init_all_data():
    """Inicializar base de datos con todos los datos de ejemplo"""
    print("🚀 Iniciando carga de datos...")
    
    # Crear tablas si no existen
    init_db()
    
    # Crear sesión
    db = SessionLocal()
    
    try:
        # Verificar si ya hay datos
        service_count = db.query(Service).count()
        
        if service_count > 0:
            response = input("⚠️  Ya existen datos en la base de datos. ¿Deseas continuar? (s/n): ")
            if response.lower() != 's':
                print("❌ Operación cancelada")
                return
        
        # Crear datos
        create_default_services(db)
        create_sample_clients(db)
        create_sample_appointments(db)
        
        print("\n✨ ¡Datos iniciales cargados exitosamente!")
        print(f"📊 Base de datos: turnos.db")
        print(f"🔗 Puedes iniciar el servidor con: python app.py")
        
    except Exception as e:
        print(f"❌ Error al cargar datos: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_all_data()