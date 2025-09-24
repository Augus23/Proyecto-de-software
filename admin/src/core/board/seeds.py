from src.core import auth  
from datetime import datetime, timezone
from src.core import board

def run():
    user1 = auth.create_user(surname="Doe", name="John", email="example@a.com", password="123")
    user2 = auth.create_user(surname="Roe", name="Jane", email="example2@a.com", password="123", role="moderator")
    user3 = auth.create_user(surname="Moe", name="Jim", email="example3@a.com", password="123", role="admin")
    user4 = auth.create_user(surname="Smith", name="Will", email="example4@a.com", password="123",is_admin=True)

    sitio1 = board.create_sitio(
        nombre="Casa Rosada",
        descripcion_breve="Sede del Gobierno argentino.",
        descripcion_completa="La Casa Rosada es la sede del Poder Ejecutivo Nacional y uno de los edificios más emblemáticos de Buenos Aires.",
        ciudad="Buenos Aires",
        provincia="Buenos Aires",
        latitud=-34.6083,
        longitud=-58.3700,
        estado_conservacion="Bueno",
        anio_inauguracion=1898,
        categoria="Edificio histórico",
        fecha_registro=datetime.now(timezone.utc),
        visible=True
    )

    sitio2 = board.create_sitio(
        nombre="Obelisco",
        descripcion_breve="Símbolo de la Ciudad de Buenos Aires.",
        descripcion_completa="El Obelisco es un monumento histórico erigido en 1936 en conmemoración del cuarto centenario de la primera fundación de la ciudad.",
        ciudad="Buenos Aires",
        provincia="Buenos Aires",
        latitud=-34.6037,
        longitud=-58.3816,
        estado_conservacion="Regular",
        anio_inauguracion=1936,
        categoria="Monumento",
        fecha_registro=datetime.now(timezone.utc),
        visible=True
    )

    sitio3 = board.create_sitio(
        nombre="Teatro Colón",
        descripcion_breve="Principal teatro de ópera de Argentina.",
        descripcion_completa="El Teatro Colón es considerado uno de los mejores teatros de ópera del mundo, inaugurado en 1908 y ubicado en el centro de Buenos Aires.",
        ciudad="Buenos Aires",
        provincia="Buenos Aires",
        latitud=-34.6019,
        longitud=-58.3831,
        estado_conservacion="Bueno",
        anio_inauguracion=1908,
        categoria="Teatro",
        fecha_registro=datetime.now(timezone.utc),
        visible=False
    )

    print(f"Issues creados :\n {user1}\n {user2}\n {user3}\n{user4}")