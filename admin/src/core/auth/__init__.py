from src.core.database import db
from src.core.auth.user import User

def list_users(order='asc', **kwargs):
    order_fn = User.inserted_at.asc() if order == "asc" else User.inserted_at.desc()
    return db.session.query(User).filter_by(**kwargs).order_by(order_fn).all()
    
def create_user(**kwargs):
    user= User(**kwargs)
    db.session.add(user)
    db.session.commit()
    return user

def delete_user(user):
    db.session.delete(user)
    db.session.commit()

def iniciar_sesion(email, password):
    user = db.session.query(User).filter_by(email=email).first()
    if user and user.check_password(password):
        return user
    return None

def get_user_by_id(user_id):
    return db.session.query(User).filter_by(id=user_id).first()

def editar_usuario(user_id, **kwargs):
    user = get_user_by_id(user_id)
    for key, value in kwargs.items():
        setattr(user, key, value)
    db.session.commit()
    return user
