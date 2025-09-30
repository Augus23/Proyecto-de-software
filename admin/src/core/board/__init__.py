from datetime import datetime
from src.core.database import db
from src.core.board.sitios import Sitio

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

