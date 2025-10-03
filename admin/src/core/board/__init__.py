from datetime import datetime, timezone
from sqlalchemy import asc, desc, or_
from src.core.database import db
from src.core.board.sitios import Sitio
from src.core.board.tag import Tag
from src.core.board.sitios_historial import SiteHistory
from src.core.board.sitio_tag import SitioTag   
from src.core.auth.user import User

def get_all_sitios():
    return db.session.query(Sitio).all()

def registrar_historial(sitio_id, user_id, action, details=None):
    evento = SiteHistory(
        sitio_id=sitio_id,
        user_id=user_id,
        action=action,
        timestamp=datetime.now(timezone.utc),
        details=details
    )
    db.session.add(evento)
    db.session.commit()

def create_sitio(**kwargs):
    sitio= Sitio(**kwargs)
    db.session.add(sitio)
    db.session.commit()
    registrar_historial(sitio.id, kwargs.get("user_id"), "Creación")
    return sitio

def get_sitio_by_id(id):
    return db.session.query(Sitio).filter(Sitio.id == id).first()

def update_sitio(sitio_id, **kwargs):
    sitio = get_sitio_by_id(sitio_id)
    for key, value in kwargs.items():
        setattr(sitio, key, value)
    db.session.commit()
    registrar_historial(sitio.id, kwargs.get("user_id"), "Edición") 
    return sitio

def delete_sitio(sitio, user_id):    #ver cómo registrar el usuario que lo elimina. agarrar de la sesión?
    db.session.delete(sitio)
    db.session.commit()
    registrar_historial(sitio.id, user_id, "Eliminación")

def build_sitios_query(filtros):
    # Arma la query con los filtros necesarios
    query = db.session.query(Sitio)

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

def list_tags(order="asc",**kwargs):
    order_func = Tag.fecha_creacion.asc() if order == "asc" else Tag.fecha_creacion.desc()
    return db.session.query(Tag).filter_by(**kwargs).order_by(order_func).all()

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