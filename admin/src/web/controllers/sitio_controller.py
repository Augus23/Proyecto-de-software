from flask import Flask, render_template, Blueprint
from src.core.board import get_all_sitios

bp = Blueprint("gestion_sitios", __name__, url_prefix="/gestion_sitios")

@bp.route("/")
def listar_sitios():
    sitios = get_all_sitios()   # <- Trae los datos del modelo
    return render_template("gestion_sitios/listar.html", sitios=sitios)

