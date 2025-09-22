from flask import session

def is_admin(session):
    user = current_user(session)
    return user is not None and user.is_admin

def is_authenticated(session):
    return session.get("user_id") != None