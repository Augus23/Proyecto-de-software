from datetime import datetime, timezone
from sqlalchemy import asc, desc, or_, func
from src.core.database import db
from src.core.board.sitios import Sitio
from src.core.board.tag import Tag
from src.core.board.sitio_tag import SitioTag
from src.core.auth.user import User
from src.core.board.flags import Flag
from src.core.board.sitios_historial import SiteHistory

# Asegura que los modelos del package board se importen (registra mappers)
from src.core.board.review import Review, ReviewStatus
from sqlalchemy.orm import contains_eager


def get_all_sitios():
    return db.session.query(Sitio).filter(Sitio.eliminado.is_(False)).all()


def get_deleted_sitios():
    """Devuelve todos los sitios marcados como eliminados."""
    return db.session.query(Sitio).filter(Sitio.eliminado.is_(True)).all()


def registrar_historial(sitio_id, user_id, action, details="------"):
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
    return db.session.query(Tag).all()


def count_tags_filtrados(nombre=None):
    query = db.session.query(Tag)
    if nombre:
        query = query.filter(Tag.nombre.ilike(f"%{nombre}%"))
    return query.count()


def create_sitio(**kwargs):
    sitio = Sitio(**kwargs)
    db.session.add(sitio)
    db.session.commit()
    return sitio


def get_sitio_by_id(id):
    return db.session.query(Sitio).filter(Sitio.id == id).first()


def update_sitio(sitio_id, **kwargs):
    sitio = get_sitio_by_id(sitio_id)
    for key, value in kwargs.items():
        setattr(sitio, key, value)
    db.session.commit()
    return sitio


def delete_sitio(sitio):
    sitio.eliminado = True
    db.session.commit()


def build_sitios_query(filtros):
    """
    Construye la query base aplicando filtros.
    - tags: acepta "1,2" ó ["1","cultural"] ó "cultural,historico"
    - para tags usamos subquery (Sitio.id IN (subq)) para evitar DISTINCT ON
      vs ORDER BY issues.
    """
    query = db.session.query(Sitio).filter(Sitio.eliminado.is_(False))

    # filtros simples
    if filtros.get("ciudad"):
        query = query.filter(Sitio.ciudad.ilike(f"%{filtros['ciudad']}%"))
    if filtros.get("provincia"):
        query = query.filter(Sitio.provincia == filtros["provincia"])
    if filtros.get("estado"):
        query = query.filter(Sitio.estado_conservacion == filtros["estado"])
    if filtros.get("fecha_desde"):
        try:
            fecha_desde = datetime.strptime(
                filtros["fecha_desde"], "%Y-%m-%d"
            ).date()
            query = query.filter(Sitio.fecha_registro >= fecha_desde)
        except Exception:
            pass
    if filtros.get("fecha_hasta"):
        try:
            fecha_hasta = datetime.strptime(
                filtros["fecha_hasta"], "%Y-%m-%d"
            ).date()
            query = query.filter(Sitio.fecha_registro <= fecha_hasta)
        except Exception:
            pass
    if filtros.get("visible") in ("1", "true", "on", True):
        query = query.filter(Sitio.visible.is_(True))

    # texto libre en nombre o descripcion breve
    if filtros.get("texto"):
        query = query.filter(
            or_(
                Sitio.nombre.ilike(f"%{filtros['texto']}%"),
                Sitio.descripcion_breve.ilike(f"%{filtros['texto']}%"),
            )
        )

    # --- tags: construir subquery de sitio_ids para filtrar por Sitio.id IN
    #  (subq) ---
    tags_raw = filtros.get("tags")
    if tags_raw:
        # normalizar a lista de strings
        if isinstance(tags_raw, str):
            tags_list = [t.strip() for t in tags_raw.split(",") if t.strip()]
        elif isinstance(tags_raw, (list, tuple)):
            tags_list = [str(t).strip() for t in tags_raw if str(t).strip()]
        else:
            tags_list = []

        tag_ids = []
        tag_slugs = []
        for t in tags_list:
            if str(t).isdigit():
                try:
                    tag_ids.append(int(t))
                except Exception:
                    continue
            else:
                tag_slugs.append(t)

        if tag_ids or tag_slugs:
            subq = db.session.query(SitioTag.sitio_id).join(
                Tag, Tag.id == SitioTag.tag_id
            )
            conds = []
            if tag_ids:
                conds.append(Tag.id.in_(tag_ids))
            if tag_slugs:
                lower_slugs = [s.lower() for s in tag_slugs]
                conds.append(func.lower(Tag.slug).in_(lower_slugs))
                conds.append(func.lower(Tag.nombre).in_(lower_slugs))
            subq = subq.filter(or_(*conds)).subquery()
            query = query.filter(
                Sitio.id.in_(db.session.query(subq.c.sitio_id))
            )
    # --- fin tags ---

    # Orden por defecto o según filtros['order_by']
    order_by = (
        filtros.get("order_by") or filtros.get("orden_campo") or "latest"
    ).lower()
    if order_by == "popular":
        query = query.order_by(
            func.coalesce(Sitio.visitas, 0).desc(), Sitio.fecha_registro.desc()
        )
    elif order_by == "best" or order_by == "mejor":
        query = query.order_by(
            func.coalesce(Sitio.puntaje_promedio, 0).desc(),
            Sitio.fecha_registro.desc(),
        )
    elif order_by == "name_asc":
        query = query.order_by(asc(Sitio.nombre))
    elif order_by == "name_desc":
        query = query.order_by(desc(Sitio.nombre))
    else:
        # latest por defecto
        query = query.order_by(Sitio.fecha_registro.desc())

    return query


def get_sitios_filtrados(filtros, limit=12, offset=0):
    q = build_sitios_query(filtros)
    return q.limit(limit).offset(offset).all()


def count_sitios_filtrados(filtros):
    """
    Cuenta resultados únicos aplicando los mismos filtros.
    Hacemos una subquery que selecciona los ids y contamos sobre ella
    para evitar duplicados.
    """
    q = build_sitios_query(filtros)
    sub_ids = q.with_entities(Sitio.id).subquery()
    total = db.session.query(func.count()).select_from(sub_ids).scalar()
    return int(total or 0)


def create_tag(**kwargs):
    tag = Tag(**kwargs)
    db.session.add(tag)
    db.session.commit()
    return tag


def list_tags(
    limit=None, offset=None, sort_by="nombre", order="asc", **kwargs
):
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
    return db.session.query(Tag).filter(Tag.id == id).first()


def update_tag(tag_id, **kwargs):
    tag = get_tag_by_id(tag_id)
    for key, value in kwargs.items():
        setattr(tag, key, value)
    db.session.commit()
    return tag


def delete_tag(tag):
    db.session.delete(tag)
    db.session.commit()


def existe(nombre):
    return (
        db.session.query(Tag).filter(Tag.nombre == nombre).first() is not None
    )


def slug_existe(slug):
    return (
        db.session.query(Tag)
        .filter(func.lower(Tag.slug) == slug.lower())
        .first()
        is not None
    )


def export_sitios(filtros):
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


def asociar_tag_sitio(sitio, tag, user_id=None):
    if tag not in sitio.tags:
        sitio_tag = SitioTag(sitio_id=sitio.id, tag_id=tag.id)
        db.session.add(sitio_tag)
        db.session.commit()

        # Registrar en el historial del sitio
        registrar_historial(
            sitio.id,
            user_id,
            "Tag agregado",
            details=f"Tag '{tag.nombre}' agregado al sitio.",
        )


def get_historial_filtrado(sitio_id, filtros, limit, offset):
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
    return db.session.query(User).all()


def list_acciones_historial():
    return db.session.query(SiteHistory.action).distinct().all()


def create_flag(**kwargs):
    flag = Flag(**kwargs)
    db.session.add(flag)
    db.session.commit()
    return flag


def list_flags():
    return db.session.query(Flag).order_by(Flag.id).all()


def update_flag(flag):
    db.session.commit()
    return flag


def get_flag_by_id(id):
    return db.session.query(Flag).filter(Flag.id == id).first()


def get_flag_by_code(code):
    return db.session.query(Flag).filter(Flag.code == code).first()


def create_review(**kwargs):
    review = Review(**kwargs)
    db.session.add(review)
    db.session.commit()
    return review


def get_review_by_id(id):
    return (
        db.session.query(Review)
        .filter(Review.id == id, Review.eliminada.is_(False))
        .first()
    )


def approve_review(review_id):
    review = get_review_by_id(review_id)
    if not review:
        raise ValueError("Review no encontrada")
    review.estado = ReviewStatus.Aprobada
    db.session.commit()
    return review


def reject_review(
    review_id: int, motivo: str, actor_user_id: int | None = None
):
    if not motivo or not motivo.strip():
        raise ValueError("Motivo de rechazo obligatorio")
    motivo = motivo.strip()
    if len(motivo) > 200:
        raise ValueError("Motivo demasiado largo (máx. 200 caracteres)")
    review = get_review_by_id(review_id)
    if not review:
        raise ValueError("Review no encontrada")
    review.estado = ReviewStatus.Rechazada
    review.motivo_rechazo = motivo
    db.session.commit()
    return review


def delete_review(review_id):
    review = get_review_by_id(review_id)
    if not review:
        raise ValueError("Review no encontrada")
    review.eliminada = True
    db.session.commit()
    return review


def list_reviews(filtros: dict, limit: int, offset: int):
    """
    Devuelve (items, total)
    filtros esperados (opcionales): estado, sitio_id, usuario, calificacion,
    puntuacion_min, puntuacion_max, fecha_inicio, fecha_fin, orden_campo,
    orden_direccion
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

    if filtros.get("sitio_id"):
        try:
            q = q.filter(Review.sitio_id == int(filtros["sitio_id"]))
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
    """Convierte Review a dict para vista/API."""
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


# Esto es para obtener más fácilmente los estados en la UI. Si no lo uso sacar
def review_states():
    """Devuelve lista de estados para select en UI: [{'key': 'Pendiente',
    'label':'Pendiente'}, ...]"""
    return [{"key": s.name, "label": s.value} for s in ReviewStatus]
