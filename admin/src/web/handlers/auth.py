from flask import session,abort
from src.core import auth
from src.core.auth.user import User

def is_authenticated(session):
    return session.get("user_id") != None