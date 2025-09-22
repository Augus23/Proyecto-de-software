# models/sitio.py

# models/sitio.py

from datetime import date

SITIOS = [
    {
        "id": 1,
        "nombre": "Casa Histórica",
        "descripcion_breve": "Antigua casa de valor histórico.",
        "descripcion_completa": "La Casa Histórica es un edificio emblemático donde ocurrieron hechos importantes de la ciudad.",
        "ciudad": "Ciudad Central",
        "provincia": "Provincia Norte",
        "ubicacion": {"latitud": -26.8241, "longitud": -65.2226},
        "estado_conservacion": "Bueno",
        "anio_inauguracion": 1816,
        "categoria": "Arquitectura",
        "fecha_registro": date(2023, 1, 10),
        "visible": True
    },
    {
        "id": 2,
        "nombre": "Museo de Arte",
        "descripcion_breve": "Museo con colecciones de arte moderno.",
        "descripcion_completa": "El Museo de Arte alberga exposiciones permanentes y temporales de artistas nacionales e internacionales.",
        "ciudad": "Ciudad Norte",
        "provincia": "Provincia Norte",
        "ubicacion": {"latitud": -26.8200, "longitud": -65.2100},
        "estado_conservacion": "Bueno",
        "anio_inauguracion": 1950,
        "categoria": "Infraestructura",
        "fecha_registro": date(2023, 2, 5),
        "visible": True
    },
    {
        "id": 3,
        "nombre": "Plaza Principal",
        "descripcion_breve": "Plaza central de la ciudad.",
        "descripcion_completa": "La Plaza Principal es el punto de encuentro de la comunidad y escenario de eventos culturales.",
        "ciudad": "Ciudad Central",
        "provincia": "Provincia Norte",
        "ubicacion": {"latitud": -26.8230, "longitud": -65.2230},
        "estado_conservacion": "Regular",
        "anio_inauguracion": 1900,
        "categoria": "Infraestructura",
        "fecha_registro": date(2023, 3, 12),
        "visible": True
    },
    {
        "id": 4,
        "nombre": "Iglesia Antigua",
        "descripcion_breve": "Iglesia de arquitectura colonial.",
        "descripcion_completa": "La Iglesia Antigua es uno de los templos más antiguos de la región, con detalles arquitectónicos únicos.",
        "ciudad": "Barrio Viejo",
        "provincia": "Provincia Sur",
        "ubicacion": {"latitud": -26.8300, "longitud": -65.2300},
        "estado_conservacion": "Malo",
        "anio_inauguracion": 1850,
        "categoria": "Arquitectura",
        "fecha_registro": date(2023, 4, 20),
        "visible": False
    },
    {
        "id": 5,
        "nombre": "Teatro Nacional",
        "descripcion_breve": "Teatro emblemático de la ciudad.",
        "descripcion_completa": "El Teatro Nacional es sede de importantes obras y espectáculos culturales.",
        "ciudad": "Ciudad Central",
        "provincia": "Provincia Norte",
        "ubicacion": {"latitud": -26.8250, "longitud": -65.2250},
        "estado_conservacion": "Bueno",
        "anio_inauguracion": 1920,
        "categoria": "Infraestructura",
        "fecha_registro": date(2023, 5, 15),
        "visible": True
    },
    {
        "id": 6,
        "nombre": "Parque Histórico",
        "descripcion_breve": "Parque con valor histórico y natural.",
        "descripcion_completa": "El Parque Histórico combina naturaleza y monumentos que recuerdan hechos históricos.",
        "ciudad": "Zona Sur",
        "provincia": "Provincia Sur",
        "ubicacion": {"latitud": -26.8400, "longitud": -65.2400},
        "estado_conservacion": "Regular",
        "anio_inauguracion": 1980,
        "categoria": "Sitio arqueológico",
        "fecha_registro": date(2023, 6, 10),
        "visible": True
    },
    {
        "id": 7,
        "nombre": "Fuerte Colonial",
        "descripcion_breve": "Antiguo fuerte militar.",
        "descripcion_completa": "El Fuerte Colonial fue construido para la defensa de la ciudad y es un sitio de interés turístico.",
        "ciudad": "Costa",
        "provincia": "Provincia Este",
        "ubicacion": {"latitud": -26.8500, "longitud": -65.2500},
        "estado_conservacion": "Malo",
        "anio_inauguracion": 1780,
        "categoria": "Sitio arqueológico",
        "fecha_registro": date(2023, 7, 8),
        "visible": False
    },
    {
        "id": 8,
        "nombre": "Catedral Gótica",
        "descripcion_breve": "Catedral de estilo gótico.",
        "descripcion_completa": "La Catedral Gótica destaca por su arquitectura y vitrales únicos en la región.",
        "ciudad": "Ciudad Central",
        "provincia": "Provincia Norte",
        "ubicacion": {"latitud": -26.8260, "longitud": -65.2260},
        "estado_conservacion": "Bueno",
        "anio_inauguracion": 1890,
        "categoria": "Arquitectura",
        "fecha_registro": date(2023, 8, 2),
        "visible": True
    }
]

def get_all_sitios():
    return SITIOS
