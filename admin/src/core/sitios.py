# models/sitio.py

SITIOS = [
    {"id": 1, "nombre": "Casa Histórica", "ubicacion": "Centro"},
    {"id": 2, "nombre": "Museo de Arte", "ubicacion": "Barrio Norte"},
    {"id": 3, "nombre": "Plaza Principal", "ubicacion": "Centro"},
    {"id": 4, "nombre": "Iglesia Antigua", "ubicacion": "Barrio Viejo"},
    {"id": 5, "nombre": "Teatro Nacional", "ubicacion": "Avenida Central"},
    {"id": 6, "nombre": "Parque Histórico", "ubicacion": "Zona Sur"},
    {"id": 7, "nombre": "Fuerte Colonial", "ubicacion": "Costa"},
    {"id": 8, "nombre": "Catedral Gótica", "ubicacion": "Centro"}
]

def get_all_sitios():
    return SITIOS
