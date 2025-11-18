from flask import Blueprint, request, jsonify, session as flask_session
from datetime import datetime
import os
import traceback

from src.core import board


reviews_api = Blueprint("reviews_api", __name__, url_prefix="/api/sites")


def _review_to_dict(r):
    """Serializa una reseña para la API pública.

    Incluye sólo campos necesarios para lectura pública.
    """
    data = board.serialize_review(r)
    is_owner = False
    try:
        uid = flask_session.get("public_user_id")
        is_owner = bool(uid) and int(uid) == int(data.get("usuario_id"))
    except Exception:
        is_owner = False
    return {
        "id": data.get("id"),
        "site_id": data.get("sitio_id"),
        "rating": data.get("puntuacion"),
        "comment": data.get("texto"),
        "inserted_at": data.get("inserted_at"),
        "is_owner": is_owner,
        # saqué el updates, porque no se pude eliminar y agregue is_owner
        # para
        # que el front sepa si puede eliminarla
    }


@reviews_api.get("/<int:site_id>/reviews")
def list_site_reviews(site_id: int):
    """
    GET /api/sites/<site_id>/reviews
    Obtiene una lista paginada de reseñas para un sitio histórico específico.

    Query params:
    - page: número de página (mínimo 1). Default: 1
    - per_page: elementos por página (1 a 100). Default: 10
    """
    try:

        # Validación de sitio
        sitio = board.get_sitio_by_id(site_id)
        if not sitio:
            return jsonify({"error": "Sitio no encontrado"}), 404

        # Paginación segura
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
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
            "sitio_id": str(site_id),  # list_reviews acepta str/int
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
                "site_id": site_id,
                "generated_at": datetime.utcnow().isoformat() + "Z",
            },
            "items": [_review_to_dict(r) for r in items],
        }
        return jsonify(response), 200

    except Exception as e:
        # Log server-side
        print("[api/reviews] excepción:", e)
        traceback.print_exc()

        # Mostrar traza sólo en desarrollo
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

<<<<<<< HEAD
@reviews_api.get("/reviews/me")
def list_my_reviews():
    """
    GET /api/sites/reviews/me
    Obtiene una lista paginada de reseñas del usuario autenticado.

    Query params:
    - page: número de página (mínimo 1). Default: 1
    - per_page: elementos por página (1 a 100). Default: 10
    """
    try:
        user_id = flask_session.get("public_user_id")
        if not user_id:
            return jsonify({"error": "No autenticado"}), 401

        # Paginación segura
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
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
                "generated_at": datetime.utcnow().isoformat() + "Z",
            },
            "items": [_review_to_dict(r) for r in items],
        }
        return jsonify(response), 200

    except Exception as e:
        # Log server-side
        print("[api/reviews/me] excepción:", e)
        traceback.print_exc()

        # Mostrar traza sólo en desarrollo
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
=======

@reviews_api.get("/<int:site_id>/reviews/me")
def get_my_review(site_id: int):
    """
    GET /api/sites/<site_id>/reviews/me
    Devuelve la reseña del usuario autenticado para este sitio (si existe),
    incl. estado y motivo de rechazo.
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
>>>>>>> development
