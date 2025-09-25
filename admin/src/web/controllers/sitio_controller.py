from flask import Flask, render_template, Blueprint, request, flash, redirect, url_for      
from src.core import board

bp = Blueprint("gestion_sitios", __name__, url_prefix="/gestion_sitios")

@bp.route("/")
def listar_sitios():
    sitios = board.get_all_sitios()   # <- Trae los datos del modelo
    return render_template("gestion_sitios/listar.html", sitios=sitios)

@bp.get("/crear_sitio")
def create():
    return render_template("gestion_sitios/create.html")

@bp.post("/")
def store():
    data = request.form.to_dict()
     # Convertir el valor del checkbox a booleano
    data["visible"] = "visible" in request.form
    board.create_sitio(**data)
    flash('El sitio ha sido creado exitosamente', 'success')
    return redirect(url_for("gestion_sitios.listar_sitios"))

@bp.get("/editar_sitio/<int:id>")
def edit(id):
    sitio = board.get_sitio_by_id(id)
    return render_template("gestion_sitios/edit.html", sitio=sitio)

@bp.post("/actualizar_sitio/<int:id>")
def edit_confirm(id):
    # Convertir el valor del checkbox a booleano
    data = request.form.to_dict()
    data["visible"] = "visible" in request.form
    board.update_sitio(id, **data)
    flash('El sitio ha sido actualizado exitosamente', 'success')
    return redirect(url_for("gestion_sitios.listar_sitios"))

@bp.post('/eliminar/<int:id>')
def delete(id):
    sitio = board.get_sitio_by_id(id)
    if sitio:
        board.delete_sitio(sitio)
        flash('Sitio eliminado exitosamente', 'success')
    else:
        flash('Sitio no encontrado', 'error')
    return redirect(url_for('gestion_sitios.listar_sitios'))