from datetime import datetime
from src.core.database import db
from src.core.board.sitios import Sitio
from src.core.board.tag import Tag
from src.core.board.flags import Flag

def get_all_sitios():
    return db.session.query(Sitio).all()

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
        if key == "tags":
            continue  # Ignora el campo tags
        setattr(sitio, key, value)
    db.session.commit()
    return sitio

def delete_sitio(sitio):
    db.session.delete(sitio)
    db.session.commit()

def build_sitios_query(filtros):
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

def get_flag_by_name(name):
    return db.session.query(Flag).filter(Flag.name == name).first()