from flask import request, jsonify, session
from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError

from src.core import board
from src.core.database import db
from src.web.controllers.api.reviews.listar import reviews_api


def _json_error(code: str, message: str, http=400, details=None):
    payload = {"error": {"code": code, "message": message}}
    if details:
        payload["error"]["details"] = details
    return jsonify(payload), http


@reviews_api.post("/<int:site_id>/reviews")
def create_site_review(site_id: int):
    """
    POST /api/sites/<site_id>/reviews
    Crea una nueva reseña para un sitio histórico específico.

    Requiere autenticación (sesión con user_id).

    Body JSON esperado:
      {
        "rating": number (1..5, requerido),
        "site_id": number (opcional, si viene debe coincidir con path),
        "comment": string (opcional)
      }
    """
    # Autenticación por sesión (en este proyecto no manejamos Bearer Token aún)
    user_id = session.get("public_user_id")
    if not user_id:
        return _json_error("unauthorized", "Authentication required", http=401)

    # Validación de sitio
    sitio = board.get_sitio_by_id(site_id)
    if not sitio:
        return _json_error("not_found", "Site not found", http=404)

    # Parsear cuerpo JSON
    try:
        data = request.get_json(force=True, silent=False) or {}
    except Exception:
        return _json_error("invalid_data", "Invalid JSON body")

    rating = data.get("rating")
    body_site_id = data.get("site_id")
    comment = data.get("comment", "")

    details = {}

    # Validar site_id coherente si viene en body
    if body_site_id is not None and int(body_site_id) != int(site_id):
        details.setdefault("site_id", []).append("Must match path parameter")

    # Validar rating 1..5 (entero)
    try:
        # Aceptar números que representen enteros (p.ej. 4.0)
        rating_int = int(rating)
        if float(rating) != float(rating_int):
            details.setdefault("rating", []).append("Must be an integer")
    except Exception:
        details.setdefault("rating", []).append(
            "Required and must be a number"
        )
        rating_int = None

    if rating_int is not None and not (1 <= rating_int <= 5):
        details.setdefault("rating", []).append("Must be between 1 and 5")

    # Si hay errores de validación, responder 400 con details
    if details:
        return _json_error(
            "invalid_data", "Invalid input data", details=details
        )

    # Crear reseña (queda Pendiente por default). UniqueConstraint (user_id,
    # sitio_id)
    try:
        review = board.create_review(
            puntuacion=rating_int,
            texto=str(comment or "").strip(),
            user_id=int(user_id),
            sitio_id=int(site_id),
        )
    except IntegrityError as e:
        db.session.rollback()
        # Probablemente por unique (una reseña por usuario y sitio)
        return _json_error(
            "invalid_data",
            "Invalid input data",
            details={"review": ["User already has a review for this site"]},
        )
    except Exception:
        db.session.rollback()
        return _json_error(
            "server_error", "An unexpected error occurred", http=500
        )

    inserted = review.inserted_at or datetime.now(timezone.utc)
    response = {
        "id": review.id,
        "site_id": site_id,
        "rating": review.puntuacion,
        "comment": review.texto,
        "inserted_at": inserted.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z"),
        "updated_at": inserted.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z"),
    }
    return jsonify(response), 201
