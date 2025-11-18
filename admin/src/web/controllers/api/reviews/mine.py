from flask import jsonify, session
from datetime import timezone

from src.core import board
from src.web.controllers.api.reviews.listar import reviews_api
from src.web.controllers.api.auth.helpers import require_public_auth


def _json_error(code: str, message: str, http=400, details=None):
    payload = {"error": {"code": code, "message": message}}
    if details:
        payload["error"]["details"] = details
    return jsonify(payload), http


@reviews_api.get("/<int:site_id>/reviews/mine")
@require_public_auth
def get_my_review(site_id: int, current_user):
    """GET /api/sites/<site_id>/reviews/mine
    Devuelve la reseña activa del usuario autenticado para el sitio, aunque
    esté Pendiente o Rechazada.
    """
    # Validar sitio
    sitio = board.get_sitio_by_id(site_id)
    if not sitio:
        return _json_error("not_found", "Site not found", http=404)

    review = board.get_active_review_for_user_site(current_user.id, site_id)
    if not review:
        return jsonify({"review": None}), 200

    inserted = review.inserted_at
    iso_inserted = (
        inserted.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        if inserted
        else None
    )
    estado_value = getattr(review.estado, "value", None)
    response = {
        "id": review.id,
        "site_id": review.sitio_id,
        "rating": review.puntuacion,
        "comment": review.texto,
        "inserted_at": iso_inserted,
        "updated_at": iso_inserted,
        "status": estado_value,
        "reject_reason": getattr(review, "motivo_rechazo", None),
    }
    return jsonify(response), 200
