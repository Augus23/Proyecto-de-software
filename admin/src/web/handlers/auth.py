from flask import session,abort
from src.core import auth
from src.core.auth.user import User
from functools import wraps


def is_admin(session):
    usuario = session.get("user_id")
    User = auth.get_user_by_id(usuario)
    if User == None:
        return False
    return User.role == "admin"

def is_authenticated(session):
    return session.get("user_id") != None

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user_id = session.get("user_id")
        user_obj = auth.get_user_by_id(user_id)
        if not user_obj or user_obj.role != "admin":
            abort(401)  # lanza error 401 si no es admin
        return f(*args, **kwargs)
    return decorated