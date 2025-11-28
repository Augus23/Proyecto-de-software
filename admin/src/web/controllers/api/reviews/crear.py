from flask import request, jsonify
from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError

from src.core import board
from src.core.database import db
from src.web.controllers.api.reviews.listar import reviews_api
from src.web.controllers.api.auth.helpers import require_public_auth
from src.web.controllers.validaciones.validacion_review import (
    validar_comentario_review,
)


def _json_error(code: str, message: str, http=400, details=None):
    """Genera una respuesta JSON de error estandarizada.

    Crea un diccionario de error con el formato esperado por la API
    y lo convierte en una respuesta JSON con el código HTTP apropiado.

    Args:
        code (str): Código de error identificador.
        message (str): Mensaje descriptivo del error.
        http (int): Código de estado HTTP (default: 400).
        details (dict | None): Detalles adicionales del error (opcional).

    Returns:
        tuple: Tupla con (Response JSON, código HTTP).
    """
    payload = {"error": {"code": code, "message": message}}
    if details:
        payload["error"]["details"] = details
    return jsonify(payload), http


@reviews_api.post("/<int:site_id>/reviews")
@require_public_auth
def create_site_review(site_id: int, current_user):
    """
    POST /api/sites/<site_id>/reviews
    Crea una nueva reseña para un sitio histórico específico.

    Requiere autenticación (sesión con user_id).

    Body JSON esperado:
      {
        "rating": number (1..5, requerido),
        "site_id": number (opcional, si viene debe coincidir con path),
                "comment": string (requerido, 20..1000 chars)
      }
    """
    # Autenticación por sesión
    user_id = int(current_user.id)
    if not user_id:
        return _json_error("unauthorized", "Autenticacion requerida", http=401)

    # Validación de sitio
    sitio = board.get_sitio_by_id(site_id)
    if not sitio:
        return _json_error("not_found", "Sitio no encontrado", http=404)

    # Parsear cuerpo JSON
    try:
        data = request.get_json(force=True, silent=False) or {}
    except Exception:
        return _json_error("invalid_data", "Cuerpo JSON inválido")

    rating = data.get("rating")
    body_site_id = data.get("site_id")
    comment_raw = data.get("comment", None)

    details = {}

    # Validar site_id coherente si viene en body
    if body_site_id is not None and int(body_site_id) != int(site_id):
        details.setdefault("site_id", []).append(
            "Debe coincidir con el parámetro de la ruta"
        )

    # Validar rating 1..5 (entero)
    try:
        # Aceptar números que representen enteros
        rating_int = int(rating)
        if float(rating) != float(rating_int):
            details.setdefault("rating", []).append(
                "Debe ser un número entero"
            )
    except Exception:
        details.setdefault("rating", []).append(
            "Requerido y debe ser un número"
        )
        rating_int = None

    if rating_int is not None and not (1 <= rating_int <= 5):
        details.setdefault("rating", []).append("Debe estar entre 1 y 5")

    # Validar comment con función centralizada
    try:
        comment = validar_comentario_review(comment_raw)
    except ValueError as ve:
        details.setdefault("comment", []).append(str(ve))
        comment = (comment_raw if isinstance(comment_raw, str) else "").strip()

    # Si hay errores de validación, responder 400 con details
    if details:
        return _json_error(
            "invalid_data", "Datos de entrada inválidos", details=details
        )

    # Crear reseña (queda Pendiente por default). UniqueConstraint (user_id,
    # sitio_id)
    try:
        review = board.create_review(
            puntuacion=rating_int,
            texto=comment,
            user_id=int(user_id),
            sitio_id=int(site_id),
        )
    except IntegrityError as e:
        db.session.rollback()
        # Probablemente por unique (una reseña por usuario y sitio)
        return _json_error(
            "invalid_data",
            "Datos de entrada inválidos",
            details={
                "review": ["El usuario ya tiene una reseña para este sitio"]
            },
        )
    except Exception:
        db.session.rollback()
        return _json_error(
            "server_error", "Ocurrió un error inesperado", http=500
        )

    inserted = review.inserted_at or datetime.now(timezone.utc)
    updated = getattr(review, "updated_at", inserted)
    response = {
        "id": review.id,
        "site_id": site_id,
        "rating": review.puntuacion,
        "comment": review.texto,
        "inserted_at": inserted.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z"),
        "updated_at": updated.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z"),
    }
    return jsonify(response), 201
