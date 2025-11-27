from flask import session, jsonify
from datetime import timezone
from src.core import board
from src.web.controllers.api.reviews.listar import reviews_api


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


@reviews_api.get("/<int:site_id>/reviews/<int:review_id>")
def get_site_review(site_id: int, review_id: int):
    """Obtiene una reseña por ID siguiendo reglas de acceso específicas.

    Devuelve los detalles de una reseña específica. Las reseñas aprobadas
    son públicas, mientras que las no aprobadas solo pueden ser vistas
    por su autor autenticado.

    Reglas de acceso:
      - Si la reseña está Aprobada: acceso público (cualquiera puede verla).
      - Si la reseña NO está Aprobada: solo el autor autenticado puede verla.

    Args:
        site_id (int): ID del sitio al que pertenece la reseña.
        review_id (int): ID de la reseña a obtener.

    Returns:
        Response: JSON con datos de la reseña (id, site_id, rating, comment,
        inserted_at, updated_at) y código 200,
        400 si review_id es inválido, 401 si requiere autenticación,
        403 si no tiene permisos, o 404 si no existe el sitio o la reseña.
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
        updated = getattr(review, "updated_at", None)
        iso_updated = (
            updated.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
            if updated
            else iso_inserted
        )

        response = {
            "id": review.id,
            "site_id": review.sitio_id,
            "rating": review.puntuacion,
            "comment": review.texto,
            "inserted_at": iso_inserted,
            "updated_at": iso_updated,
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
    updated = getattr(review, "updated_at", None)
    iso_updated = (
        updated.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        if updated
        else iso_inserted
    )

    response = {
        "id": review.id,
        "site_id": review.sitio_id,
        "rating": review.puntuacion,
        "comment": review.texto,
        "inserted_at": iso_inserted,
        "updated_at": iso_updated,
    }
    return jsonify(response), 200
