from flask import flash, session, redirect,url_for
from functools import wraps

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