from src.core.database import db
from src.core.board import Issue

def list_issues():
    return db.session.query(Issue).all()

def create_issue(**kwargs):
    issue = Issue(**kwargs)
    db.session.add(issue)
    db.session.commit()
    return user

def iniciar_sesion(email, password):
    user = User.query.filter_by(email=email, password=password).first()
    return user
