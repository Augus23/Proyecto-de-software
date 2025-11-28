from flask import Blueprint, request, jsonify, session as flask_session
from datetime import datetime
import os
import traceback

from src.core import board, auth


reviews_api = Blueprint("reviews_api", __name__, url_prefix="/api/sites")


def _review_to_dict(r):
    """Serializa una reseña para la API pública.

    Convierte un objeto Review en un diccionario con los campos necesarios
    para la respuesta de la API pública. Incluye el campo is_owner para
    indicar si el usuario actual es el autor de la reseña, el nombre del
    usuario que creó la reseña y el nombre del sitio.

    Args:
        r: Objeto Review a serializar.

    Returns:
        dict: Diccionario con los campos de la reseña (id, site_id, rating,
        comment, inserted_at, is_owner, user_name, site_name).
    """
    data = board.serialize_review(r)
    is_owner = False
    try:
        uid = flask_session.get("public_user_id")
        is_owner = bool(uid) and int(uid) == int(data.get("usuario_id"))
    except Exception:
        is_owner = False

    # Obtener nombre del usuario que creó la reseña
    try:
        user = auth.get_user_by_id(data.get("usuario_id"))
        if user:
            user_name = (
                f"{user.name} {user.surname}"
                if user.surname
                else user.name
            )
    except Exception:
        pass

    # Obtener nombre del sitio
    try:
        sitio = board.get_sitio_by_id(data.get("sitio_id"))
        if sitio:
            site_name = sitio.nombre
    except Exception:
        pass

    return {
        "id": data.get("id"),
        "site_id": data.get("sitio_id"),
        "site_name": site_name,
        "rating": data.get("puntuacion"),
        "comment": data.get("texto"),
        "inserted_at": data.get("inserted_at"),
        "is_owner": is_owner,
        "user_name": user_name,
    }


@reviews_api.get("/<int:site_id>/reviews")
def list_site_reviews(site_id: int):
    """Lista las reseñas aprobadas de un sitio con paginación.

    Obtiene una lista paginada de reseñas aprobadas y no eliminadas
    para un sitio histórico específico, ordenadas por fecha de creación
    descendente. Incluye el nombre del usuario y del sitio.

    Args:
        site_id (int): ID del sitio histórico.

    Query Parameters:
        page (int): Número de página (mínimo 1, default: 1).
        per_page (int): Elementos por página (1 a 100, default: 2).

    Returns:
        Response: JSON con lista paginada de reseñas y metadatos,
        400 si los parámetros son inválidos, 404 si el sitio no existe,
        o 500 si ocurre un error del servidor.
    """
    try:

        # Validación de sitio
        sitio = board.get_sitio_by_id(site_id)
        if not sitio:
            return jsonify({"error": "Sitio no encontrado"}), 404

        # Paginación segura - DEFAULT 2 para testing
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 2, type=int)
        if page is None or page < 1:
            return jsonify({"error": "Parámetro 'page' inválido (>= 1)"}), 400
        if per_page is None or per_page < 1 or per_page > 100:
            return (
                jsonify({"error": "Parámetro 'per_page' inválido (1..100)"}),
                400,
            )

        offset = (page - 1) * per_page

        # Sólo reseñas aprobadas y no eliminadas (coherencia con moderación)
        filtros = {
            "sitio_id": str(site_id),
            "estado": "Aprobada",
            "orden_campo": "inserted_at",
            "orden_direccion": "desc",
        }

        items, total = board.list_reviews(
            filtros=filtros, limit=per_page, offset=offset
        )

        response = {
            "meta": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (
                    (total + per_page - 1) // per_page if total > 0 else 1
                ),
                "site_id": site_id,
                "generated_at": datetime.utcnow().isoformat() + "Z",
            },
            "items": [_review_to_dict(r) for r in items],
        }
        return jsonify(response), 200

    except Exception as e:
        print("[api/reviews] excepción:", e)
        traceback.print_exc()

        if os.environ.get("FLASK_ENV") == "development":
            return (
                jsonify(
                    {
                        "error": "Error interno del servidor",
                        "exception": str(e),
                        "trace": traceback.format_exc(),
                    }
                ),
                500,
            )

        return jsonify({"error": "Error interno del servidor"}), 500


@reviews_api.get("/reviews/me")
def list_my_reviews():
    """Lista todas las reseñas del usuario autenticado con paginación.

    Obtiene una lista paginada de todas las reseñas creadas por el usuario
    actual (sin importar su estado de moderación), ordenadas por fecha de
    creación descendente.

    Query Parameters:
        page (int): Número de página (mínimo 1, default: 1).
        per_page (int): Elementos por página (1 a 100, default: 2).

    Returns:
        Response: JSON con lista paginada de reseñas y metadatos,
        400 si los parámetros son inválidos, 401 si no está autenticado,
        o 500 si ocurre un error del servidor.
    """
    try:
        user_id = flask_session.get("public_user_id")
        if not user_id:
            return jsonify({"error": "No autenticado"}), 401

        # Paginación segura - DEFAULT 2 para testing
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 2, type=int)
        if page is None or page < 1:
            return jsonify({"error": "Parámetro 'page' inválido (>= 1)"}), 400
        if per_page is None or per_page < 1 or per_page > 100:
            return (
                jsonify({"error": "Parámetro 'per_page' inválido (1..100)"}),
                400,
            )

        offset = (page - 1) * per_page

        filtros = {
            "usuario_id": int(user_id),
            "orden_campo": "inserted_at",
            "orden_direccion": "desc",
        }

        items, total = board.list_reviews(
            filtros=filtros, limit=per_page, offset=offset
        )

        response = {
            "meta": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (
                    (total + per_page - 1) // per_page if total > 0 else 1
                ),
                "generated_at": datetime.utcnow().isoformat() + "Z",
            },
            "items": [_review_to_dict(r) for r in items],
        }
        return jsonify(response), 200

    except Exception as e:
        print("[api/reviews/me] excepción:", e)
        traceback.print_exc()

        if os.environ.get("FLASK_ENV") == "development":
            return (
                jsonify(
                    {
                        "error": "Error interno del servidor",
                        "exception": str(e),
                        "trace": traceback.format_exc(),
                    }
                ),
                500,
            )

        return jsonify({"error": "Error interno del servidor"}), 500


@reviews_api.get("/<int:site_id>/reviews/me")
def get_my_review(site_id: int):
    """Obtiene la reseña del usuario autenticado para un sitio específico.

    Devuelve la reseña del usuario actual para el sitio indicado, incluyendo
    su estado de moderación y motivo de rechazo si aplica. Si el usuario no
    ha creado una reseña para ese sitio, retorna review: null.

    Args:
        site_id (int): ID del sitio histórico.

    Returns:
        Response: JSON con la reseña del usuario (o null si no existe),
        401 si no está autenticado, 404 si el sitio no existe,
        o 500 si ocurre un error del servidor.
    """
    try:
        sitio = board.get_sitio_by_id(site_id)
        if not sitio:
            return jsonify({"error": "Sitio no encontrado"}), 404

        uid = flask_session.get("public_user_id")
        if not uid:
            return jsonify({"error": "No autenticado"}), 401

        review = board.get_review_by_user_and_site(int(uid), site_id)
        if not review:
            return jsonify({"review": None}), 200

        data = board.serialize_review(review)
        data["is_owner"] = True
        return jsonify({"review": data}), 200

    except Exception as e:
        print("[api/reviews.me] excepción:", e)
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor"}), 500
