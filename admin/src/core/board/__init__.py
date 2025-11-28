from datetime import datetime, timezone
from sqlalchemy import func, asc
import math
from src.core.database import db
from src.core.board.sitios import Sitio
from src.core.board.tag import Tag
from src.core.board.sitio_tag import SitioTag
from src.core.auth.user import User
from src.core.board.flags import Flag
from src.core.board.imagen import ImageSite
from src.core.board.sitios_historial import SiteHistory
from src.core.board.favorito import Favorito

# Importar el builder desde el módulo nuevo
from src.core.board.filtros_sitio import build_sitios_query

# Asegura que los modelos del package board se importen (registra mappers)
from src.core.board.review import Review, ReviewStatus
from sqlalchemy.orm import contains_eager


def get_all_sitios():
    """Obtiene todos los sitios no eliminados del sistema.

    Returns:
        list[Sitio]: Lista de instancias de Sitio activas.
    """
    return db.session.query(Sitio).filter(Sitio.eliminado.is_(False)).all()


def get_deleted_sitios():
    """Devuelve todos los sitios marcados como eliminados."""
    return db.session.query(Sitio).filter(Sitio.eliminado.is_(True)).all()


def registrar_historial(sitio_id, user_id, action, details="------"):
    """Registra un evento en el historial de un sitio.

    Args:
        sitio_id (int): ID del sitio afectado.
        user_id (int): ID del usuario que realiza la acción.
        action (str): Descripción breve de la acción.
        details (str, optional): Detalle adicional del evento.
    """
    evento = SiteHistory(
        sitio_id=sitio_id,
        user_id=user_id,
        action=action,
        timestamp=datetime.now(timezone.utc),
        details=details,
    )
    db.session.add(evento)
    db.session.commit()


def get_tags():
    """Obtiene todas las etiquetas registradas.

    Returns:
        list[Tag]: Lista de instancias de Tag.
    """
    return db.session.query(Tag).all()


def count_tags_filtrados(nombre=None):
    """Cuenta la cantidad de etiquetas filtradas por nombre.

    Args:
        nombre (str, optional): Texto parcial a buscar en el nombre.

    Returns:
        int: Cantidad de coincidencias encontradas.
    """
    query = db.session.query(Tag)
    if nombre:
        query = query.filter(Tag.nombre.ilike(f"%{nombre}%"))
    return query.count()


def create_sitio(**kwargs):
    """Crea un nuevo registro de sitio.

    Args:
        **kwargs: Atributos del modelo Sitio.

    Returns:
        Sitio: Instancia creada.
    """
    sitio = Sitio(**kwargs)
    db.session.add(sitio)
    db.session.commit()
    return sitio


def get_sitio_by_id(id):
    """Obtiene un sitio por su ID.

    Args:
        id (int): Identificador del sitio.

    Returns:
        Sitio | None: Sitio encontrado o None si no existe.
    """
    return db.session.query(Sitio).filter(Sitio.id == id).first()


def update_sitio(sitio_id, **kwargs):
    """Actualiza los datos de un sitio existente.

    Args:
        sitio_id (int): ID del sitio a modificar.
        **kwargs: Campos y valores a actualizar.

    Returns:
        Sitio: Sitio actualizado.
    """
    sitio = get_sitio_by_id(sitio_id)
    for key, value in kwargs.items():
        setattr(sitio, key, value)
    db.session.commit()
    return sitio


def delete_sitio(sitio):
    """Marca un sitio como eliminado lógicamente.

    Args:
        sitio (Sitio): Instancia del sitio a eliminar.
    """
    sitio.eliminado = True
    sitio.tags.clear()  # eliminar asociaciones con tags
    db.session.commit()


def get_sitios_filtrados(filtros, limit=12, offset=0):
    """Obtiene una lista de sitios filtrados según criterios específicos.

    Args:
        filtros (dict): Criterios de filtrado para los sitios.
        limit (int, optional): Cantidad máxima de resultados. Por defecto
        es 12.
        offset (int, optional): Desplazamiento para paginación. Por defecto
        es 0.

    Returns:
        list[Sitio]: Lista de sitios que cumplen con los filtros aplicados.
    """
    q = build_sitios_query(filtros)
    return q.limit(limit).offset(offset).all()


def count_sitios_filtrados(filtros):
    """Cuenta la cantidad de sitios únicos que cumplen con los filtros.

    Args:
        filtros (dict): Criterios de filtrado aplicados a la consulta.

    Returns:
        int: Cantidad total de sitios que cumplen los filtros.
    """
    q = build_sitios_query(filtros)
    sub_ids = q.with_entities(Sitio.id).subquery()
    total = db.session.query(func.count()).select_from(sub_ids).scalar()
    return int(total or 0)


def create_tag(**kwargs):
    """Crea una nueva etiqueta (Tag).

    Args:
        **kwargs: Atributos del modelo Tag.

    Returns:
        Tag: Instancia creada.
    """
    tag = Tag(**kwargs)
    db.session.add(tag)
    db.session.commit()
    return tag


def list_tags(
    limit=None, offset=None, sort_by="nombre", order="asc", **kwargs
):
    """Lista etiquetas con soporte de búsqueda, orden y paginación.

    Args:
        limit (int, optional): Cantidad máxima de resultados.
        offset (int, optional): Desplazamiento de resultados.
        sort_by (str, optional): Campo de orden ('nombre' o 'fecha_creacion').
        order (str, optional): Dirección del orden ('asc' o 'desc').
        **kwargs: Filtros adicionales (por ejemplo, nombre).

    Returns:
        list[Tag]: Lista de etiquetas filtradas.
    """
    query = db.session.query(Tag)

    # 🔍 Filtro case-insensitive por nombre (u otros campos)
    for campo, valor in kwargs.items():
        if hasattr(Tag, campo) and valor.strip() != "":
            query = query.filter(
                func.lower(getattr(Tag, campo)).like(f"%{valor.lower()}%")
            )

    # 🔸 Determinar columna de ordenamiento
    if sort_by == "fecha_creacion":
        column = Tag.fecha_creacion
    else:
        column = Tag.nombre

    # 🔸 Aplicar orden (ascendente o descendente)
    if order == "desc":
        query = query.order_by(column.desc())
    else:
        query = query.order_by(column.asc())

    # 🔸 Paginación
    if limit:
        query = query.limit(limit)
    if offset:
        query = query.offset(offset)

    # ✅ Importante: ejecutar la query
    return query.all()


def get_tag_by_id(id):
    """Obtiene una etiqueta por su ID.

    Args:
        id (int): Identificador de la etiqueta.

    Returns:
        Tag | None: Instancia encontrada o None si no existe.
    """
    return db.session.query(Tag).filter(Tag.id == id).first()


def update_tag(tag_id, **kwargs):
    """Actualiza una etiqueta existente.

    Args:
        tag_id (int): ID de la etiqueta a actualizar.
        **kwargs: Campos a modificar.

    Returns:
        Tag: Instancia actualizada.
    """
    tag = get_tag_by_id(tag_id)
    for key, value in kwargs.items():
        setattr(tag, key, value)
    db.session.commit()
    return tag


def delete_tag(tag):
    """Elimina permanentemente una etiqueta de la base de datos.

    Args:
        tag (Tag): Instancia a eliminar.
    """
    db.session.delete(tag)
    db.session.commit()


def existe(nombre):
    """Verifica si existe una etiqueta con el nombre dado.

    Args:
        nombre (str): Nombre de la etiqueta.

    Returns:
        bool: True si existe, False en caso contrario.
    """
    return (
        db.session.query(Tag).filter(Tag.nombre == nombre).first() is not None
    )


def slug_existe(slug):
    """Verifica si existe una etiqueta con el slug dado (case-insensitive).

    Args:
        slug (str): Slug de la etiqueta.

    Returns:
        bool: True si existe, False en caso contrario.
    """
    return (
        db.session.query(Tag)
        .filter(func.lower(Tag.slug) == slug.lower())
        .first()
        is not None
    )


def export_sitios(filtros):
    """Exporta los sitios filtrados junto con sus etiquetas asociadas.

    Args:
        filtros (dict): Criterios de filtrado aplicados a los sitios.

    Returns:
        list[tuple]: Datos tabulares listos para exportar (incluye tags
        concatenados).
    """
    tags_q = (
        db.session.query(SitioTag.sitio_id, func.string_agg(Tag.nombre, " | "))
        .join(Tag, Tag.id == SitioTag.tag_id)
        .group_by(SitioTag.sitio_id)
        .subquery()
    )

    return (
        build_sitios_query(filtros)
        .outerjoin(tags_q, Sitio.id == tags_q.c.sitio_id)
        .with_entities(
            Sitio.id,
            Sitio.nombre,
            Sitio.descripcion_breve,
            Sitio.ciudad,
            Sitio.provincia,
            Sitio.estado_conservacion,
            Sitio.fecha_registro,
            Sitio.latitud,
            Sitio.longitud,
            tags_q.c[1].label("tags"),
        )
    ).all()


def asociar_tag_sitio(sitio, tag):
    """Asocia una etiqueta a un sitio.

    Args:
        sitio (Sitio): Instancia del sitio.
        tag (Tag): Instancia de la etiqueta a asociar.
    """
    if tag not in sitio.tags:
        sitio_tag = SitioTag(sitio_id=sitio.id, tag_id=tag.id)
        db.session.add(sitio_tag)
        db.session.commit()


def get_historial_filtrado(sitio_id, filtros, limit, offset):
    """Obtiene el historial filtrado de un sitio con paginación.

    Args:
        sitio_id (int): ID del sitio.
        filtros (dict): Filtros opcionales (usuario_id, action, fecha_inicio
        fecha_fin).
        limit (int): Cantidad máxima de resultados.
        offset (int): Desplazamiento para paginación.

    Returns:
        tuple[list[SiteHistory], int]: Lista de eventos y total de resultados.
    """
    query = db.session.query(SiteHistory).filter_by(sitio_id=sitio_id)
    if filtros.get("usuario_id"):
        query = query.filter_by(user_id=filtros["usuario_id"])
    if filtros.get("action"):
        query = query.filter_by(action=filtros["action"])
    if filtros.get("fecha_inicio"):
        query = query.filter(SiteHistory.timestamp >= filtros["fecha_inicio"])
    if filtros.get("fecha_fin"):
        query = query.filter(SiteHistory.timestamp <= filtros["fecha_fin"])
    total = query.count()
    historial = (
        query.order_by(SiteHistory.timestamp.desc())
        .limit(limit)
        .offset(offset)
        .all()
    )
    return historial, total


def list_users():
    """Devuelve todos los usuarios registrados.

    Returns:
        list[User]: Lista completa de usuarios.
    """
    return db.session.query(User).all()


def list_acciones_historial():
    """Obtiene las acciones distintas registradas en el historial.

    Returns:
        list[str]: Acciones únicas del historial.
    """
    return db.session.query(SiteHistory.action).distinct().all()


def create_flag(**kwargs):
    """Crea un nuevo flag de sistema.

    Args:
        **kwargs: Campos del modelo Flag.

    Returns:
        Flag: Instancia creada.
    """
    flag = Flag(**kwargs)
    db.session.add(flag)
    db.session.commit()
    return flag


def list_flags():
    """Obtiene todos los flags existentes ordenados por ID.

    Returns:
        list[Flag]: Lista de flags.
    """
    return db.session.query(Flag).order_by(Flag.id).all()


def update_flag(flag):
    """Guarda los cambios realizados en un flag existente.

    Args:
        flag (Flag): Instancia modificada.

    Returns:
        Flag: Instancia actualizada.
    """
    db.session.commit()
    return flag


def get_flag_by_id(id):
    """Obtiene un flag por su ID.

    Args:
        id (int): Identificador del flag.

    Returns:
        Flag | None: Flag encontrado o None si no existe.
    """
    return db.session.query(Flag).filter(Flag.id == id).first()


def get_flag_by_code(code):
    """Obtiene un flag por su código único.

    Args:
        code (str): Código del flag.

    Returns:
        Flag | None: Instancia del flag o None si no existe.
    """
    return db.session.query(Flag).filter(Flag.code == code).first()


def create_image(**kwargs):
    """Crea una nueva imagen asociada a un sitio.

    Args:
        **kwargs: Atributos del modelo ImageSite.

    Returns:
        ImageSite: Instancia de la imagen creada.
    """
    image_site = ImageSite(**kwargs)
    db.session.add(image_site)
    db.session.commit()
    return image_site


def delete_image(id):
    """Elimina permanentemente una imagen de la base de datos.

    Args:
        id (int): ID de la imagen a eliminar.
    """
    img = db.session.query(ImageSite).filter(ImageSite.id == id).first()
    if img:
        db.session.delete(img)
        db.session.commit()


def update_image(id, **kwargs):
    """Actualiza los datos de una imagen existente.

    Args:
        id (int): ID de la imagen a actualizar.
        **kwargs: Campos y valores a modificar.

    Returns:
        ImageSite | None: Imagen actualizada o None si no existe.
    """
    img = db.session.get(ImageSite, id)
    if not img:
        return None
    for key, value in kwargs.items():
        setattr(img, key, value)
    db.session.commit()
    return img


def get_image_by_id(id):
    """Obtiene una imagen por su ID.

    Args:
        id (int): Identificador de la imagen.

    Returns:
        ImageSite | None: Imagen encontrada o None si no existe.
    """
    return db.session.query(ImageSite).filter(ImageSite.id == id).first()


def return_images_by_sitio(sitio_id):
    """Obtiene todas las imágenes de un sitio ordenadas por posición.

    Args:
        sitio_id (int): ID del sitio.

    Returns:
        list[ImageSite]: Lista de imágenes ordenadas por el campo 'order'.
    """
    return (
        db.session.query(ImageSite)
        .filter(ImageSite.sitio_id == sitio_id)
        .order_by(asc(ImageSite.order))
        .all()
    )


def create_review(**kwargs):
    """Crea una nueva reseña (Review).

    Args:
        **kwargs: Campos del modelo Review.

    Returns:
        Review: Instancia creada.
    """
    review = Review(**kwargs)
    db.session.add(review)
    db.session.commit()
    return review


def get_review_by_id(id):
    """Obtiene una reseña activa por su ID.

    Args:
        id (int): Identificador de la reseña.

    Returns:
        Review | None: Instancia encontrada o None si no existe.
    """
    q = (
        db.session.query(Review)
        .join(Review.user)
        .join(Review.sitio)
        .options(contains_eager(Review.user), contains_eager(Review.sitio))
        .filter(Review.id == id, Review.eliminada.is_(False))
    )
    return q.first()


def get_review_by_user_and_site(user_id: int, site_id: int):
    """Obtiene la reseña (no eliminada) de un usuario para un sitio dado.

    Devuelve None si no existe.
    """
    try:
        return (
            db.session.query(Review)
            .filter(
                Review.user_id == int(user_id),
                Review.sitio_id == int(site_id),
                Review.eliminada.is_(False),
            )
            .first()
        )
    except Exception:
        return None


def actualizar_promedio_sitio(sitio_id):
    """Recalcula el promedio de calificaciones de un sitio.

    Args:
        sitio_id (int): ID del sitio a actualizar.

    Returns:
        tuple[float, int]: Promedio y cantidad de reseñas aprobadas.
    """
    resultado = (
        db.session.query(
            func.avg(Review.puntuacion).label("promedio"),
            func.count(Review.id).label("total"),
        )
        .filter(
            Review.sitio_id == sitio_id,
            Review.estado == ReviewStatus.Aprobada,
            Review.eliminada.is_(False),
        )
        .first()
    )

    promedio = float(resultado.promedio) if resultado.promedio else 0.0
    total = int(resultado.total) if resultado.total else 0

    sitio = get_sitio_by_id(sitio_id)
    if sitio:
        sitio.puntaje_promedio = round(promedio, 2)
        db.session.commit()

    return promedio, total


def approve_review(review_id):
    """Aprueba una reseña pendiente.

    Args:
        review_id (int): ID de la reseña a aprobar.

    Raises:
        ValueError: Si la reseña no existe.

    Returns:
        Review: Reseña aprobada.
    """
    review = get_review_by_id(review_id)
    if not review:
        raise ValueError("Reseña no encontrada")
    if getattr(review, "eliminada", False):
        raise ValueError("No se puede aprobar una reseña eliminada")
    if review.estado != ReviewStatus.Pendiente:
        raise ValueError("Solo se pueden aprobar reseñas en estado Pendiente")
    review.estado = ReviewStatus.Aprobada
    actualizar_promedio_sitio(review.sitio_id)
    db.session.commit()
    return review


def reject_review(
    review_id: int, motivo: str, actor_user_id: int | None = None
):
    """Rechaza una reseña indicando un motivo.

    Args:
        review_id (int): ID de la reseña a rechazar.
        motivo (str): Texto explicando la causa del rechazo.
        actor_user_id (int | None, optional): ID del usuario que realiza
        la acción.

    Raises:
        ValueError: Si no se encuentra la reseña o el motivo es inválido.

    Returns:
        Review: Reseña actualizada como rechazada.
    """
    # La validación del motivo se realiza en el archivo validaciones
    motivo = motivo.strip() if isinstance(motivo, str) else motivo
    review = get_review_by_id(review_id)
    if not review:
        raise ValueError("Reseña no encontrada")
    if getattr(review, "eliminada", False):
        raise ValueError("No se puede rechazar una reseña eliminada")
    if review.estado != ReviewStatus.Pendiente:
        raise ValueError("Solo se pueden rechazar reseñas en estado Pendiente")
    review.estado = ReviewStatus.Rechazada
    review.motivo_rechazo = motivo
    db.session.commit()
    return review


def delete_review(review_or_id):
    """Realiza la eliminación lógica de una reseña.

    Acepta la instancia ya obtenida o un ID. Si se pasa la instancia,
    evita un acceso adicional a la base.

    Args:
        review_or_id (Review | int): Instancia o ID de la reseña.

    Raises:
        ValueError: Si la reseña no existe.

    Returns:
        Review: Reseña marcada como eliminada.
    """
    review = (
        review_or_id
        if isinstance(review_or_id, Review)
        else get_review_by_id(int(review_or_id))
    )
    if not review:
        raise ValueError("Reseña no encontrada")
    if getattr(review, "eliminada", False):
        raise ValueError("La reseña ya fue eliminada")
    review.eliminada = True
    actualizar_promedio_sitio(review.sitio_id)
    db.session.commit()
    return review


def list_reviews(filtros: dict, limit: int, offset: int):
    """Obtiene una lista paginada de reseñas con filtros avanzados.

    Args:
        filtros (dict): Filtros opcionales (estado, sitio_id, usuario,
        puntuación, fechas, etc.).
        limit (int): Cantidad máxima de resultados.
        offset (int): Desplazamiento para paginación.

    Returns:
        tuple[list[Review], int]: Lista de reseñas y total de coincidencias.
    """
    q = db.session.query(Review)
    q = q.filter(Review.eliminada.is_(False))
    q = q.join(Review.user).join(Review.sitio)

    # filtros
    if filtros.get("estado"):
        try:
            q = q.filter(Review.estado == ReviewStatus(filtros["estado"]))
        except Exception:
            if filtros["estado"] in ReviewStatus.__members__:
                q = q.filter(Review.estado == ReviewStatus[filtros["estado"]])

    # Filtro por nombre del sitio (preferente)
    if filtros.get("sitio_nombre"):
        txt = f"%{filtros['sitio_nombre']}%"
        q = q.filter(func.lower(Sitio.nombre).like(txt.lower()))
    # Compatibilidad: permitir sitio_id si vino de enlaces anteriores
    elif filtros.get("sitio_id"):
        try:
            q = q.filter(Review.sitio_id == int(filtros["sitio_id"]))
        except ValueError:
            pass

    # filtrar por usuario_id exacto (para "mis reseñas")
    if filtros.get("usuario_id"):
        try:
            q = q.filter(Review.user_id == int(filtros["usuario_id"]))
        except ValueError:
            pass

    if filtros.get("usuario"):
        txt = f"%{filtros['usuario']}%"
        q = q.filter(
            User.email.ilike(txt)
            | User.name.ilike(txt)
            | User.surname.ilike(txt)
        )

    # calificación: exacta o rango
    if filtros.get("calificacion"):
        try:
            q = q.filter(Review.puntuacion == int(filtros["calificacion"]))
        except ValueError:
            pass
    if filtros.get("puntuacion_min"):
        try:
            q = q.filter(Review.puntuacion >= int(filtros["puntuacion_min"]))
        except ValueError:
            pass
    if filtros.get("puntuacion_max"):
        try:
            q = q.filter(Review.puntuacion <= int(filtros["puntuacion_max"]))
        except ValueError:
            pass

    # rango de fechas (se asume que filtros ya pasan datetime o ISO-strings
    # convertidos en la capa que llama)
    if filtros.get("fecha_inicio"):
        q = q.filter(Review.inserted_at >= filtros["fecha_inicio"])
    if filtros.get("fecha_fin"):
        q = q.filter(Review.inserted_at <= filtros["fecha_fin"])

    # indicar a SQLAlchemy que rellene las relaciones desde el JOIN
    q = q.options(contains_eager(Review.user), contains_eager(Review.sitio))

    # orden
    if filtros.get("orden_campo") == "puntuacion":
        orden = (
            Review.puntuacion.desc()
            if filtros.get("orden_direccion", "desc") == "desc"
            else Review.puntuacion.asc()
        )
    else:
        orden = (
            Review.inserted_at.desc()
            if filtros.get("orden_direccion", "desc") == "desc"
            else Review.inserted_at.asc()
        )

    # total (misma lógica que en historial: count sobre la query con
    # filtros aplicados)
    total = q.count()

    items = q.order_by(orden).limit(limit).offset(offset).all()
    return items, total


# Esta función es para la API. La tenemos que adaptar una vez desarrollada
# la api:


def serialize_review(review: Review):
    """Convierte una reseña a diccionario para API/vistas.

    Args:
        review (Review): Instancia de la reseña.

    Returns:
        dict: Representación serializable del objeto Review.
    """
    return {
        "id": review.id,
        "sitio_id": review.sitio_id,
        "sitio_nombre": getattr(review.sitio, "nombre", None),
        "usuario_id": review.user_id,
        "usuario_email": getattr(review.user, "email", None),
        "usuario_alias": (
            (
                (getattr(review.user, "name", "") or "")
                + " "
                + (getattr(review.user, "surname", "") or "")
            )
        ).strip(),
        "puntuacion": review.puntuacion,
        "texto": review.texto,
        "estado": review.estado.value if review.estado else None,
        "motivo_rechazo": review.motivo_rechazo,
        "inserted_at": (
            review.inserted_at.isoformat() if review.inserted_at else None
        ),
    }


def review_states():
    """Devuelve los estados posibles de las reseñas para la UI.
    Returns:
        list[dict]: Lista de pares {'key': nombre_enum, 'label':
        valor_legible}.
    """
    return [{"key": s.name, "label": s.value} for s in ReviewStatus]


def get_sitios_en_radio(lat: float, long: float, radius: float):
    """Devuelve sitios dentro de radius metros desde (lat, long) sin PostGIS.

    Aplica un filtro inicial por bounding box en SQL y luego precisa la
    distancia con Haversine en Python para quedarse solo con los que
    están dentro del radio.
    """
    try:
        lat_f = float(lat)
        lng_f = float(long)
        rad_f = float(radius)
    except Exception:
        return []

    if not (-90.0 <= lat_f <= 90.0) or not (-180.0 <= lng_f <= 180.0):
        return []
    if rad_f <= 0:
        return []

    q = (
        db.session.query(Sitio)
        .filter(Sitio.eliminado.is_(False))
        .filter(Sitio.latitud.isnot(None), Sitio.longitud.isnot(None))
    )

    # Bounding box aproximado
    deg_lat = rad_f / 111_320.0
    cos_lat = math.cos(math.radians(lat_f)) or 0.000001
    deg_lng = rad_f / (111_320.0 * abs(cos_lat))

    min_lat = lat_f - deg_lat
    max_lat = lat_f + deg_lat
    min_lng = lng_f - deg_lng
    max_lng = lng_f + deg_lng

    q = q.filter(
        Sitio.latitud.between(min_lat, max_lat),
        Sitio.longitud.between(min_lng, max_lng),
    )

    candidatos = q.all()

    def haversine_m(a_lat, a_lng, b_lat, b_lng) -> float:
        """Calcula la distancia en metros entre dos puntos geográficos.

        Utiliza la fórmula de Haversine para calcular la distancia del gran
        círculo entre dos puntos en la superficie de la Tierra dados por sus
        coordenadas de latitud y longitud.

        Args:
            a_lat (float): Latitud del primer punto en grados.
            a_lng (float): Longitud del primer punto en grados.
            b_lat (float): Latitud del segundo punto en grados.
            b_lng (float): Longitud del segundo punto en grados.

        Returns:
            float: Distancia en metros entre los dos puntos.
        """
        R = 6_371_000.0  # Radio de la Tierra en metros
        dlat = math.radians(b_lat - a_lat)
        dlon = math.radians(b_lng - a_lng)
        la1 = math.radians(a_lat)
        la2 = math.radians(b_lat)
        h = (
            math.sin(dlat / 2) ** 2
            + math.cos(la1) * math.cos(la2) * math.sin(dlon / 2) ** 2
        )
        return 2 * R * math.asin(math.sqrt(h))

    # Precisión final por distancia real
    dentro = []
    for s in candidatos:
        try:
            d = haversine_m(lat_f, lng_f, s.latitud, s.longitud)
            if d <= rad_f:
                dentro.append(s)
        except Exception:
            continue

    return dentro


def is_favorito(sitio_id: int, user_id: int) -> bool:
    """Verifica si un sitio es favorito para un usuario dado.

    Args:
        sitio_id (int): ID del sitio.
        user_id (int): ID del usuario.

    Returns:
        bool: True si el sitio es favorito del usuario,False en caso contrario.
    """
    favorito = (
        db.session.query(Favorito)
        .filter(Favorito.sitio_id == sitio_id, Favorito.user_id == user_id)
        .first()
    )
    return favorito is not None


def add_favorito(sitio_id: int, user_id: int) -> bool:
    """Agrega un sitio a favoritos si no existe.

    Args:
        sitio_id (int): ID del sitio.
        user_id (int): ID del usuario.

    Returns:
        bool: True si se agregó, False si ya existía.
    """
    favorito = (
        db.session.query(Favorito)
        .filter(Favorito.sitio_id == sitio_id, Favorito.user_id == user_id)
        .first()
    )

    if favorito:
        return False

    nuevo_favorito = Favorito(sitio_id=sitio_id, user_id=user_id)
    db.session.add(nuevo_favorito)
    db.session.commit()
    return True


def remove_favorito(sitio_id: int, user_id: int) -> bool:
    """Elimina un sitio de favoritos.

    Args:
        sitio_id (int): ID del sitio.
        user_id (int): ID del usuario.

    Returns:
        bool: True si se eliminó, False si no existía.
    """
    favorito = (
        db.session.query(Favorito)
        .filter(Favorito.sitio_id == sitio_id, Favorito.user_id == user_id)
        .first()
    )

    if not favorito:
        return False

    db.session.delete(favorito)
    db.session.commit()
    return True


def get_favoritos_by_user(
    user_id: int, limit: int, offset: int, only_visible: bool = False
) -> list[Sitio]:
    """Obtiene la lista de sitios favoritos de un usuario.

    Args:
        user_id (int): ID del usuario.
        only_visible (bool): Si es True, filtra sólo sitios visibles.

    Returns:
        list[Sitio]: Lista de sitios favoritos del usuario.
    """
    query = (
        db.session.query(Sitio)
        .join(Favorito, Favorito.sitio_id == Sitio.id)
        .filter(Favorito.user_id == user_id, Sitio.eliminado.is_(False))
    )
    if only_visible and hasattr(Sitio, "visible"):
        query = query.filter(Sitio.visible.is_(True))

    favoritos = (
        query.order_by(asc(Sitio.nombre)).limit(limit).offset(offset).all()
    )
    return favoritos


def count_favoritos_by_user(user_id, only_visible: bool = False):
    """Cuenta el total de favoritos de un usuario.

    Args:
        user_id (int): ID del usuario.
        only_visible (bool): Si True, cuenta sólo los visibles.

    Returns:
        int: Cantidad total de favoritos (según el filtro).
    """
    q = db.session.query(Favorito).filter_by(user_id=user_id)
    if only_visible and hasattr(Sitio, "visible"):
        q = q.join(Sitio, Favorito.sitio_id == Sitio.id).filter(
            Sitio.eliminado.is_(False), Sitio.visible.is_(True)
        )
        return q.count()
    return q.count()


def incrementar_visitas(sitio):
    """Incrementa el contador de visitas de un sitio.

    Args:
        sitio (Sitio): Instancia del sitio a actualizar.

    Returns:
        Sitio: Sitio actualizado con visitas incrementadas.
    """
    if sitio and not sitio.eliminado:
        sitio.visitas = (sitio.visitas or 0) + 1
        db.session.commit()
    return sitio
