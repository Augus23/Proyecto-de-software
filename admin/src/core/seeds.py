from src.core import auth
from src.core import board
from datetime import datetime, timedelta


def run():
    """
    Inicializa los datos base del sistema para un entorno de desarrollo o pruebas.

    Descripción:
        Esta función crea las banderas (flags) de mantenimiento y configuración del sistema,
        los permisos (para usuarios, sitios, reseñas y etiquetas), los roles base 
        (public, editor y admin), y les asigna los permisos correspondientes.
        Además, genera usuarios de ejemplo con distintos roles, sitios históricos 
        con información precargada, etiquetas (tags) y reseñas (reviews) asociadas.

    Args:
        None

    Returns:
        None
    """
    created = []

    # Flags
    flag_admin = board.create_flag(
        code="admin_maintenance_mode",
        name="Modo mantenimiento de administración",
        description=(
            "Deshabilita el sitio de administración excepto login. "
            "System Admins pueden entrar. Muestra mensaje en el login."
        ),
        value=False,
        message=None,
    )
    created.append(flag_admin)

    flag_portal = board.create_flag(
        code="portal_maintenance_mode",
        name="Modo mantenimiento de portal web",
        description=(
            "Pone el portal público en mantenimiento. Muestra un mensaje "
            "distinto al de administración."
        ),
        value=False,
        message=None,
    )
    created.append(flag_portal)

    flag_reviews = board.create_flag(
        code="reviews_enabled",
        name="Reseñas habilitadas",
        description="Permite la creación y visualización de reseñas.",
        value=True,
        message=None,
    )
    created.append(flag_reviews)

    # Permisos
    user_index = auth.create_permiso("user_index")
    user_new = auth.create_permiso("user_new")
    user_update = auth.create_permiso("user_update")
    user_destroy = auth.create_permiso("user_destroy")
    site_index = auth.create_permiso("site_index")
    site_new = auth.create_permiso("site_new")
    site_update = auth.create_permiso("site_update")
    site_destroy = auth.create_permiso("site_destroy")
    site_history_view = auth.create_permiso("site_history_view")
    site_export = auth.create_permiso("site_export")

    review_index = auth.create_permiso("review_index")
    review_view = auth.create_permiso("review_view")
    review_approve = auth.create_permiso("review_approve")
    review_reject = auth.create_permiso("review_reject")
    review_destroy = auth.create_permiso("review_destroy")

    tag_index = auth.create_permiso("tag_index")
    tag_new = auth.create_permiso("tag_new")
    tag_update = auth.create_permiso("tag_update")
    tag_destroy = auth.create_permiso("tag_destroy")

    # Roles
    public_role = auth.create_rol("public")
    editor_role = auth.create_rol("editor")
    admin_role = auth.create_rol("admin")

    # Asignar permisos (resumido)
    auth.asignar_permiso_a_rol(admin_role, user_index)
    auth.asignar_permiso_a_rol(admin_role, user_destroy)
    auth.asignar_permiso_a_rol(admin_role, user_update)
    auth.asignar_permiso_a_rol(admin_role, user_new)

    auth.asignar_permiso_a_rol(editor_role, site_index)
    auth.asignar_permiso_a_rol(editor_role, site_new)
    auth.asignar_permiso_a_rol(editor_role, site_update)
    auth.asignar_permiso_a_rol(editor_role, site_history_view)

    auth.asignar_permiso_a_rol(admin_role, site_index)
    auth.asignar_permiso_a_rol(admin_role, site_new)
    auth.asignar_permiso_a_rol(admin_role, site_update)
    auth.asignar_permiso_a_rol(admin_role, site_destroy)
    auth.asignar_permiso_a_rol(admin_role, site_history_view)
    auth.asignar_permiso_a_rol(admin_role, site_export)

    auth.asignar_permiso_a_rol(editor_role, tag_index)
    auth.asignar_permiso_a_rol(editor_role, tag_new)
    auth.asignar_permiso_a_rol(editor_role, tag_update)
    auth.asignar_permiso_a_rol(editor_role, tag_destroy)
    auth.asignar_permiso_a_rol(admin_role, tag_index)
    auth.asignar_permiso_a_rol(admin_role, tag_new)
    auth.asignar_permiso_a_rol(admin_role, tag_update)
    auth.asignar_permiso_a_rol(admin_role, tag_destroy)

    auth.asignar_permiso_a_rol(editor_role, review_index)
    auth.asignar_permiso_a_rol(editor_role, review_view)
    auth.asignar_permiso_a_rol(admin_role, review_index)
    auth.asignar_permiso_a_rol(admin_role, review_view)
    auth.asignar_permiso_a_rol(admin_role, review_approve)
    auth.asignar_permiso_a_rol(admin_role, review_reject)
    auth.asignar_permiso_a_rol(admin_role, review_destroy)

    # Usuarios
    user1 = auth.create_user(
        surname="Doe",
        name="John",
        email="example@a.com",
        password="123",
        role_id=public_role.id,
    )
    created.append(user1)

    user2 = auth.create_user(
        surname="Roe",
        name="Jane",
        email="example2@a.com",
        password="123",
        role_id=editor_role.id,
    )
    created.append(user2)

    user3 = auth.create_user(
        surname="Moe",
        name="Jim",
        email="example3@a.com",
        password="123",
        role_id=admin_role.id,
    )
    created.append(user3)

    user4 = auth.create_user(
        surname="Smith",
        name="Will",
        email="example4@a.com",
        password="123",
        is_admin=True,
        role_id=public_role.id,
    )
    created.append(user4)

    # Sitios
    sitio1 = board.create_sitio(
        nombre="Casa Rosada",
        descripcion_breve="Sede del Gobierno argentino.",
        descripcion_completa=(
            "La Casa Rosada es la sede del Poder Ejecutivo Nacional "
            "y uno de los edificios más emblemáticos de Buenos Aires."
        ),
        ciudad="Buenos Aires",
        provincia="Buenos Aires",
        latitud=-34.6083,
        longitud=-58.37,
        estado_conservacion="Bueno",
        anio_inauguracion=1898,
        categoria="Edificio histórico",
        fecha_registro=datetime.now() - timedelta(days=10),
        visible=True,
        visitas=2,
        puntaje_promedio=3.5,
    )
    created.append(sitio1)

    sitio2 = board.create_sitio(
        nombre="Obelisco",
        descripcion_breve="Símbolo de la Ciudad de Buenos Aires.",
        descripcion_completa=(
            "El Obelisco es un monumento histórico erigido en 1936 "
            "en conmemoración del cuarto centenario de la primera "
            "fundación de la ciudad."
        ),
        ciudad="Buenos Aires",
        provincia="Buenos Aires",
        latitud=-34.6037,
        longitud=-58.3816,
        estado_conservacion="Regular",
        anio_inauguracion=1936,
        categoria="Monumento",
        fecha_registro=datetime.now() - timedelta(days=7),
        visible=True,
        visitas=5,
        puntaje_promedio=4.0,
    )
    created.append(sitio2)

    sitio3 = board.create_sitio(
        nombre="Teatro Colón",
        descripcion_breve="Principal teatro de ópera de Argentina.",
        descripcion_completa=(
            "El Teatro Colón es considerado uno de los mejores teatros "
            "de ópera del mundo, inaugurado en 1908 y ubicado en "
            "el centro de Buenos Aires."
        ),
        ciudad="Buenos Aires",
        provincia="Buenos Aires",
        latitud=-34.6019,
        longitud=-58.3831,
        estado_conservacion="Bueno",
        anio_inauguracion=1908,
        categoria="Teatro",
        fecha_registro=datetime.now() - timedelta(days=20),
        visible=False,
        visitas=10,
        puntaje_promedio=4.7,
    )
    created.append(sitio3)

    sitio4 = board.create_sitio(
        nombre="Museo Moderno",
        descripcion_breve="Colección de arte moderno.",
        descripcion_completa=(
            "Museo con exposiciones temporales y colección permanente "
            "de artistas contemporáneos."
        ),
        ciudad="La Plata",
        provincia="Buenos Aires",
        latitud=-34.9214,
        longitud=-57.9545,
        estado_conservacion="Bueno",
        anio_inauguracion=1950,
        categoria="Museo",
        fecha_registro=datetime.now() - timedelta(days=5),
        visible=True,
        visitas=8,
        puntaje_promedio=4.95,
    )
    created.append(sitio4)

    sitio5 = board.create_sitio(
        nombre="Plaza Nueva",
        descripcion_breve="Plaza céntrica renovada.",
        descripcion_completa="Recientemente remodelada, ideal para eventos",
        ciudad="Rosario",
        provincia="Santa Fe",
        latitud=-32.9468,
        longitud=-60.6393,
        estado_conservacion="Regular",
        anio_inauguracion=2015,
        categoria="Plaza",
        fecha_registro=datetime.now() - timedelta(days=1),
        visible=True,
        visitas=1,
        puntaje_promedio=2.8,
    )
    created.append(sitio5)

    # Tags
    tag1 = board.create_tag(nombre="Histórico", slug="historico")
    tag2 = board.create_tag(nombre="Cultural", slug="cultural")
    tag3 = board.create_tag(nombre="Arquitectura", slug="arquitectura")
    created.extend([tag1, tag2, tag3])

    # Reviews
    review1 = board.create_review(
        user_id=user1.id,
        sitio_id=sitio1.id,
        puntuacion=5,
        texto="Impresionante lugar lleno de historia.",
    )
    review2 = board.create_review(
        user_id=user1.id,
        sitio_id=sitio2.id,
        puntuacion=4,
        texto="Un ícono de la ciudad, aunque un poco concurrido.",
    )
    review3 = board.create_review(
        user_id=user2.id,
        sitio_id=sitio1.id,
        puntuacion=3,
        texto="Interesante, pero esperaba más.",
    )
    created.extend([review1, review2, review3])

    return created
