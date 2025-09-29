from flask import Flask, render_template, Blueprint, request, flash, redirect, url_for      
from src.core import board
import math
from src.core.board import validaciones

bp = Blueprint("gestion_sitios", __name__, url_prefix="/gestion_sitios")

@bp.route("/")
def listar_sitios():
    page = request.args.get('page', 1, type=int)
    ciudad = request.args.get('ciudad', '').strip()  # ← capturamos filtro
    PER_PAGE = 25
    offset = (page - 1) * PER_PAGE

    # Traigo los sitios filtrados con paginación
    sitios = board.get_sitios_paginados(limit=PER_PAGE, offset=offset, ciudad=ciudad)

    # Traigo el total filtrado para calcular páginas
    total = board.count_sitios(ciudad=ciudad)
    total_pages = math.ceil(total / PER_PAGE) if total > 0 else 1

    return render_template(
        "gestion_sitios/listar.html",
        sitios=sitios,
        page=page,
        total_pages=total_pages,
        ciudad=ciudad,           # ← lo pasamos para mantener el input
        total_resultados=total   # opcional: mostrar “X resultados encontrados”
    )



@bp.get("/crear_sitio")
def create():
    return render_template("gestion_sitios/create.html")

@bp.post("/")
def store():
    data = request.form.to_dict()
    data["visible"] = "visible" in request.form

    errores = validaciones.validar_sitio(data)

    if errores:
        for e in errores:
            flash(e, "error")
        return render_template("gestion_sitios/create.html", sitio=data)

    board.create_sitio(**data)
    flash('El sitio ha sido creado exitosamente', 'success')
    return redirect(url_for("gestion_sitios.listar_sitios"))

@bp.get("/editar_sitio/<int:id>")
def edit(id):
    sitio = board.get_sitio_by_id(id)
    return render_template("gestion_sitios/edit.html", sitio=sitio)

@bp.post("/actualizar_sitio/<int:id>")
def edit_confirm(id):
    data = request.form.to_dict()
    data["visible"] = "visible" in request.form

    errores = validaciones.validar_sitio(data)

    if errores:
        for e in errores:
            flash(e, "error")
        return render_template("gestion_sitios/edit.html", sitio={**data, "id": id})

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