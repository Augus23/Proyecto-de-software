from src.core.database import db
from src.core.board.user import User

def list_users():
    return db.session.query(User).all()

def create_user(**kwargs):
    user= User(**kwargs)
    db.session.add(user)
    db.session.commit()
<<<<<<< HEAD
    return user

def iniciar_sesion(email, password):
    user = User.query.filter_by(email=email, password=password).first()
    return user
=======
    return user
>>>>>>> development
