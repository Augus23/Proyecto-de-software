from flask import flash, session, redirect,url_for
from functools import wraps
from src.core import auth
from src.core.auth import User

def is_authenticated(session):
    return session.get("user_id") != None

def login_required(f):
    @wraps(f)
    def decorated_functions(*args,**kwargs):
        if not is_authenticated(session):
            flash("Por favor, inicie sesión para acceder a esta página.", "error")
            return redirect(url_for("login.formulario"))
        return f(*args,**kwargs)
    return decorated_functions

def has_permission(permiso_code):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user = auth.get_user_by_id(session.get("user_id"))
            if user.is_admin:
                return f(*args, **kwargs)
            if not auth.permission(user.role_id, permiso_code):
                flash("No tiene permiso para acceder a esta página.", "error")
                return redirect(url_for("home"))
            return f(*args, **kwargs)
        return decorated_function
    return decorator