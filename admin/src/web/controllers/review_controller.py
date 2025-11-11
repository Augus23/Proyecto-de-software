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

bp = Blueprint("gestion_reviews", __name__, url_prefix="/gestion_reviews")


@bp.route("/")
@login_required
@has_permission(permiso_code="review_index")
def listar_reviews():
    page = request.args.get("page", 1, type=int)
    offset = (page - 1) * PER_PAGE

    filtros = {
        "estado": request.args.get("estado", "").strip(),
        "sitio_id": request.args.get("sitio_id", "").strip(),
        "usuario": request.args.get("usuario", "").strip(),
        "calificacion": request.args.get("calificacion", "").strip(),
        "puntuacion_min": request.args.get("puntuacion_min", "").strip(),
        "puntuacion_max": request.args.get("puntuacion_max", "").strip(),
        "fecha_inicio": request.args.get("fecha_inicio", "").strip(),
        "fecha_fin": request.args.get("fecha_fin", "").strip(),
        "orden_campo": request.args.get("orden_campo", "inserted_at"),
        "orden_direccion": request.args.get("orden_direccion", "desc"),
    }

    items, total = board.list_reviews(
        filtros=filtros, limit=PER_PAGE, offset=offset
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
    review = board.get_review_by_id(review_id)
    if not review:
        flash("Reseña no encontrada", "error")
        return redirect(url_for("gestion_reviews.listar_reviews"))
    return render_template("review/show.html", review=review)


@bp.post("/aprobar/<int:review_id>")
@login_required
@has_permission(permiso_code="review_approve")
def aprobar_review(review_id):
    try:
        board.approve_review(review_id)
        flash("Reseña aprobada correctamente", "success")
    except ValueError:
        flash("Reseña no encontrada", "error")
    return redirect(url_for("gestion_reviews.listar_reviews"))


@bp.get("/rechazar/<int:review_id>")
@login_required
@has_permission(permiso_code="review_reject")
def form_rechazar(review_id):
    review = board.get_review_by_id(review_id)
    if not review:
        flash("Reseña no encontrada", "error")
        return redirect(url_for("gestion_reviews.listar_reviews"))
    return render_template("review/rechazar.html", review=review)


@bp.post("/rechazar/<int:review_id>")
@login_required
@has_permission(permiso_code="review_reject")
def rechazar_review(review_id):
    motivo = request.form.get("motivo", "").strip()
    user_id = session.get("user_id")
    try:
        board.reject_review(review_id, motivo, actor_user_id=user_id)
        flash("Reseña rechazada correctamente", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("gestion_reviews.listar_reviews"))


@bp.post("/eliminar/<int:review_id>")
@login_required
@has_permission(permiso_code="review_destroy")
def eliminar_review(review_id):
    try:
        board.delete_review(review_id)
        flash("Reseña eliminada", "success")
    except ValueError:
        flash("Reseña no encontrada", "error")
    return redirect(url_for("gestion_reviews.listar_reviews"))
