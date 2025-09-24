from src.core.database import db
from src.core.board.sitios import Sitio

def get_all_sitios():
    return db.session.query(Sitio).all()

def create_sitio(**kwargs):
    sitio= Sitio(**kwargs)
    db.session.add(sitio)
    db.session.commit()
    return sitio
