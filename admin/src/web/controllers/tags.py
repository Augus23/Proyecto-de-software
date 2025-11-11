import math
import re
import unicodedata
from flask import render_template, Blueprint, request, flash, redirect, url_for
from src.core import board
from src.web.handlers.auth import login_required, has_permission
from src.web.config import PER_PAGE

bp = Blueprint("tags", __name__, url_prefix="/tags")

"""
Módulo de gestión de etiquetas (tags).

Permite listar, crear, editar y eliminar etiquetas dentro del sistema.  
Incluye validaciones para evitar duplicados, asegurar longitudes válidas
y restringir la eliminación de tags asociados a sitios activos.

"""

bp = Blueprint('tags', __name__, url_prefix='/tags')

@bp.get("/")
@login_required
@has_permission(permiso_code="tag_index")
def listar_tags():
    """
    Lista los tags registrados en el sistema.

    Permite aplicar filtros, ordenar resultados y paginarlos según la
    configuración establecida en `PER_PAGE`.

    Args:
        Ninguno directamente (los filtros se reciben desde `request.args`).

    Returns:
        Response: Renderiza la plantilla `tags/index.html` con los tags 
        obtenidos, la información de paginación y los filtros aplicados.
    """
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


@bp.get('/crear')
@login_required
@has_permission(permiso_code='tag_new')
def crear():
    """
    Muestra el formulario de creación de un nuevo tag.

    Returns:
        Response: Renderiza la plantilla `tags/crear.html` con el formulario
        vacío para ingresar los datos del nuevo tag.
    """
    return render_template('tags/crear.html')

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
    """
    Procesa el formulario de creación de un nuevo tag.

    Valida que el nombre y el slug sean válidos y únicos antes de crear el tag.
    Si las validaciones fallan, muestra un mensaje de error y redirige al 
    formulario de creación.

    Args:
        Ninguno directamente (los datos se obtienen desde `request.form`).

    Returns:
        Response: Redirección a la lista de tags o al formulario con mensajes flash.
    """
    nombre = request.form.get("nombre", "").strip()
    slug = request.form.get("slug", "").strip()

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
    """
    Muestra el formulario de edición para un tag existente.

    Args:
        tag_id (int): ID del tag que se desea editar.

    Returns:
        Response: Renderiza la plantilla `tags/editar.html` con los datos 
        del tag cargados. Si el tag no existe, se mostrará vacío.
    """
    tag = board.get_tag_by_id(tag_id)
    return render_template("tags/editar.html", tag=tag)


@bp.post("/editar/<int:tag_id>")
@login_required
@has_permission(permiso_code="tag_update")
def editar_post(tag_id):
    """
    Actualiza los datos de un tag existente.

    Valida que el nombre no esté vacío y que no exista otro tag con el mismo 
    nombre. Luego actualiza los datos del tag en la base de datos.

    Args:
        tag_id (int): ID del tag a actualizar.

    Returns:
        Response: Redirección a la lista de tags con un mensaje flash que 
        indica el resultado de la operación.
    """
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
    """
    Elimina un tag del sistema si no está asociado a sitios activos.

    Si el tag está vinculado a algún sitio no eliminado, la operación se 
    cancela y se muestra un mensaje de error.

    Args:
        tag_id (int): ID del tag a eliminar.

    Returns:
        Response: Redirección a la lista de tags con un mensaje flash 
        indicando el resultado de la eliminación.
    """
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
