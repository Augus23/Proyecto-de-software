import math
import re
import unicodedata
from flask import render_template, Blueprint, request, flash, redirect, url_for
from src.core import board
from src.web.handlers.auth import login_required, has_permission
from src.web.config import PER_PAGE

bp = Blueprint("tags", __name__, url_prefix="/tags")


@bp.get("/")
@login_required
@has_permission(permiso_code="tag_index")
def listar_tags():
    filtros = request.args.to_dict()
    page = filtros.pop("page", 1)
    page = int(page)
    offset = (page - 1) * PER_PAGE

    sort_by = filtros.pop("sort_by", "nombre")
    order = filtros.pop("order", "asc")

    filtros = {k: v for k, v in filtros.items() if v != ""}
    tags = board.list_tags(
        limit=PER_PAGE, offset=offset, sort_by=sort_by, order=order, **filtros
    )

    nombre = filtros.get("nombre")
    total = (
        board.count_tags_filtrados(nombre)
        if nombre
        else board.count_tags_filtrados()
    )  # Sin filtro, cuenta todos
    total_pages = math.ceil(total / PER_PAGE)

    return render_template(
        "tags/index.html",
        tags=tags,
        page=page,
        total_pages=total_pages,
        total=total,
        filtros=filtros,
    )


def make_slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text


@bp.get("/crear")
@login_required
@has_permission(permiso_code="tag_new")
def crear():
    return render_template("tags/crear.html")


@bp.post("/crear")
@login_required
@has_permission(permiso_code="tag_new")
def crear_post():
    nombre = request.form.get("nombre", "").strip()

    if not nombre:
        flash("Nombre es requerido.", "error")
        return redirect(url_for("tags.crear"))

    if len(nombre) < 3 or len(nombre) > 50:
        flash("El nombre debe tener entre 3 y 50 caracteres.", "error")
        return redirect(url_for("tags.crear"))

    if board.existe(nombre):
        flash("El nombre del tag ya existe.", "error")
        return redirect(url_for("tags.crear"))

    slug = make_slug(nombre)
    if not slug:
        flash("No se pudo generar un slug válido.", "error")
        return redirect(url_for("tags.crear"))

    if board.slug_existe(slug):
        flash("El slug ya existe. Debe ser único.", "error")
        return redirect(url_for("tags.crear"))

    board.create_tag(nombre=nombre, slug=slug)
    flash("Tag creado exitosamente.", "success")
    return redirect(url_for("tags.listar_tags"))


@bp.get("/editar/<int:tag_id>")
@login_required
@has_permission(permiso_code="tag_update")
def editar(tag_id):
    tag = board.get_tag_by_id(tag_id)
    return render_template("tags/editar.html", tag=tag)


@bp.post("/editar/<int:tag_id>")
@login_required
@has_permission(permiso_code="tag_update")
def editar_post(tag_id):
    tag = board.get_tag_by_id(tag_id)
    if not tag:
        flash("Tag inexistente.", "error")
        return redirect(url_for("tags.listar_tags"))

    nombre = request.form.get("nombre", "").strip()

    if not nombre:
        flash("Nombre es requerido.", "error")
        return redirect(url_for("tags.editar", tag_id=tag.id))

    if len(nombre) < 3 or len(nombre) > 50:
        flash("El nombre debe tener entre 3 y 50 caracteres.", "error")
        return redirect(url_for("tags.editar", tag_id=tag.id))

    # Unicidad solo si cambió
    if nombre != tag.nombre and board.existe(nombre):
        flash("El nombre del tag ya existe.", "error")
        return redirect(url_for("tags.editar", tag_id=tag.id))

    # Regenerar y validar slug solo si cambió el nombre
    if nombre != tag.nombre:
        nuevo_slug = make_slug(nombre)
        if not nuevo_slug:
            flash("No se pudo generar un slug válido.", "error")
            return redirect(url_for("tags.editar", tag_id=tag.id))
        if nuevo_slug != tag.slug and board.slug_existe(nuevo_slug):
            flash("El slug resultante ya existe. Elegí otro nombre.", "error")
            return redirect(url_for("tags.editar", tag_id=tag.id))
        slug = nuevo_slug
    else:
        slug = tag.slug

    board.update_tag(tag_id, nombre=nombre, slug=slug)
    flash("Tag actualizado exitosamente.", "success")
    return redirect(url_for("tags.listar_tags"))


@bp.post("/eliminar/<int:tag_id>")
@login_required
@has_permission(permiso_code="tag_destroy")
def eliminar(tag_id):
    tag = board.get_tag_by_id(tag_id)
    # Verifica si el tag está asociado a algún sitio NO eliminado
    sitios_activos = [
        s for s in tag.sitios if not getattr(s, "eliminado", False)
    ]
    if sitios_activos:
        flash(
            "No se puede eliminar un tag asociado a sitios activos.", "error"
        )
        return redirect(url_for("tags.listar_tags"))

    # Si no tiene asociaciones activas, se puede eliminar
    board.delete_tag(tag)
    flash("Tag eliminado exitosamente.", "success")
    return redirect(url_for("tags.listar_tags"))
