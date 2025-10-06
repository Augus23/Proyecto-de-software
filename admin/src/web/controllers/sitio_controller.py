from flask import Flask, render_template, Blueprint, request, flash, redirect, url_for, session
from src.core import board
import math
from src.core.board import validaciones
from src.web.handlers.auth import has_permission
from src.core.board.tag import Tag
from src.core.board.sitios_historial import SiteHistory

bp = Blueprint("gestion_sitios", __name__, url_prefix="/gestion_sitios")

@bp.route("/")
@has_permission(permiso_code='site_index')
def listar_sitios():
    page = request.args.get('page', 1, type=int)
    PER_PAGE = 2
    offset = (page - 1) * PER_PAGE

    filtros = {
        "ciudad": request.args.get("ciudad", "").strip(),
        "provincia": request.args.get("provincia", "").strip(),
        "estado": request.args.get("estado", "").strip(),
        "fecha_desde": request.args.get("fecha_desde", "").strip(),
        "fecha_hasta": request.args.get("fecha_hasta", "").strip(),
        "visible": request.args.get("visible", "").strip(),
        "texto": request.args.get("texto", "").strip(),
        "orden_campo": request.args.get("orden_campo", "fecha_registro"),  # default
        "orden_direccion": request.args.get("orden_direccion", "asc")      # default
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
    tags = board.list_tags()  # Obtén la lista de tags  
    return render_template("gestion_sitios/create.html", tags=tags)

@bp.post("/")
@has_permission(permiso_code='site_new')
def store():
    data = request.form.to_dict()
    data["visible"] = "visible" in request.form

    # Procesar tags seleccionados (aunque haya errores)
    tag_ids = request.form.getlist("tags")
    tags = [board.get_tag_by_id(int(tag_id)) for tag_id in tag_ids if tag_id]

    errores = validaciones.validar_sitio(data)

    if errores:
        for e in errores:
            flash(e, "error")

        # Pasamos también los tags como objetos
        sitio = {**data, "tags": tags}
        all_tags = board.list_tags()
        return render_template("gestion_sitios/create.html", sitio=sitio, tags=all_tags)

    # Elimina 'tags' porque no es columna de la tabla sitios
    if "tags" in data:
        del data["tags"]

    # Obtener el usuario logueado
    user_id = session.get("user_id")
    
    # Crear el sitio
    sitio = board.create_sitio(**data)
    board.registrar_historial(sitio.id, user_id, "Creación")
    for tag in tags:
        board.asociar_tag_sitio(sitio, tag, user_id) 


   
    flash("El sitio ha sido creado exitosamente", "success")
    return redirect(url_for("gestion_sitios.listar_sitios"))


@bp.get("/editar_sitio/<int:id>")
@has_permission(permiso_code='site_update')
def edit(id):
    tags = board.list_tags()  # todos los tags
    sitio = board.get_sitio_by_id(id)
    return render_template("gestion_sitios/edit.html", sitio=sitio, tags=tags)


@bp.post("/actualizar_sitio/<int:id>")
@has_permission(permiso_code='site_update')
def edit_confirm(id):
    data = request.form.to_dict()
    data["visible"] = "visible" in request.form

    errores = validaciones.validar_sitio(data)

    # Procesar tags seleccionados (aunque haya errores)
    tag_ids = request.form.getlist("tags")
    tags = [board.get_tag_by_id(int(tag_id)) for tag_id in tag_ids if tag_id]

    if errores:
        for e in errores:
            flash(e, "error")

        # Devolvemos sitio con datos del form + tags como objetos
        sitio = {**data, "id": id, "tags": tags}
        all_tags = board.list_tags()
        return render_template("gestion_sitios/edit.html", sitio=sitio, tags=all_tags)

    # Actualización real
    sitio = board.get_sitio_by_id(id)

    # Tags actuales
    tags_actuales = set(sitio.tags)
    # Tags seleccionados en el formulario
    tags_nuevos = set(tags)

    # Obtener el usuario logueado
    user_id = session.get("user_id")

    # Agregar los que faltan
    for tag in tags_nuevos - tags_actuales:
        board.asociar_tag_sitio(sitio, tag, user_id)

    # Eliminar los que ya no están seleccionados
    for tag in tags_actuales - tags_nuevos:
        sitio.tags.remove(tag)
        board.registrar_historial(
            sitio.id,
            user_id,
            "Tag removido",
            details=f"Tag '{tag.nombre}' removido del sitio."
        )

    data.pop("tags", None)  # Elimina 'tags' porque no es columna de la tabla sitios  

    modificado = False
    for key, value in data.items():
        if hasattr(sitio, key) and getattr(sitio, key) != value:
            modificado = True
            break

    board.update_sitio(id, **data)  

    if modificado:
        board.registrar_historial(sitio.id, user_id, "Edición")  

    flash("El sitio ha sido actualizado exitosamente", "success")
    return redirect(url_for("gestion_sitios.listar_sitios"))

@bp.post('/eliminar/<int:id>')
@has_permission(permiso_code='site_destroy')
def delete(id):
    sitio = board.get_sitio_by_id(id)
    user_id = session.get("user_id")
    if sitio:
        board.delete_sitio(sitio)
        board.registrar_historial(sitio.id, user_id, "Eliminación")
        flash('Sitio eliminado exitosamente', 'success')
    else:
        flash('Sitio no encontrado', 'error')
    return redirect(url_for('gestion_sitios.listar_sitios'))

@bp.get("/historial/<int:sitio_id>")
@has_permission(permiso_code='site_history_view')
def historial_sitio(sitio_id):
    page = request.args.get('page', 1, type=int)
    PER_PAGE = 25
    offset = (page - 1) * PER_PAGE

    filtros = {
        "usuario_id": request.args.get("usuario_id", "").strip(),
        "action": request.args.get("action", "").strip(),
        "fecha_inicio": request.args.get("fecha_inicio", "").strip(),
        "fecha_fin": request.args.get("fecha_fin", "").strip(),
    }

    historial, total = board.get_historial_filtrado(
        sitio_id=sitio_id,
        filtros=filtros,
        limit=PER_PAGE,
        offset=offset
    )
    total_pages = math.ceil(total / PER_PAGE)

    # Opcional: lista de usuarios y acciones para los filtros. Para poder filtrar se supone. Ver si lo dejo.
    usuarios = board.list_users()
    acciones = board.list_acciones_historial()

    return render_template(
        "gestion_sitios/historial.html",
        historial=historial,
        sitio_id=sitio_id,
        page=page,
        total_pages=total_pages,
        filtros=filtros,
        usuarios=usuarios,
        acciones=acciones,
        total=total
    )