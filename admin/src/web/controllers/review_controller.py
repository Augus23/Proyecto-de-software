from flask import (
    render_template,
    Blueprint,
    request,
    flash,
    redirect,
    url_for,
    session,
)
from src.core import board
import math
from src.web.handlers.auth import has_permission, login_required
from src.web.config import PER_PAGE
from src.web.controllers.validaciones.validacion_review import (
    construir_filtros_reviews,
    validar_motivo_rechazo,
    validar_existencia_review,
)

"""
Módulo de gestión de reseñas (reviews).

Permite listar, visualizar, aprobar, rechazar y eliminar reseñas de sitios.
Incluye filtrado, paginación y control de permisos basado en roles de usuario.
"""

bp = Blueprint("gestion_reviews", __name__, url_prefix="/gestion_reviews")


@bp.route("/")
@login_required
@has_permission(permiso_code="review_index")
def listar_reviews():
    """
    Lista las reseñas registradas en el sistema con filtros y paginación.

    Obtiene los filtros enviados por parámetros GET (estado, sitio, usuario,
    calificación, puntuación, fechas, y orden). Muestra los resultados en una
    tabla paginada.

    Returns:
        Response: Renderiza la plantilla 'review/listar.html' con la lista de
        reseñas, filtros aplicados, estado actual y datos de paginación.
    """
    page = request.args.get("page", 1, type=int)
    offset = (page - 1) * PER_PAGE

    try:
        filtros, filtros_query = construir_filtros_reviews(request.args)
    except ValueError as e:

        flash(str(e), "error")
        estados = board.review_states()
        return render_template(
            "review/listar.html",
            reviews=[],
            page=page,
            total_pages=0,
            filtros={
                "estado": (request.args.get("estado", "") or "").strip(),
                "sitio_nombre": (
                    request.args.get("sitio_nombre", "") or ""
                ).strip(),
                "usuario": (request.args.get("usuario", "") or "").strip(),
                "fecha_inicio": (
                    request.args.get("fecha_inicio", "") or ""
                ).strip(),
                "fecha_fin": (request.args.get("fecha_fin", "") or "").strip(),
                "puntuacion_min": (
                    request.args.get("puntuacion_min", "") or ""
                ).strip(),
                "puntuacion_max": (
                    request.args.get("puntuacion_max", "") or ""
                ).strip(),
            },
            total=0,
            estados=estados,
        )

    items, total = board.list_reviews(
        filtros=filtros_query, limit=PER_PAGE, offset=offset
    )
    total_pages = math.ceil(total / PER_PAGE)

    estados = board.review_states()

    return render_template(
        "review/listar.html",
        reviews=items,
        page=page,
        total_pages=total_pages,
        filtros=filtros,
        total=total,
        estados=estados,
    )


@bp.get("/ver/<int:review_id>")
@login_required
@has_permission(permiso_code="review_view")
def ver_review(review_id):
    """
    Muestra los detalles de una reseña específica.

    Args:
        review_id (int): ID de la reseña a visualizar.

    Returns:
        Response:
            - Renderiza 'review/show.html' con los detalles de la reseña
            si existe.
            - Redirige a la lista de reseñas con mensaje de
            error si no se encuentra.
    """
    try:
        review = validar_existencia_review(review_id)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("gestion_reviews.listar_reviews"))
    return render_template("review/show.html", review=review)


@bp.post("/aprobar/<int:review_id>")
@login_required
@has_permission(permiso_code="review_approve")
def aprobar_review(review_id):
    """
    Aprueba una reseña pendiente.

    Args:
        review_id (int): ID de la reseña a aprobar.

    Returns:
        Response: Redirige a la lista de reseñas mostrando un mensaje de éxito
        o error según el resultado.
    """
    try:
        board.approve_review(review_id)
        flash("Reseña aprobada correctamente", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("gestion_reviews.listar_reviews"))


@bp.get("/rechazar/<int:review_id>")
@login_required
@has_permission(permiso_code="review_reject")
def form_rechazar(review_id):
    """
    Muestra el formulario para rechazar una reseña.

    Args:
        review_id (int): ID de la reseña a rechazar.

    Returns:
        Response:
            - Renderiza 'review/rechazar.html' con la información de la reseña.
            - Redirige a la lista si no se encuentra la reseña.
    """
    try:
        review = validar_existencia_review(review_id)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("gestion_reviews.listar_reviews"))
    return render_template("review/rechazar.html", review=review)


@bp.post("/rechazar/<int:review_id>")
@login_required
@has_permission(permiso_code="review_reject")
def rechazar_review(review_id):
    """
    Rechaza una reseña especificando un motivo.

    Args:
        review_id (int): ID de la reseña a rechazar.

    Returns:
        Response: Redirige a la lista de reseñas mostrando el resultado
        (éxito o error) del rechazo.
    """
    motivo = request.form.get("motivo", "").strip()
    user_id = session.get("user_id")
    try:
        # Prevalidación UX: evitar round-trip innecesario
        validar_motivo_rechazo(motivo)
        board.reject_review(review_id, motivo, actor_user_id=user_id)
        flash("Reseña rechazada correctamente", "success")
    except ValueError as e:
        # Si la validación del motivo falla o el dominio
        #  levanta
        # ValueError,
        # mostramos el mensaje y, en el caso de motivo inválido,
        # volvemos al form.
        msg = str(e)
        flash(msg, "error")
        if "Motivo" in msg:
            return redirect(
                url_for("gestion_reviews.form_rechazar", review_id=review_id)
            )
    return redirect(url_for("gestion_reviews.listar_reviews"))


@bp.post("/eliminar/<int:review_id>")
@login_required
@has_permission(permiso_code="review_destroy")
def eliminar_review(review_id):
    """
    Elimina una reseña del sistema.

    Args:
        review_id (int): ID de la reseña a eliminar.

    Returns:
        Response: Redirige a la lista de reseñas con un
        mensaje de éxito o error.
    """
    try:
        board.delete_review(review_id)
        flash("Reseña eliminada", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("gestion_reviews.listar_reviews"))
