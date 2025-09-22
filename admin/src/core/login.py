from src.core.database import Base
from src.core.board import database

def existo(email,password):
    user = database.iniciar_sesion(email, password)
    return user