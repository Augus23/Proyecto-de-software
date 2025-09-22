from flask import session

def is_authenticated(session):
    return session.get("user_id") != None