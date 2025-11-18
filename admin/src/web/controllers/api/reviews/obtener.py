from flask import session, jsonify
from datetime import timezone
from src.core import board
from src.web.controllers.api.reviews.listar import reviews_api


def _json_error(code: str, message: str, http=400, details=None):
    payload = {"error": {"code": code, "message": message}}
    if details:
        payload["error"]["details"] = details
    return jsonify(payload), http


@reviews_api.get("/<int:site_id>/reviews/<int:review_id>")
def get_site_review(site_id: int, review_id: int):
    """GET /api/sites/<site_id>/reviews/<review_id>
    Obtiene una reseña por ID siguiendo la especificación solicitada.

    Reglas de acceso:
      - Si la reseña está Aprobada: cualquiera (público) puede verla.
      - Si la reseña NO está Aprobada: sólo el autor autenticado (session
        con `public_user_id`) puede verla.
    """

    # Validar site_id existente
    sitio = board.get_sitio_by_id(site_id)
    if not sitio:
        return _json_error("not_found", "Site not found", http=404)

    # Validar review_id positivo (aunque el convert <int:> ya lo hace
    # paraenteros)
    if review_id <= 0:
        return _json_error(
            "invalid_data",
            "Invalid input data",
            details={"review_id": ["Must be a positive integer"]},
            http=400,
        )

    review = board.get_review_by_id(review_id)
    if not review or review.sitio_id != site_id:
        # Para evitar filtrar la existencia por sitio, devolvemos not_found
        # genérico
        return _json_error("not_found", "Site not found", http=404)

    # Si la reseña está aprobada, es pública
    estado = getattr(review.estado, "value", None)
    if estado == "Aprobada":
        # Serializar y devolver
        inserted = review.inserted_at
        iso_inserted = (
            inserted.astimezone(timezone.utc)
            .isoformat()
            .replace("+00:00", "Z")
            if inserted
            else None
        )

        response = {
            "id": review.id,
            "site_id": review.sitio_id,
            "rating": review.puntuacion,
            "comment": review.texto,
            "inserted_at": iso_inserted,
            "updated_at": iso_inserted,
            "status": estado,
            "reject_reason": None,
        }
        return jsonify(response), 200

    # Resto de casos: reseña no aprobada -> sólo autor autenticado puede verla
    user_id = session.get("public_user_id")
    if not user_id:
        return _json_error("unauthorized", "Authentication required", http=401)

    if review.user_id != user_id:
        return _json_error(
            "forbidden",
            "You do not have permission to access this review",
            http=403,
        )

    # Autor autenticado: devolver la reseña (incluir estado si necesario)
    inserted = review.inserted_at
    iso_inserted = (
        inserted.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        if inserted
        else None
    )

    response = {
        "id": review.id,
        "site_id": review.sitio_id,
        "rating": review.puntuacion,
        "comment": review.texto,
        "inserted_at": iso_inserted,
        "updated_at": iso_inserted,
        "status": estado,
        "reject_reason": getattr(review, "motivo_rechazo", None),
    }
    return jsonify(response), 200
