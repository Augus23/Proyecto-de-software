from src.core.database import db
from src.core.board.sitios import Sitio

def get_all_sitios():
    return db.session.query(Sitio).all()

def get_sitios_paginados(limit: int, offset: int):
    return db.session.query(Sitio).order_by(Sitio.id).limit(limit).offset(offset).all()

def count_sitios():
    return db.session.query(Sitio).count()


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
