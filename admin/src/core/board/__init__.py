from datetime import datetime, timezone
from sqlalchemy import asc, desc, or_
from src.core.database import db
from src.core.board.sitios import Sitio
from src.core.board.tag import Tag
from src.core.board.sitios_historial import SiteHistory
from src.core.board.sitio_tag import SitioTag
from src.core.auth.user import User
from sqlalchemy import func   
from src.core.board.flags import Flag
from src.core.board.imagen import ImageSite 

def get_all_sitios():
    return db.session.query(Sitio).filter(Sitio.eliminado.is_(False)).all()

def registrar_historial(sitio_id, user_id, action, details="------"):
    evento = SiteHistory(
        sitio_id=sitio_id,
        user_id=user_id,
        action=action,
        timestamp=datetime.now(timezone.utc),
        details=details
    )
    db.session.add(evento)
    db.session.commit()

def get_tags():
    return db.session.query(Tag).all()

def count_tags_filtrados(nombre=None):
    query = db.session.query(Tag)
    if (nombre):
        query = query.filter(Tag.nombre.ilike(f"%{nombre}%"))
    return query.count()

def create_sitio(**kwargs):
    sitio= Sitio(**kwargs)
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
    # Arma la query con los filtros necesarios
    query = db.session.query(Sitio)
    query = query.filter(Sitio.eliminado.is_(False))

    if filtros["ciudad"]:
        query = query.filter(Sitio.ciudad.ilike(f"%{filtros['ciudad']}%"))
    if filtros["provincia"]:
        query = query.filter(Sitio.provincia == filtros["provincia"])
    if filtros["estado"]:
        query = query.filter(Sitio.estado_conservacion == filtros["estado"])
    if filtros["fecha_desde"]:
        fecha_desde = datetime.strptime(filtros["fecha_desde"], "%Y-%m-%d").date()
        query = query.filter(Sitio.fecha_registro >= fecha_desde)
    if filtros["fecha_hasta"]:
        fecha_hasta = datetime.strptime(filtros["fecha_hasta"], "%Y-%m-%d").date()
        query = query.filter(Sitio.fecha_registro <= fecha_hasta)
    if filtros["visible"] == "on":
        query = query.filter(Sitio.visible.is_(True))

    # Filtro de texto libre en nombre o descripcion breve
    if filtros["texto"]:
        query = query.filter(
            or_(
                Sitio.nombre.ilike(f"%{filtros['texto']}%"),
                Sitio.descripcion_breve.ilike(f"%{filtros['texto']}%")
            )
        )

   # --- Filtro por tags ---
    if filtros["tags"]:
        query = query.join(Sitio.sitio_tags)  # Usamos la relación Sitio.sitio_tags para hacer el join con la tabla intermedia
        query = query.join(Tag)  # Join con la tabla Tag
        query = query.filter(Tag.id.in_(filtros["tags"])).distinct()  # Filtramos por los tags seleccionados

    # Ordenar segun el campo (nomb/desc) y direccion (asc/desc) 
    campo = filtros["orden_campo"]
    direccion = filtros["orden_direccion"]

    if campo == "nombre":
        orden = asc(Sitio.nombre) if direccion == "asc" else desc(Sitio.nombre)
    elif campo == "ciudad":
        orden = asc(Sitio.ciudad) if direccion == "asc" else desc(Sitio.ciudad)
    else:  # default = fecha_registro
        orden = asc(Sitio.fecha_registro) if direccion == "asc" else desc(Sitio.fecha_registro)

    query = query.order_by(orden)
    return query


def get_sitios_filtrados(filtros, limit, offset):
    return build_sitios_query(filtros).limit(limit).offset(offset).all()


def count_sitios_filtrados(filtros):
    return build_sitios_query(filtros).count()

def create_tag(**kwargs):
    tag = Tag(**kwargs)
    db.session.add(tag)
    db.session.commit()
    return tag

def list_tags(limit=None, offset=None, sort_by="nombre", order="asc", **kwargs):
    query = db.session.query(Tag)

    # 🔍 Filtro case-insensitive por nombre (u otros campos)
    for campo, valor in kwargs.items():
        if hasattr(Tag, campo) and valor.strip() != "":
            query = query.filter(func.lower(getattr(Tag, campo)).like(f"%{valor.lower()}%"))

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
    return db.session.query(Tag).filter(Tag.nombre == nombre).first() is not None

def slug_existe(slug):
    return db.session.query(Tag).filter(func.lower(Tag.slug) == slug.lower()).first() is not None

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
            tags_q.c[1].label("tags")
        )
    ).all()

def asociar_tag_sitio(sitio, tag, user_id=None):
    if tag not in sitio.tags:
        sitio_tag = SitioTag(sitio_id=sitio.id, tag_id=tag.id)
        db.session.add(sitio_tag)
        db.session.commit()

        #Registrar en el historial del sitio
        registrar_historial(
            sitio.id,
            user_id,
            "Tag agregado",
            details=f"Tag '{tag.nombre}' agregado al sitio."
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
    historial = query.order_by(SiteHistory.timestamp.desc()).limit(limit).offset(offset).all()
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

def create_image(**kwargs):
    image_site = ImageSite(**kwargs)
    db.session.add(image_site)
    db.session.commit()
    return image_site

def delete_image(id):
    img = db.session.query(ImageSite).filter(ImageSite.id == id).first()
    if img:
        db.session.delete(img)
        db.session.commit()

def update_image(id, **kwargs):
    img = db.session.get(ImageSite, id)
    if not img:
        return None
    for key, value in kwargs.items():
        setattr(img, key, value)
    db.session.commit()
    return img

def get_image_by_id(id):
    return db.session.query(ImageSite).filter(ImageSite.id == id).first()

def return_images_by_sitio(sitio_id):
    return db.session.query(ImageSite).filter(ImageSite.sitio_id == sitio_id).order_by(asc(ImageSite.order)).all()