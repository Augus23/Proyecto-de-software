from flask import Flask, render_template, Blueprint, request, flash, redirect, url_for
from src.core import board
import math
from src.core.board import validaciones
from src.web.handlers.auth import has_permission

bp = Blueprint("gestion_sitios", __name__, url_prefix="/gestion_sitios")

@bp.route("/")
@has_permission(permiso_code='site_index')
def listar_sitios():
    page = request.args.get('page', 1, type=int)
    PER_PAGE = 25
    offset = (page - 1) * PER_PAGE

    filtros = {
        "ciudad": request.args.get("ciudad", "").strip(),
        "provincia": request.args.get("provincia", "").strip(),
        "estado": request.args.get("estado", "").strip(),
        "fecha_desde": request.args.get("fecha_desde", "").strip(),
        "fecha_hasta": request.args.get("fecha_hasta", "").strip(),
        "visible": request.args.get("visible", "").strip()
    }

    sitios = board.get_sitios_filtrados(
        filtros=filtros,
        limit=PER_PAGE,
        offset=offset
    )

    total = board.count_sitios_filtrados(filtros=filtros)
    total_pages = math.ceil(total / PER_PAGE)

    return render_template(
        "gestion_sitios/listar.html",
        sitios=sitios,
        page=page,
        total_pages=total_pages,
        filtros=filtros, 
        total=total # 👈 lo pasamos al template
    )


@bp.get("/crear_sitio")
@has_permission(permiso_code='site_new')
def create():
    return render_template("gestion_sitios/create.html")

@bp.post("/")
@has_permission(permiso_code='site_new')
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
@has_permission(permiso_code='site_update')
def edit(id):
    sitio = board.get_sitio_by_id(id)
    return render_template("gestion_sitios/edit.html", sitio=sitio)

@bp.post("/actualizar_sitio/<int:id>")
@has_permission(permiso_code='site_update')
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
@has_permission(permiso_code='site_destroy')
def delete(id):
    sitio = board.get_sitio_by_id(id)
    if sitio:
        board.delete_sitio(sitio)
        flash('Sitio eliminado exitosamente', 'success')
    else:
        flash('Sitio no encontrado', 'error')
    return redirect(url_for('gestion_sitios.listar_sitios'))