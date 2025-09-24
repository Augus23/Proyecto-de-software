from src.core.database import db
from src.core.board.user import User
from src.core.board.sitios import Sitio

def list_users():
    return db.session.query(User).all()

def create_user(**kwargs):
    user= User(**kwargs)
    db.session.add(user)
    db.session.commit()
    return user

def iniciar_sesion(email, password):
    return db.session.query(User).filter_by(email=email, password=password).first()

def get_user_by_id(user_id):
    return db.session.query(User).filter_by(id=user_id).first()


def get_all_sitios():
    return db.session.query(Sitio).all()

def create_sitio(**kwargs):
    sitio= Sitio(**kwargs)
    db.session.add(sitio)
    db.session.commit()
    return sitio