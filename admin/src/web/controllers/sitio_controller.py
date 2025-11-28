from flask import (
    render_template,
    Blueprint,
    request,
    flash,
    redirect,
    url_for,
    session,
    current_app,
)
from src.core import board
import math
import os
from src.web.controllers.validaciones import validacion_sitio
import csv
from io import StringIO
from src.core.board import export_sitios
from datetime import datetime
from flask import make_response
from src.web.handlers.auth import has_permission
from src.web.handlers.auth import login_required
from src.web.config import PER_PAGE
from uuid import uuid4
from werkzeug.utils import secure_filename

"""
Módulo de gestión de sitios turísticos.

Permite crear, listar, editar, eliminar y exportar sitios registrados en la
plataforma. También ofrece funcionalidades de filtrado, paginación,
asociación de etiquetas (tags), y registro histórico de modificaciones.
"""

bp = Blueprint("gestion_sitios", __name__, url_prefix="/gestion_sitios")


@bp.route("/")
@login_required
@has_permission(permiso_code="site_index")
def listar_sitios():
    """
    Lista los sitios registrados con filtros y paginación.

    Permite filtrar por ciudad, provincia, estado, visibilidad, fechas y tags,
    además de ordenar por campo y dirección. Muestra los resultados paginados.

    Returns:
        Response: Renderiza la plantilla 'gestion_sitios/listar.html' con los
        sitios filtrados, los filtros aplicados, los tags disponibles y la
        información de paginación.
    """
    page = request.args.get("page", 1, type=int)
    offset = (page - 1) * PER_PAGE

    filtros = {
        "ciudad": request.args.get("ciudad", "").strip(),
        "provincia": request.args.get("provincia", "").strip(),
        "estado": request.args.get("estado", "").strip(),
        "fecha_desde": request.args.get("fecha_desde", "").strip(),
        "fecha_hasta": request.args.get("fecha_hasta", "").strip(),
        "visible": request.args.get("visible", "").strip(),
        "texto": request.args.get("texto", "").strip(),
        "orden_campo": request.args.get("orden_campo", "fecha_registro"),
        "orden_direccion": request.args.get("orden_direccion", "asc"),
        "tags": request.args.getlist("tags"),
    }
    print("DEBUG controller filtros.tags =", filtros["tags"])
    sitios = board.get_sitios_filtrados(
        filtros=filtros, limit=PER_PAGE, offset=offset
    )

    total = board.count_sitios_filtrados(filtros=filtros)
    total_pages = math.ceil(total / PER_PAGE)

    tags_disponibles = (
        board.get_tags()
    )  # Lista de los tags de la app para el filtro

    return render_template(
        "gestion_sitios/listar.html",
        sitios=sitios,
        page=page,
        total_pages=total_pages,
        filtros=filtros,
        total=total,
        tags_disponibles=tags_disponibles,
    )


@bp.get("/crear_sitio")
@login_required
@has_permission(permiso_code="site_new")
def create():
    """
    Muestra el formulario para crear un nuevo sitio.

    Returns:
        Response: Renderiza la plantilla 'gestion_sitios/create.html'
        con la lista de tags disponibles para asociar al nuevo sitio.
    """
    tags = board.list_tags()  # Obtén la lista de tags
    return render_template("gestion_sitios/create.html", tags=tags)


@bp.post("/")
@login_required
@has_permission(permiso_code="site_new")
def store():
    """
    Procesa la creación de un nuevo sitio.

    Valida los datos ingresados, gestiona las asociaciones con tags y registra
    la creación en el historial del sitio.

    Returns:
        Response: Redirige a la lista de sitios o vuelve al formulario en caso
        de error.
    """
    form = request.form
    files = request.files.getlist("images")

    campos_sitio = [
        "nombre",
        "descripcion_breve",
        "descripcion_completa",
        "ciudad",
        "provincia",
        "latitud",
        "longitud",
        "estado_conservacion",
        "anio_inauguracion",
        "categoria",
    ]

    data = {campo: form.get(campo) for campo in campos_sitio}
    data["visible"] = "visible" in form

    # Procesar tags seleccionados (aunque haya errores)
    tag_ids = request.form.getlist("tags")
    tags = [board.get_tag_by_id(int(tag_id)) for tag_id in tag_ids if tag_id]

    errores = validacion_sitio.validar_sitio(data)

    if errores:
        for e in errores:
            flash(e, "error")

        # Pasamos también los tags como objetos
        sitio = {**data, "tags": tags}
        all_tags = board.list_tags()
        return render_template(
            "gestion_sitios/create.html", sitio=sitio, tags=all_tags
        )

    # Elimina 'tags' porque no es columna de la tabla sitios
    if "tags" in data:
        del data["tags"]

    # Obtener el usuario logueado
    user_id = session.get("user_id")

    # Crear el sitio
    sitio = board.create_sitio(**data)
    # Auditoría de creación en el controller
    board.registrar_historial(sitio.id, user_id, "Creación")

    # Asociar tags y auditar cada uno en el controller
    for tag in tags:
        board.asociar_tag_sitio(sitio, tag)
        board.registrar_historial(
            sitio.id,
            user_id,
            "Tag agregado",
            details=f"Tag '{tag.nombre}' asociado.",
        )

    cover_index = form.get("cover_index", "")
    for idx, image in enumerate(files):
        try:
            title = (
                form.get(f"images_meta-{idx}-title")
                or os.path.splitext(image.filename)[0]
            )
            description = form.get(f"images_meta-{idx}-description", "")
            try:
                order_raw = (
                    int(form.get(f"images_meta-{idx}-order"))
                    if form.get(f"images_meta-{idx}-order")
                    else len(sitio.imagenes) + 1
                )
            except ValueError:
                order_raw = len(sitio.imagenes) + 1
            size = validarImagen(image, sitio)
            portrait = str(idx) == cover_index

            subidaImagen(
                portrait,
                image,
                sitio,
                size,
                order_raw,
                {"title": title, "description": description},
            )

        except Exception as e:
            flash(f"Error al subir la imagen {image.filename}: {e}", "error")

    flash("El sitio ha sido creado exitosamente", "success")
    return redirect(url_for("gestion_sitios.listar_sitios"))


@bp.get("/editar_sitio/<int:id>")
@login_required
@has_permission(permiso_code="site_update")
def edit(id):
    """
    Muestra el formulario para editar un sitio existente.

    Args:
        id (int): ID del sitio a editar.

    Returns:
        Response: Renderiza la plantilla 'gestion_sitios/edit.html' con los
        datos del sitio y los tags disponibles.
    """
    sitio = board.get_sitio_by_id(id)
    if not sitio:
        flash("Sitio no encontrado", "error")
        return redirect(url_for("gestion_sitios.listar_sitios"))
    tags = board.list_tags()  # todos los tags
    return render_template("gestion_sitios/edit.html", sitio=sitio, tags=tags)


@bp.post("/actualizar_sitio/<int:id>")
@login_required
@has_permission(permiso_code="site_update")
def edit_confirm(id):
    """
    Procesa la actualización de un sitio.

    Valida los campos del formulario, actualiza los tags asociados y registra
    las modificaciones en el historial.

    Args:
        id (int): ID del sitio a actualizar.

    Returns:
        Response: Redirige a la lista de sitios o vuelve al formulario en caso
        de error.
    """
    sitio = board.get_sitio_by_id(id)
    if not sitio:
        flash("Sitio no encontrado", "error")
        return redirect(url_for("gestion_sitios.listar_sitios"))

    data = request.form.to_dict()
    data["visible"] = "visible" in request.form

    errores = validacion_sitio.validar_sitio(data)

    # Procesar tags seleccionados (aunque haya errores)
    tag_ids = request.form.getlist("tags")
    tags = [board.get_tag_by_id(int(tag_id)) for tag_id in tag_ids if tag_id]

    if errores:
        for e in errores:
            flash(e, "error")
        sitio_tmp = {**data, "id": id, "tags": tags}
        all_tags = board.list_tags()
        return render_template(
            "gestion_sitios/edit.html", sitio=sitio_tmp, tags=all_tags
        )

    # Tags actuales / nuevos
    tags_actuales = set(sitio.tags)
    tags_nuevos = set(tags)

    user_id = session.get("user_id")

    # Agregar tags y auditar cada uno en el controller
    for tag in tags_nuevos - tags_actuales:
        board.asociar_tag_sitio(sitio, tag)  # SIN user_id
        board.registrar_historial(
            sitio.id,
            user_id,
            "Tag agregado",
            details=f"Tag '{tag.nombre}' asociado al sitio.",
        )

    # Quitar tags y auditar cada uno en el controller
    for tag in tags_actuales - tags_nuevos:
        sitio.tags.remove(tag)
        board.db.session.commit()  # Asegurar persistencia
        board.registrar_historial(
            sitio.id,
            user_id,
            "Tag removido",
            details=f"Tag '{tag.nombre}' removido del sitio.",
        )

    data.pop(
        "tags", None
    )  # Elimina 'tags' porque no es columna de la tabla sitios

    modificado = any(
        hasattr(sitio, k) and getattr(sitio, k) != v for k, v in data.items()
    )

    board.update_sitio(id, **data)

    # Auditoría de edición en el controller
    if modificado:
        board.registrar_historial(sitio.id, user_id, "Edición")

    flash("El sitio ha sido actualizado exitosamente", "success")
    return redirect(url_for("gestion_sitios.listar_sitios"))


@bp.post("/eliminar/<int:id>")
@login_required
@has_permission(permiso_code="site_destroy")
def delete(id):
    """
    Elimina un sitio del sistema y registra la acción en el historial.

    Args:
        id (int): ID del sitio a eliminar.

    Returns:
        Response: Redirige a la lista de sitios con un
        mensaje de éxito o error.
    """
    sitio = board.get_sitio_by_id(id)
    user_id = session.get("user_id")
    if sitio:
        board.delete_sitio(sitio)
        board.registrar_historial(sitio.id, user_id, "Eliminación")
        flash("Sitio eliminado exitosamente", "success")
    else:
        flash("Sitio no encontrado", "error")
    return redirect(url_for("gestion_sitios.listar_sitios"))


@bp.get("/historial/<int:sitio_id>")
@has_permission(permiso_code="site_history_view")
def historial_sitio(sitio_id):
    """
    Muestra el historial de cambios asociados a un sitio.

    Args:
        sitio_id (int): ID del sitio.

    Returns:
        Response: Renderiza 'gestion_sitios/historial.html' con las acciones
        registradas, filtros y datos de paginación.
    """
    page = request.args.get("page", 1, type=int)
    offset = (page - 1) * PER_PAGE

    filtros = {
        "usuario_id": request.args.get("usuario_id", "").strip(),
        "action": request.args.get("action", "").strip(),
        "fecha_inicio": request.args.get("fecha_inicio", "").strip(),
        "fecha_fin": request.args.get("fecha_fin", "").strip(),
    }

    historial, total = board.get_historial_filtrado(
        sitio_id=sitio_id, filtros=filtros, limit=PER_PAGE, offset=offset
    )
    total_pages = math.ceil(total / PER_PAGE)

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
        total=total,
    )


@bp.get("/historial_eliminados")
@has_permission(permiso_code="site_history_view")
def historial_eliminados():
    """
    Vista para consultar historial de cambios de sitios eliminados.
    Permite seleccionar un sitio (eliminado) y luego lista su historial
    con filtros y paginación.
    """
    page = request.args.get("page", 1, type=int)
    offset = (page - 1) * PER_PAGE

    sitio_id = request.args.get("sitio_id", type=int)

    filtros = {
        "usuario_id": request.args.get("usuario_id", "").strip(),
        "action": request.args.get("action", "").strip(),
        "fecha_inicio": request.args.get("fecha_inicio", "").strip(),
        "fecha_fin": request.args.get("fecha_fin", "").strip(),
    }

    historial = []
    total = 0
    total_pages = 0

    if sitio_id:
        historial, total = board.get_historial_filtrado(
            sitio_id=sitio_id, filtros=filtros, limit=PER_PAGE, offset=offset
        )
        total_pages = math.ceil(total / PER_PAGE) if total else 0

    usuarios = board.list_users()
    acciones = board.list_acciones_historial()
    sitios_eliminados = board.get_deleted_sitios()

    return render_template(
        "gestion_sitios/historial_eliminados.html",
        historial=historial,
        sitio_id=sitio_id,
        page=page,
        total_pages=total_pages,
        filtros=filtros,
        usuarios=usuarios,
        acciones=acciones,
        total=total,
        sitios_eliminados=sitios_eliminados,
    )


@bp.get("/exportar_csv")
@login_required
@has_permission(permiso_code="site_export")
def exportar_csv():
    """
    Exporta los sitios filtrados a un archivo CSV descargable.

    Returns:
        Response: Devuelve un archivo CSV con los datos de
        los sitios filtrados.
    """
    filtros = {
        k: request.args.get(k, "").strip()
        for k in [
            "texto",
            "ciudad",
            "provincia",
            "estado",
            "fecha_desde",
            "fecha_hasta",
            "visible",
            "orden_campo",
            "orden_direccion",
            "tags",
        ]
    }

    try:
        sitios = export_sitios(filtros)

        if not sitios:
            flash(
                "No hay sitios que coincidan con los filtros para exportar.",
                "warning",
            )
            redirect_url = url_for(
                "gestion_sitios.listar_sitios",
                **request.args,
            )
            return redirect(redirect_url)

    except Exception:
        # mostrar mensaje genérico y loguear el error
        flash(
            "Ocurrió un error al generar el CSV. Intente nuevamente.",
            "error",
        )
        # opcional: registrar en log la excepción
        current_app.logger.exception("Error exportando sitios")
        return redirect(url_for("gestion_sitios.listar_sitios"))
    # generar CSV en memoria
    output = StringIO()
    writer = csv.writer(output, delimiter=",")
    writer.writerow(
        [
            "ID",
            "Nombre",
            "Descripción breve",
            "Ciudad",
            "Provincia",
            "Estado",
            "Fecha de registro",
            "Latitud",
            "Longitud",
            "Tags",
        ]
    )

    for s in sitios:
        writer.writerow(
            [
                s.id,
                s.nombre,
                s.descripcion_breve,
                s.ciudad,
                s.provincia,
                s.estado_conservacion,
                (
                    s.fecha_registro.strftime("%d/%m/%Y %H:%M")
                    if s.fecha_registro
                    else "N/A"
                ),
                s.latitud,
                s.longitud,
                s.tags or "Sin tags",
            ]
        )

    output.seek(0)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"sitios_{timestamp}.csv"

    response = make_response(("\ufeff" + output.getvalue()).encode("utf-8"))
    response.headers["Content-Type"] = "text/csv; charset=utf-8-sig"
    response.headers["Content-Disposition"] = (
        f"attachment; filename={filename}"
    )
    return response


@bp.get("/ver_sitio/<int:id>")
def show(id):
    """
    Muestra los detalles de un sitio específico.

    Args:
        id (int): ID del sitio a visualizar.

    Returns:
        Response: Renderiza 'gestion_sitios/show.html' con la
        información del sitio.
    """
    sitio = board.get_sitio_by_id(id)
    if not sitio:
        flash("Sitio no encontrado", "error")
        return redirect(url_for("gestion_sitios.listar_sitios"))
    return render_template("gestion_sitios/show.html", sitio=sitio)


@bp.get("/agregar_imagenes/<int:id>")
@login_required
@has_permission(permiso_code="site_update")
def add_images(id):
    """
    Muestra el formulario para agregar imágenes a un sitio.

    Args:
        id (int): ID del sitio al que se agregarán imágenes.

    Returns:
        Response: Renderiza 'gestion_sitios/images.html' con los datos del
        sitio o redirige a la lista si no se encuentra.
    """
    sitio = board.get_sitio_by_id(id)
    if sitio is None:
        flash("Sitio no encontrado.", "error")
        return redirect(url_for("gestion_sitios.listar_sitios"))
    return render_template("gestion_sitios/images.html", sitio=sitio)


def validarImagen(image, sitio):
    """
    Valida el formato y tamaño de una imagen antes de subirla.

    Verifica que la imagen tenga un formato válido (JPG, PNG, WEBP, JPEG) y
    que no supere el tamaño máximo permitido de 5MB.

    Args:
        image (FileStorage): Archivo de imagen a validar.
        sitio (Sitio): Sitio al que pertenecerá la imagen (para contexto).

    Returns:
        int: Tamaño de la imagen en bytes.

    Raises:
        Exception: Si la imagen no cumple con los requisitos de formato o
        tamaño.
    """
    FORMATOS_VALIDOS = ["image/jpg", "image/png", "image/webp", "image/jpeg"]
    if not image:
        raise Exception("Debe seleccionar una imagen")

    if image.mimetype not in FORMATOS_VALIDOS:
        raise Exception(
            "Formato no válido. Se acepta .jpg, .png, .webp, .jpeg "
        )

    image.seek(0, os.SEEK_END)
    size = image.tell()
    image.seek(0)

    if size > 5 * 1024 * 1024:
        raise Exception("El tamaño máximo es 5MB.")
    return size


def subidaImagen(portrait, image, sitio, size, order, data):
    """
    Sube una imagen al bucket de MinIO y registra su información en la BD.

    Genera un nombre único para evitar colisiones, sube el archivo al bucket
    y crea un registro en la base de datos con los metadatos de la imagen.

    Args:
        portrait (bool): Si la imagen es la portada del sitio.
        image (FileStorage): Archivo de imagen a subir.
        sitio (Sitio): Sitio al que pertenece la imagen.
        size (int): Tamaño de la imagen en bytes.
        order (int): Orden de visualización de la imagen.
        data (dict): Metadatos de la imagen (title, description).

    Returns:
        None: Redirige a add_images en caso de error.
    """
    client = current_app.storage
    bucket = current_app.config["MINIO_BUCKET"]
    # Obtener extensión del archivo
    filename = secure_filename(image.filename)
    name, ext = os.path.splitext(filename)

    # Verificar si ya existe una imagen con ese nombre en el sitio
    existing_images = [img.url for img in sitio.imagenes]
    base_object_name = f"sitios/{sitio.id}/{filename}"

    # Si existe, agregar un UUID corto para evitar colisión
    if any(base_object_name in img_url for img_url in existing_images):
        unique_id = str(uuid4())[
            :8
        ]  # Usar solo los primeros 8 caracteres del UUID
        filename = f"{name}_{unique_id}{ext}"

    object_name = f"sitios/{sitio.id}/{filename}"
    try:
        client.put_object(
            bucket, object_name, image, size, content_type=image.content_type
        )
        board.create_image(
            url=object_name,
            title=data.get("title"),
            portrait=portrait,
            description=data.get("description", ""),
            order=order,
            sitio_id=sitio.id,
        )
    except:
        flash("Error al subir la imagen.")
        return redirect(url_for("gestion_sitios.add_images", id=sitio.id))


@bp.post("/sitios/<int:id>/imagenes")
@login_required
@has_permission(permiso_code="site_update")
def upload_images(id):
    """
    Procesa la subida de una nueva imagen para un sitio.

    Valida que no se supere el límite de 10 imágenes por sitio, verifica el
    formato y tamaño, ajusta el orden de las imágenes existentes si es
    necesario y registra la nueva imagen en el bucket y la base de datos.

    Args:
        id (int): ID del sitio al que se agregará la imagen.

    Returns:
        Response: Redirige al formulario de imágenes del sitio con mensajes
        de éxito o error.
    """
    sitio = board.get_sitio_by_id(id)
    image = request.files.get("images")
    data = request.form.to_dict()
    length = len(sitio.imagenes)

    if length >= 10:
        flash(f"Supera el máximo de 10 imágenes por sitio.", "error")
        return redirect(url_for("gestion_sitios.add_images", id=id))
    try:
        size = validarImagen(image, sitio)
    except Exception as e:
        flash(f"{e}", "error")
        return redirect(url_for("gestion_sitios.add_images", id=sitio.id))

    try:
        order = int(data.get("orden")) if data.get("orden") else length + 1
    except ValueError:
        order = length + 1  # si el input esta mal o viene sin nada
    if order <= length:
        for img in sitio.imagenes:
            if img.order >= order:
                img.order += 1

    portrait = bool(data.get("portada", False))
    if portrait:
        desmarcar_otra_portada(sitio, None)

    subidaImagen(portrait, image, sitio, size, order, data)
    flash("Imagen subida correctamente.", "success")

    return redirect(url_for("gestion_sitios.add_images", id=sitio.id))


def desmarcar_otra_portada(sitio, id_imagen_portada):
    """
    Desmarca todas las imágenes de portada excepto la especificada.

    Asegura que solo una imagen del sitio esté marcada como portada.

    Args:
        sitio (Sitio): Sitio cuyas imágenes se revisarán.
        id_imagen_portada (int | None): ID de la imagen que debe mantener el
        estado de portada, o None si se está marcando una nueva.

    Returns:
        None
    """
    for imagen in sitio.imagenes:
        if imagen.portrait and imagen.id != id_imagen_portada:
            imagen.portrait = False


@bp.post("/imagenes/<int:id>/update")
@login_required
@has_permission(permiso_code="site_update")
def update_image(id):
    """
    Actualiza los metadatos de una imagen existente.

    Permite modificar el título, descripción y estado de portada de una
    imagen. Si se marca como portada, desmarca automáticamente las otras.

    Args:
        id (int): ID de la imagen a actualizar.

    Returns:
        Response: Redirige al formulario de imágenes del sitio con mensaje
        de éxito.
    """
    data = request.form
    if data.get("portada"):
        # Si se marca como portada, desmarcar las otras
        img = board.get_image_by_id(id)
        sitio = board.get_sitio_by_id(img.sitio_id)
        desmarcar_otra_portada(sitio, id)
    img = board.update_image(
        id=id,
        title=data.get("title"),
        description=data.get("description"),
        portrait=bool(data.get("portada")),
    )

    flash("Imagen actualizada correctamente.", "success")
    return redirect(url_for("gestion_sitios.add_images", id=img.sitio_id))


def eliminar_imagen_bucket(url):
    """
    Elimina una imagen del bucket de MinIO.

    Intenta eliminar el objeto del bucket. Si falla, registra el error en logs
    pero no interrumpe el flujo de la aplicación.

    Args:
        url (str): URL/nombre del objeto en MinIO (ej:"sitios/123/imagen.jpg")

    Returns:
        None
    """
    try:
        client = current_app.storage
        bucket = current_app.config["MINIO_BUCKET"]
        client.remove_object(bucket, url)
    except Exception as e:
        current_app.logger.error(f"Error al eliminar imagen del bucket: {e}")


@bp.post("/imagenes/<int:id>/delete")
@login_required
@has_permission(permiso_code="site_update")
def delete_image(id):
    """
    Elimina una imagen de un sitio.

    No permite eliminar la imagen de portada. Ajusta el orden de las imágenes
    restantes, elimina el registro de la base de datos y borra el archivo del
    bucket de MinIO.

    Args:
        id (int): ID de la imagen a eliminar.

    Returns:
        Response: Redirige al formulario de imágenes del sitio con mensaje de
        éxito o error.
    """
    img = board.get_image_by_id(id)
    if img.portrait:
        flash(
            """No se puede eliminar la imagen portada del sitio. Cambie la
            imagen portada antes de eliminar esta.""",
            "error",
        )
        return redirect(url_for("gestion_sitios.add_images", id=img.sitio_id))
    sitio = img.sitio

    image_url = img.url

    if img.order < len(sitio.imagenes):
        for imagen in sitio.imagenes:
            if imagen.order > img.order:
                imagen.order -= 1
    board.delete_image(id)
    eliminar_imagen_bucket(image_url)
    flash("Imagen eliminada correctamente.", "success")
    return redirect(url_for("gestion_sitios.add_images", id=img.sitio_id))


@bp.post("/imagenes/<int:id_image>/replace")
@login_required
@has_permission(permiso_code="site_update")
def replace_image(id_image):
    """
    Reemplaza una imagen existente por una nueva.

    Mantiene el orden, estado de portada y sitio asociado. Sube la nueva
    imagen, elimina el registro antiguo de la BD y borra el archivo antiguo
    del bucket de MinIO.

    Args:
        id_image (int): ID de la imagen a reemplazar.

    Returns:
        Response: Redirige al formulario de imágenes del sitio con mensaje de
        éxito o error.
    """
    image_to_replace = board.get_image_by_id(id_image)
    sitio = board.get_sitio_by_id(image_to_replace.sitio_id)
    new_image = request.files.get("new_image")
    size = validarImagen(new_image, sitio)
    portrait = image_to_replace.portrait
    order = image_to_replace.order
    base_title = os.path.splitext(new_image.filename)[0]
    data = {"title": base_title, "description": ""}
    old_image_url = image_to_replace.url
    subidaImagen(portrait, new_image, sitio, size, order, data)
    board.delete_image(id_image)
    eliminar_imagen_bucket(old_image_url)
    flash("Imagen reemplazada correctamente.", "success")
    return redirect(url_for("gestion_sitios.add_images", id=sitio.id))
